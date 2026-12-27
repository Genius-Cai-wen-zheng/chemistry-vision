"""Partition the old project checklist without granting new-device passes or mixing timing rows."""
from pathlib import Path
from collections import Counter,defaultdict
from pack_capture import NEW,OLD,read,sha,sha_bytes,dumps
from comparisons import write
from inputs import GROUPS
import json,csv,gzip,zipfile,argparse
FRESH=set(GROUPS+['launchers','scope-boundary','review-sources','step-pages','step-references','printed-pages'])
SAME=['step-html','organic-entry','inline-view','inline-gestures-canvas','inline-gestures-webgl']
NEWLABEL='R49 实际复跑';KEEPLABEL='原件相同，保留旧测';WAITLABEL='本版未直接复验'
def material(doc,m,old):
    seen={}
    for r in doc['cases']:
        values=r['actual']
        for f,x in values['media'].items():seen['data/media/'+f]=x['sha256']
        for frame in values.get('frames',[]):
            for k,s in [('thumbnail','.webp'),('svg','.svg')]:
                if k in frame:seen[frame['preview'][:-5]+s]=frame[k]['sha256']
    assert seen=={k:v for k,v in m.items()if k.startswith('data/media/')}
    assert all(old[k]==v for k,v in seen.items())
    return len(seen)
def evaluate(root,prior,sc,candidate=None,project=None):
    def payload(which,id):
        raw=gzip.decompress((root/('assembly/'+which+'.json.gz')).read_bytes())
        assert sha_bytes(raw)==id;return json.loads(raw)['files']
    old=payload('before',OLD);m=payload('after',NEW)
    z=zipfile.ZipFile(prior/'raw.zip')
    delivery=read(root/'delivery.json')
    post=read(root/'inputs.json')
    inputs={}if candidate else read(root/'references.json')
    groups=defaultdict(list)
    for row in csv.DictReader((prior/'coverage.csv').open(encoding='utf-8-sig')):
        if row['类别']=='项目':groups[row['检查组']].append(row)
    decoded=read(sc/'page-bytes.json')['pages']
    records=[];total=Counter();grade=defaultdict(Counter)
    for name,rows in groups.items():
        link=rows[0]['证据文件']
        raw=(sc/Path(link).name).read_bytes()if link.startswith('../science48/')else z.read(link)
        doc=json.loads(raw);assert doc['versionAtStart']==doc['versionAtFinish']
        assert doc['versionAtStart']['build']=='228b2e9e54286732'
        assert len(set(r['原始编号']for r in rows))==len(rows),name
        for r in rows:
            entry=doc['cases'][int(r['序号'])-1]
            assert r['证据文件']==link and r['原始编号']==entry['id']
            assert r['本轮判定']==entry['conclusion']=='通过'
        target='';ground='';status=WAITLABEL
        if name in FRESH:
            target='raw/'+name+'.json';new=read(root/target)
            assert new['versionAtStart']==new['versionAtFinish']==post['stamp']
            assert doc['probeSha256']==new['probeSha256'],name
            lookup={c['id']:c for c in new['cases']};assert len(lookup)==len(new['cases'])
            for r in rows:
                entry=lookup[r['原始编号']]
                assert entry['conclusion']=='通过'and entry['severity']==r['原级别'],name
            status=NEWLABEL;ground='相同编号、判据脚本和原主项目级别，本轮另有实测。'
        elif name in SAME:
            status=KEEPLABEL
            if name in ('step-html','organic-entry'):
                assert delivery['html']==delivery['sameHTML']==110
                ground='单文件网页重新导出并逐件比对，旧浏览器操作仅作历史证据。'
                target='html.csv'
            else:
                for k,v in doc['input'].items():
                    if '/inline-export/'in k:assert post['exports']['inline-export/'+Path(k).name]['sha256']==v
                    elif k.startswith('dist/'):assert m[k[5:]]==old[k[5:]]==v
                    elif k.startswith('src/'):
                        if candidate and k not in inputs:inputs[k]=sha(candidate/k)
                        assert inputs[k]==v
                    else:raise ValueError(k)
                target='exported.csv';ground='对应的精简网页重新导出，旧展示及触摸记录保留原版本。'
        elif name=='media':
            count=material(doc,m,old);assert count==11472
            status=KEEPLABEL;target='assembly/contents.csv.gz'
            ground='11,472 份媒体摘要一致。历史文件可能沿用更早的逐帧解码记录。'
        else:
            changed=[];direct=0;extra=0
            for k,v in doc['input'].items():
                if k.startswith(('dist/','books/')):
                    f=k.removeprefix('dist/')
                    if f.startswith('pages/')and f.endswith('.webp'):
                        data=decoded[f[6:-5]];js=f[:-5]+'.js'
                        assert data['matches']and data['decoded']==v and old[js]==m[js]==data['js']
                    else:
                        assert old.get(f)==v,(k,name)
                        if m.get(f)!=v:changed.append(f)
                    direct+=1
                elif k.startswith(('src/','acceptance/')):
                    if k not in inputs and candidate:
                        where=candidate if k.startswith('src/')else project
                        inputs[k]=sha(where/k)
                    if inputs[k]!=v:changed.append(k)
                    extra+=1
                else:changed.append(k)
            if not changed and direct:
                status=KEEPLABEL;target='assembly/contents.csv.gz'
                ground=f'逐项核对原记录的 {direct} 份发行文件和 {extra} 份源码或参考输入，均相同。'
            else:
                target='differences.json'
                ground='本轮未按原组完整复跑，输入涉及 '+'、'.join(changed[:4])+'。'
        n=Counter(r['原级别']for r in rows);total[status]+=len(rows);grade[status].update(n)
        records.append({'原检查组':name,'原项目数':len(rows),'P0':n['P0'],'P1':n['P1'],'P2':n['P2'],'证据分类':status,
            '依据':ground,'R48 实测位置':link,'R48 组记录 SHA-256':sha_bytes(raw),'R49 核对位置':target})
    assert sum(total.values())==11224 and FRESH<=set(groups)
    report=dict(projects=11224,groups=len(records),source=sha(prior/'coverage.csv'),counts=dict(total),
        byLevel={k:dict(v)for k,v in grade.items()},references=len(inputs),media=count)
    return records,report,inputs
if __name__=='__main__':
    q=argparse.ArgumentParser()
    for k in ['root','prior','science','candidate','project']:q.add_argument('--'+k,type=Path,required=True)
    o=q.parse_args()
    rows,rep,inputs=evaluate(o.root,o.prior,o.science,o.candidate,o.project)
    write(rows,o.root/'groups.csv');dumps(o.root/'groups.json',rep);dumps(o.root/'references.json',inputs)
    print(rep)
