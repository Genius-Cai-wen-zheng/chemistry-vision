"""Compare the independently produced results. A checksum only links, it cannot replace a rerun."""
import json,hashlib,sys,argparse
from pathlib import Path
from collections import Counter
def sha(f):return hashlib.file_digest(f.open('rb'),'sha256').hexdigest()
def load(f):return json.loads(f.read_bytes())
def run(d):
    manifest=load(d/'control/fixture.json')
    result=dict(developer=manifest['developerLinuxHost'],release=manifest['runtime']['linux-amd64'],tests={})
    for name in ('launchers','scope-boundary','step-references'):
        left=d/('sensor-clean'if name=='scope-boundary'else'developer')/'raw'/(name+'.json')
        right=d/'raw'/(name+'.json')
        a,b=load(left),load(right)
        assert a['versionAtStart']==a['versionAtFinish']==b['versionAtStart']==b['versionAtFinish']==manifest['version']
        assert a['input']['work/chemview']==result['developer'] and b['input']['work/chemview']==result['release']
        assert dict((k,v)for k,v in a['input'].items()if k!='work/chemview')==dict((k,v)for k,v in b['input'].items()if k!='work/chemview')
        assert a.get('inventory')==b.get('inventory')
        first={q['id']:q for q in a['cases']};second={q['id']:q for q in b['cases']}
        assert set(first)==set(second) and len(first)==len(a['cases'])==len(b['cases'])
        same=0;changed=[];optional=Counter();matched=Counter()
        for k,c in first.items():
            other=second[k]
            assert c['conclusion']==other['conclusion']=='通过'
            assert c['expected']==other['expected']and c['severity']==other['severity']
            x,y=c['actual'],other['actual'];fields=set(x)|set(y)
            if x==y:same+=1
            else:
                delta=[t for t in fields if x.get(t)!=y.get(t)]
                if set(delta)<={'printedAddressMs','manifestDigest'}:optional.update(delta)
                else:changed.append({'id':k,'fields':delta})
            if name=='step-references':
                for s,t in zip(x.get('steps',[]),y.get('steps',[]),strict=True):
                    assert s['id']==t['id']
                    for q in ('stateSha256','questionSha256','svgSha256','pngSha256','rawImageSha256'):
                        if q in s and s[q]==t.get(q):matched[q]+=1
        result['tests'][name]=dict(devFile=left.relative_to(d).as_posix(),devSha=sha(left),releaseSha=sha(right),cases=len(first),
              exact=same,noncontent=dict(optional),unexpected=changed,matchingSteps=dict(matched))
        print(name,len(first),same,dict(optional),len(changed),dict(matched))
    (d/'control/native-comparison.json').write_text(json.dumps(result,ensure_ascii=False,indent=1)+'\n')
    assert not any(v['unexpected']for v in result['tests'].values())
if __name__=='__main__':run(Path(sys.argv[1]).resolve())
