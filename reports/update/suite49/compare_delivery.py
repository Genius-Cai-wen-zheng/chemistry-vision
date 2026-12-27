"""Per-resource, independent HTML digest comparison and joins to the actual presentation steps."""
from pathlib import Path
from collections import Counter
import argparse,csv,gzip,json,zipfile
from pack_capture import read,dumps,sha,sha_bytes,NEW
from comparisons import write
from reexport import requests
def compare(root,prior):
    b=gzip.decompress((root/'assembly/after.json.gz').read_bytes())
    assert sha_bytes(b)==NEW
    m=json.loads(b);files=m['files']
    meta=read(root/'html-results.json');groups,old,basis=requests(prior)
    assert meta['manifest']==NEW and meta['requestCode']==sha(root/'reexport.py')
    assert meta['binary']==m['binaries']['linux-amd64']and meta['version']==read(root/'replica.json')['stamp']
    assert basis==meta['sourceLogs'] and {k:x['request']for k,x in meta['groups'].items()}==groups
    assert set(meta['results'])==set(old)
    assert all(files[k]==v for k,v in meta['input'].items())
    rows=[];out={};stepRefs={};clicked={};sources={};z=zipfile.ZipFile(prior/'raw.zip')
    for k,entry in meta['results'].items():
        v=entry['actual'];a=old[k];group=entry['group']
        assert entry['previous']==a and (v['sha256']==a['sha256'])==entry['same']
        assert k in groups[group]['visuals'] and v['manifest']==meta['groups'][group]['manifest']
        assert v['file']==a['file'] and a['primary']==v['primary']
        rows.append({'资源编号':k,'批次':group,'文件':v['file'],'主引页':v['primary'],'长度':v['size'],
            'R48 HTML':a['sha256'],'R49 HTML':v['sha256'],'网页一致':'是'if entry['same']else '否',
            '清单一致':'是'if a['manifest']==v['manifest']else '否'})
    before=json.loads(z.read('raw/step-references.json'))
    doc=read(root/'raw/step-references.json')
    assert all(row['conclusion']=='通过'for row in doc['cases'])
    assert doc['inventory']==before['inventory']
    assert doc['versionAtStart']==doc['versionAtFinish']==meta['version']
    assert doc['input']['work/chemview']==meta['binary']
    oldselected={};selected={}
    for ref,collect in [(before,oldselected),(doc,selected)]:
        for block in ref['cases']:
            k=block['id'];values=block['actual']
            if k.startswith('export/'):
                for x in values['steps']:
                    assert x['id']not in collect
                    collect[x['id']]=x
            elif k.startswith('explore/'):
                assert values['sourceSha256']==files['data/media/'+values['file']]
                if ref is doc:
                    for x in values['steps']:
                        assert x['id']not in stepRefs;stepRefs[x['id']]=x
    assert len(stepRefs)==2877 and len(selected)==434 and set(selected)==set(oldselected)
    oldsteps=json.loads(z.read('raw/step-html.json'))
    for blk in oldsteps['cases']:
        for r in blk['actual'].get('steps',[]):
            assert r['id']not in sources;sources[r['id']]=r
    result=[]
    for r in csv.DictReader((root/'steps.csv').open(encoding='utf-8-sig')):
        k=r['资源编号'];sid=k+'@'+r['步骤']
        s=stepRefs[sid];v=selected[sid];old=oldselected[sid];priorStep=sources[sid]
        assert s['source']==v['source']==priorStep['source']==r['本步']
        assert s['pdf']==priorStep['pdf'] and s['reference']==v['citation']
        assert r['PDF 链接'].endswith('#page='+str(s['pdf']))and 'PDF '+str(s['pdf'])+' 页'in v['location']
        assert priorStep['imageSha256']==r['图旁与页顶 WebP SHA-256']
        assert v['rawImageSha256']==old['rawImageSha256']and v['meanDecoderDelta']<2.5
        assert v['svgSha256']==old['svgSha256']and v['pngSha256']==old['pngSha256']
        click=meta['results'][k];assert sid not in clicked;clicked[sid]=True
        result.append({'课件及步骤':sid,'教材原页':s['source'],'PDF 页':s['pdf'],'来源':v['citation'],
            '跨页':'是'if v['source']!=v['primary']else '否','分步数据 SHA-256':s['stateSha256'],
            '原始预览 SHA-256':v['rawImageSha256'],'PNG SHA-256':v['pngSha256'],'SVG SHA-256':v['svgSha256'],
            '平均通道差':v['meanDecoderDelta'],'原书 WebP SHA-256':priorStep['imageSha256'],
            'R49 主课件点击':'两处均通过','R49 本机选步导出':'通过','R48 独立网页核读':'通过'if click['same']else'须重测'})
    assert set(clicked)==set(selected)==set(sources)
    out=dict(pages=len(result),assets=doc['inventory']['assets'],states=len(stepRefs),
             exportedPairs=len(selected),cross=sum(r['跨页']=='是'for r in result),
             maxMean=max(r['平均通道差']for r in result),html=len(rows),
             sameHTML=sum(r['网页一致']=='是'for r in rows),sameManifest=sum(r['清单一致']=='是'for r in rows))
    return rows,result,out
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    for k in ['root','prior']:ap.add_argument('--'+k,type=Path,required=True)
    o=ap.parse_args();rows,values,stats=compare(o.root,o.prior)
    write(rows,o.root/'html.csv');write(values,o.root/'selected.csv');dumps(o.root/'delivery.json',stats)
    print(stats)
