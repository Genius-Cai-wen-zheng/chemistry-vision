"""Match measurements to original identifiers. Keep extras, exercises and timing separate."""
from pathlib import Path
import json,sys,csv,lzma,os,re,hashlib,argparse,collections
from relay import expected
from publish import record_type,synthetic,onsite,timing,verify_links
from evidence import read,dump,sha
from collections import Counter
H='旧版条目，本轮未取得结果'
P='待实机验证'
T='待单独计时'
def load(cat):
    assert sha(cat/'historical-keys.csv')==read(cat/'catalog.json')['keysSha256']
    with (cat/'historical-keys.csv').open(encoding='utf-8-sig')as f:
        legacy={(r['group'],r['id']):r for r in csv.DictReader(f)}
    assert Counter(r['type'] for r in legacy.values())==Counter({'项目':11224,'附加反例':11,'模拟性能':24,'基准':38,'现场':8})
    return legacy
def check(root,sci,overrides=None):
    root=Path(root);sci=Path(sci)
    history=load(root/'control'); meta=read(root/'control/catalog.json')
    assert meta['after']==expected
    old=meta['groups']; bundles={}; paths={}; files={}; test_inputs={}; script_ids={}
    manifest={v[66:]:v[:64]for v in lzma.open(sci/'dist.sha256.xz','rt').read().splitlines()}
    pages={'pages/'+p+'.webp':val['decoded'] for p,val in read(sci/'page-bytes.json')['pages'].items()}
    assert len(manifest)==17215 and len(pages)==778
    issue=[];changed=set()
    def add_source(k,v):
        if v is None:return
        assert test_inputs.setdefault(k,v)==v, k
    for g,info in old.items():
        if g=='on-site':continue
        if info['batch']=='science50':q=sci/(g+'.json')
        else:
            q=root/'raw'/(g+'.json')
            if overrides and g in overrides:
                q=root/overrides[g]/'raw'/(g+'.json')
        if not q.exists():continue
        data=read(q)
        if g=='baseline':data={'cases':synthetic(q)}
        else:
            assert data.get('versionAtStart')==data.get('versionAtFinish')==expected,g
            assert data['counts']==dict(Counter(a['conclusion']for a in data['cases'])),g
            for k,v in data.get('input',{}).items(): add_source(k,v)
            for k,v in data.get('probeSha256',{}).items():assert script_ids.setdefault(k,v)==v,k
            for k,v in data.get('network',{}).get('localFiles',{}).items():
                if k in manifest:add_source('dist/'+k,v)
        bundles[g]=data
        paths[g]=('../science50/'+q.name if info['batch']=='science50'else q.relative_to(root).as_posix())
        files[g]=sha(q)
    if 'field-export' in bundles:
        g='on-site';ref=root/'raw/field-export/unconfirmed.json'
        bundles[g]={'cases':onsite(ref)};paths[g]=ref.relative_to(root).as_posix();files[g]=sha(ref)
    stats=Counter(); fixture=root/'control/fixture.json'
    source_folder=Path('acceptance')
    def classify(k,val):
        if k.startswith('dist/'):
            n=k[5:]
            if n in manifest:return ('发行清单',manifest[n])
            if n in pages:return ('与发行页图逐字节一致',pages[n])
            if fixture.exists():
                detail=read(fixture)
                if n in detail['launchers']:return ('入口命令',detail['launchers'][n])
                if n=='chemview.exe':return ('Windows x64',detail['runtime']['windows-amd64'])
        if k=='work/chemview' and fixture.exists():return ('Linux x64',read(fixture)['runtime']['linux-amd64'])
        if k=='work/build/scene-version.json' and (root/'runtime'/k).is_file():
            return ('隔离复验的构建标记',sha(root/'runtime'/k))
        f=(root/"runtime"/k) if k.startswith("src/") else Path(k)
        if f.is_file():return ('课本、源数据或临时演示夹具',sha(f))
        return ('只保留输入哈希',val)
    for k,v in test_inputs.items():
        t,check_sha=classify(k,v)
        stats[t]+=1
        if check_sha!=v:issue.append(dict(file=k,got=v,expected=check_sha))
    for k,v in script_ids.items():
        f=source_folder/k
        if f.exists() and sha(f)!=v:issue.append(dict(file=k,got=v,expected=sha(f)))
    rows={};extra=[];oldtags={}
    def add(g,seq,c):
        key=g,c['id'];prior=history.get(key)
        if not prior:extra.append(dict(group=g,id=c['id'],conclusion=c['conclusion']))
        kind=record_type(*key)
        if prior:
            assert kind==prior['type']
            if prior['criterion_sha256']!=hashlib.sha256(c['expected'].encode()).hexdigest() or prior['severity']!=c['severity']:
                changed.add(key)
        assert key not in rows,key
        rows[key]=dict(group=g,id=key[1],seq=seq,type=kind,severity=c['severity'],evidence=c['evidence'],source=paths[g],
             expected=c['expected'],actual=c['actual'],steps=c['steps'],conclusion=c['conclusion'])
    for g,d in bundles.items():
        for seq,c in enumerate(d['cases'],1):add(g,seq,c)
    status={};bybatch={}
    for k,oldrow in history.items():
        entry=rows.get(k); typ=oldrow['type']; batch=oldrow['batch']
        verdict=entry['conclusion'] if entry else (T if typ=='模拟性能'else P if typ=='现场'else H)
        status.setdefault(typ,Counter())[verdict]+=1
        bybatch.setdefault(batch,{}).setdefault(typ,Counter())[verdict]+=1
        oldtags[k]=verdict
    out=dict(version=expected,before=meta['before'],status=status,batches=bybatch,inputs=dict(stats),
          supplements=extra,changedCriteria=sorted('/'.join(k)for k in changed),issues=issue,files=files,scriptIds=script_ids)
    return out,oldtags,rows,bundles
def current():
    ap=argparse.ArgumentParser();ap.add_argument('--root',type=Path,required=True);ap.add_argument('--science',type=Path,required=True);ap.add_argument('--snapshot',type=Path);ap.add_argument('--override',type=Path)
    a=ap.parse_args();out,oldtags,rows,items=check(a.root,a.science,read(a.override)if a.override else None)
    print(json.dumps({k:out[k]for k in ('status','batches','issues','changedCriteria')},ensure_ascii=False)[:2200])
    for k,v in rows.items():
        if v['conclusion']=='失败' and v['type']!='模拟性能':print(k,v['severity'],str(v['actual'])[-120:])
    if a.snapshot:
        dump(a.snapshot,out)
if __name__=='__main__':current()
