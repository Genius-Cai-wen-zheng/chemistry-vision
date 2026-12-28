"""Bind R49's scope ledger to the R50 keys. Counts are direct tests, never inferred from a matching digest."""
import argparse, json, gzip, csv, hashlib, io, collections
from pathlib import Path
def digest(b):return hashlib.sha256(b).hexdigest()
P='2288ce7ae999cb87deac0352deb068465ffc45d102c15564c418fe4660b08344'
C='5cf1a4efa0e6f078f8b86cb4f0248256bcaa4818b181c3edfc4f84152219439e'
def compare(parent,after):
    r=json.loads(parent);a=json.loads(after)
    assert digest(parent)==P and digest(after)==C
    assert r['binaries']==a['binaries']
    assert set(r['files'])==set(a['files'])and len(a['files'])==17215
    delta={k:[r['files'][k],v]for k,v in a['files'].items()if v!=r['files'][k]}
    return dict(before=P,current=C,numberFiles=len(a['files']),binaries=a['binaries'],changed=delta,
        unchanged=len(a['files'])-len(delta))
def capture(old,out):
    assert digest((old/'SHA256SUMS.txt').read_bytes())=='5748d957355e87aaffd2b35787ea0b5cb800a9c6db0d2a950bda1254774d5a3e'
    files={v[66:]:v[:64]for v in (old/'SHA256SUMS.txt').read_text().splitlines()}
    for k,n in (('assembly/after.json.gz','r49.json.gz'),('groups.csv','r49-groups.csv')):
        data=(old/k).read_bytes();assert digest(data)==files[k]
        with (out/n).open('xb')as f:f.write(data)
    delta=compare(gzip.decompress((out/'r49.json.gz').read_bytes()),gzip.decompress((out/'distribution.json.gz').read_bytes()))
    delta['groupsSHA']=files['groups.csv']
    with (out/'r49-delta.json').open('x')as f:json.dump(delta,f,ensure_ascii=False,indent=1)
    print('R49 → R50',len(delta['changed']),list(delta['changed']))
def build(raw,current):
    before=list(csv.DictReader(io.StringIO(raw.decode('utf-8-sig'))))
    groups=collections.defaultdict(list)
    for (g,_),v in current.items():
        if v['type']=='项目':groups[g].append(v)
    buff=io.StringIO()
    w=csv.writer(buff);w.writerow(['原检查组','原项目数','上版取证范围','R50 直接复跑','R50 通过','R50 失败','本轮暂未实测','R50 原始证据'])
    counts=collections.defaultdict(collections.Counter)
    for b in before:
        g=b['原检查组'];r=groups.pop(g,[]);m=int(b['原项目数']);kind=b['证据分类']
        assert len(r)<=m
        a=sum(x['conclusion']=='通过'for x in r);f=sum(x['conclusion']=='失败'for x in r)
        assert len(r)==a+f
        w.writerow([g,m,kind,a+f,a,f,m-len(r),r[0]['source']if r else ''])
        counts[kind].update(prior=m,direct=len(r),passed=a,failed=f,missing=m-len(r))
    assert not groups
    assert dict((k,d['prior'])for k,d in counts.items())=={'R49 实际复跑':945,'原件相同，保留旧测':6292,'本版未直接复验':3987}
    return buff.getvalue().encode('utf-8-sig'),dict(counts)
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--r49',type=Path,required=True);a.add_argument('--to',type=Path,required=True);o=a.parse_args();capture(o.r49,o.to)
