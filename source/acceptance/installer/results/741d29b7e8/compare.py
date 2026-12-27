"""Verify the manifest delta independently; compare a historical source snapshot if available."""
import argparse,difflib,json
from pathlib import Path
from release_check import SHA,digest,save

OLD='513e7abef9d5895704c940fd5a58cbc7481cf6a30758d18ac3c7faf93802b3db'

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--repo',type=Path,default=Path.cwd())
    p.add_argument('--before',type=Path,help='Optional original distribution.json with hash starting 513e7abef9')
    p.add_argument('--previous-scope',type=Path,help='Optional historical snapshot of server/scope.go')
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    repo=a.repo.resolve()
    assert __debug__ and not a.out.resolve().is_relative_to(repo)
    prev=repo/'source/acceptance/installer/results/513e7abef9'
    oldpack=json.loads((prev/'package.json').read_bytes())
    assert oldpack['sha256']==OLD
    now=(repo/'distribution.json').read_bytes()
    assert digest(now)==SHA
    current=json.loads(now)
    same=now
    changed=[]
    for name,new in current['binaries'].items():
        old=oldpack['binaries'][name]
        assert new!=old and now.count(new.encode())==1
        same=same.replace(new.encode(),old.encode(),1)
        changed.append(name)
    assert digest(same)==OLD
    if a.before:
        assert a.before.read_bytes()==same
    before=json.loads(same)
    assert len(changed)==6 and all(before[key]==current[key] for key in ('format','version','files','payload'))
    assert len(current['files'])==17215 and len(current['payload'])==49
    subjects=['files','payload','binaries']
    summary={field:dict(old=len(before[field]),new=len(current[field]),
        changed=sum(current[field].get(name)!=before[field].get(name) for name in set(current[field])|set(before[field])))
        for field in subjects}
    scope=(repo/'source/server/scope.go').read_bytes()
    source=dict(currentSha256=digest(scope))
    if a.previous_scope:
        old=a.previous_scope.read_bytes()
        diff=list(difflib.unified_diff(old.decode().splitlines(),scope.decode().splitlines(),n=3))
        source.update(previousSha256=digest(old),changedHunks=[s for s in diff if s.startswith('@@')],
            added=sum(s.startswith('+') for s in diff[2:]),removed=sum(s.startswith('-') for s in diff[2:]))
    fixture=json.loads((prev/'fixed_280.json').read_bytes())
    edges=json.loads((prev/'neighbors.json').read_bytes())
    nowcases=json.loads((repo/'source/server/testdata/scope.json').read_bytes())
    assert all(s in nowcases for s in fixture+edges)
    save(a.out,dict(previousManifestSha256=OLD,previousManifestRead=bool(a.before),
        byteIdenticalAfterReplacingBinaryDigests=same!=now and digest(same)==OLD,delta=summary,
        changedPrograms=sorted(changed),sourceSnapshot=source,priorScopeRows=len(fixture),
        priorNeighbors=len(edges),newScopeRows=len(nowcases)-len(fixture)-len(edges),ok=True))
if __name__=='__main__':
    main()
