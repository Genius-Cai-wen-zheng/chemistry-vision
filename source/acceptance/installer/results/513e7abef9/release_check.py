"""Read only the trusted release and stage three small JSON indexes for local checks."""
from contextlib import contextmanager
from pathlib import Path
import argparse, hashlib, json, os, platform, tempfile, zipfile

SHA='513e7abef9d5895704c940fd5a58cbc7481cf6a30758d18ac3c7faf93802b3db'

def digest(data):
    return hashlib.sha256(data).hexdigest()

def options():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', type=Path, default=Path.cwd())
    parser.add_argument('--out', type=Path, required=True, help='New JSON file outside the repository')
    args=parser.parse_args()
    repo,out=args.repo.resolve(),args.out.resolve()
    if out.exists() or out.is_relative_to(repo) or not __debug__:
        parser.error('Provide a new output file outside this release; do not use -O.')
    raw=(repo/'distribution.json').read_bytes()
    if digest(raw)!=SHA:
        parser.error('Wrong release manifest')
    out.parent.mkdir(parents=True,exist_ok=True)
    return repo,out,json.loads(raw)

def get_packaged(repo,spec,names):
    remaining=set(names)
    for part in spec['payload']:
        p=(repo/part).resolve(strict=True)
        if not p.is_relative_to(repo/'payload'):
            raise ValueError('Unexpected volume location')
        with zipfile.ZipFile(p) as z:
            for name in remaining.intersection(z.namelist()):
                data=z.read(name)
                if digest(data)!=spec['files'][name]:
                    raise ValueError('Resource hash mismatch '+name)
                remaining.remove(name)
                yield name,data
    if remaining:
        raise ValueError('Missing resources '+str(sorted(remaining)))

@contextmanager
def isolated(repo,out,spec):
    host=platform.system().lower()+'-'+{'x86_64':'amd64','aarch64':'arm64','arm64':'arm64'}[platform.machine()]
    exe=repo/'runtime'/host/'chemview'
    if digest(exe.read_bytes())!=spec['binaries'][host]:
        raise ValueError('Executable hash mismatch')
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        root=Path(tmp)
        (root/'data').mkdir()
        for name,content in get_packaged(repo,spec,['data/library.json','data/models.json','data/scope.json']):
            (root/name).write_bytes(content)
        env={'HOME':tmp,'TMPDIR':tmp,'LANG':'C.UTF-8','PATH':'/usr/bin:/bin','GOMAXPROCS':'2'}
        yield root,[str(exe),'--root',tmp],env

def save(out,rec):
    result={'manifestSha256':SHA,**rec}
    with out.open('x',encoding='utf-8') as f:
        json.dump(result,f,ensure_ascii=False,indent=2)
        f.write('\n')
    print(json.dumps(result,ensure_ascii=False)[:900])
    if not result['ok']:
        raise SystemExit(1)
