"""Translate the four independent observations into a teacher-readable per-step comparison."""
from collections import Counter
from pathlib import Path
import csv,hashlib,io,json,re,sys,argparse
def join(docs,pages,out):
    step={};browser={};offline={};export={};exercises={}
    counts=Counter()
    first=docs['step-references']
    for row in first['cases']:
        prefix=row['id'].startswith('export/')
        for v in row['actual'].get('steps',[]):
            target=export if prefix else step
            assert v['id']not in target
            target[v['id']]=v
    for row in docs['step-pages']['cases']:
        for v in row['actual'].get('clicked',[]):
            k=row['id']+'@'+str(v['sequence'])
            assert k not in browser
            browser[k]=dict(v,primary=row['actual']['primary'])
    for row in docs['step-html']['cases']:
        for v in row['actual'].get('steps',[]):
            assert v['id']not in offline
            offline[v['id']]=dict(v,primary=row['actual']['primary'],fileDigest=row['actual']['sha256'])
    for row in docs['review-sources']['cases']:
        for v in row['actual'].get('states',[]):
            k=row['id']+'@'+str(v['no']);assert k not in exercises
            exercises[k]=v
    assert set(browser)==set(offline)==set(export) and set(exercises)<=set(browser) and set(browser)<=set(step)
    assert len(step)==first['inventory']['states']
    lines=[]
    for k,w in browser.items():
        t=step[k];h=offline[k];x=export[k];course,no=k.rsplit('@',1)
        ref=t['source'];match=re.fullmatch(r'B(\d+)-P(\d+)',ref);assert match,ref
        vol,paper=map(int,match.groups());pdf=int(t['pdf']);action=f'page:{vol-1}:{paper}';control=pages[f'{vol}/{pdf}']
        assert h['primary']==w['primary']==x['primary'],k
        assert ref==w['source']==x['source']==h['source'],k
        assert h['reference']=='source:'+ref and '本步'in h['referenceLabel'],k
        assert h['link']==w['step']['action']==w['header']['action']==action,k
        assert w['header']['href']==w['step']['href']=='books/'+w['book']+'#page='+str(pdf),k
        assert h['pdf']==w['pdf']==pdf and w['paper']==h['paper']==paper,k
        assert control['matches']and control['decoded']==w['step']['pixelHash']==w['header']['pixelHash']==w['imageSha256']==h['imageSha256']==h['bookImageSha256'],k
        assert t['reference']==x['citation'],k
        assert h['online'] is False,k
        q=''
        if k in exercises:
            u=exercises[k]
            assert u['stepSource']==u['sqlSource']==u['original']==ref,k
            assert u['sourceButton']==u['barButton']==action,k
            assert control['decoded']==u['imageSha256'],k
            q=u['exercise'];counts['workedSteps']+=1
        counts['cross'if ref!=w['primary']else'home']+=1
        lines.append([course,no,t['name'],w['primary'],ref,'跨页'if ref!=w['primary']else'主页',vol,paper,pdf,
                 w['step']['label'],w['header']['label'],h['referenceLabel'],x['citation'],q,w['step']['href'],control['decoded'],h['fileDigest'],x['pngSha256'],x['svgSha256']])
    counts['courses']=len({row[0]for row in lines})
    counts['crossCourses']=len({row[0]for row in lines if row[5]=='跨页'})
    counts['workedCourses']=len({row[0]for row in lines if row[13]})
    counts['steps']=len(lines)
    counts['bothButtons']=2*len(lines)
    assert counts['steps']==first['inventory']['exported']
    assert counts['cross']==first['inventory']['otherPage']
    stream=io.StringIO(newline='')
    cols=['资源编号','步骤','步骤名','专题主页','本步原页','页别','教材册次','纸书页','PDF 页','图旁按钮','页顶按钮','离线 HTML 教学参考','选步导出出处','题干定位','PDF 链接',
              '三处原图 SHA-256','独立 HTML SHA-256','导出 PNG SHA-256','导出 SVG SHA-256']
    writer=csv.writer(stream);writer.writerow(cols)
    for row in lines:
        writer.writerow([("'"+v if isinstance(v,str)and v.startswith(('=','+','-','@'))else v)for v in row])
    b=stream.getvalue().encode('utf-8-sig');out.write_bytes(b)
    return dict(counts,sha256=hashlib.sha256(b).hexdigest())
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--raw',type=Path,required=True);p.add_argument('--science',type=Path,required=True);p.add_argument('--out',type=Path,required=True);o=p.parse_args()
    groups={k:json.loads((o.raw/(k+'.json')).read_text())for k in ('step-references','step-pages','step-html','review-sources')}
    data=json.loads((o.science/'page-bytes.json').read_text())['pages']
    print(join(groups,data,o.out))
