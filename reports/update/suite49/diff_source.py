"""Identify the shipped byte changes before selecting the incremental probes."""
import argparse,json,gzip
from pathlib import Path
from pack_capture import sha,read,sha_bytes,dumps,delta,utc,OLD,NEW
def inspect(a,b,records,out):
    data=read(records/'result.json')
    assert [data['old'],data['new']]==[OLD,NEW]
    repo=read(a/'work/build/scene-version.json');fresh=read(b/'work/build/scene-version.json')
    assert repo['build']=='228b2e9e54286732'and fresh['build']=='5771071e03461383' and fresh==data['stamp']
    assert repo['sceneVersion']==fresh['sceneVersion']
    docs=[]
    for filename,expect in [('before',OLD),('after',NEW)]:
        s=gzip.decompress((records/(filename+'.json.gz')).read_bytes());assert sha_bytes(s)==expect
        docs.append(json.loads(s))
    changes=['app.css','app.js','data/scope.json']
    assert sorted(delta(docs[0]['files'],docs[1]['files']))==changes
    for project,record in zip((a,b),docs):
        for name in changes:
            assert sha(project/'dist'/name)==record['files'][name]
    inputs={'start':utc(),'script':sha(Path(__file__)),'versions':[repo,fresh]}
    def compare(path,left,right,patch):
        transformed=left
        count=[]
        for old,new in patch:
            n=transformed.count(old);assert n==1,(path,old,n)
            transformed=transformed.replace(old,new)
            count.append(dict(old=old,new=new,instances=n))
        assert transformed==right,path
        return dict(changes=count,otherwiseIdenticalBytes=True)
    def pair(path):return [(r/'dist'/path).read_bytes().decode()for r in (a,b)]
    inputs['app.js']=compare('app.js',*pair('app.js'),[(repo['build'],fresh['build']),('<input id="pgNum" type="number"','<input id="pgNum" type="number" inputmode="numeric"')])
    inputs['app.css']=compare('app.css',*pair('app.css'),[
        ('.rRail input{width:5.8em;text-align:center;flex:1}', '.rRail input{appearance:textfield;text-align:center;padding-inline:.35em;min-width:max(var(--tap),4em);flex:1 1 4.5em;font-variant-numeric:tabular-nums}.rRail input::-webkit-outer-spin-button,.rRail input::-webkit-inner-spin-button{-webkit-appearance:none;margin:0}'),
        ('.rRail input{width:4em}', '.rRail input{width:4em;flex:none}')])
    i,j=map(json.loads,pair('data/scope.json'))
    assert set(i)==set(j)=={'terms','formulas'}
    plus=sorted(set(j['terms'])-set(i['terms']))
    assert i['formulas']==j['formulas']
    assert [k for k in j['terms']if k not in plus]==i['terms']
    inputs['data/scope.json']=dict(old=len(i['terms']),new=len(j['terms']),added=plus,deleted=[],formulaCount=len(j['formulas']),orderedRetained=True)
    for key in ['src','server']:
        left,right=({p.relative_to(r).as_posix():sha(p)for p in (r/key).rglob('*')if p.is_file()}for r in (a,b))
        inputs[key]=dict(before=len(left),after=len(right),differences=delta(left,right))
    inputs['finish']=utc();dumps(out,inputs)
    print('changed',changes,plus)
    for k in ('src','server'):print(k,list(inputs[k]['differences']))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for name in ('before','after','assembly','out'):p.add_argument('--'+name,type=Path,required=True)
    o=p.parse_args();inspect(o.before,o.after,o.assembly,o.out)
