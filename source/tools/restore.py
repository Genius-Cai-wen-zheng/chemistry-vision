"""Materialize a clean source checkout from the checked, private distribution.
No network, installation, user-profile access or third-party Python packages.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath, PureWindowsPath
import shutil
import tempfile
from zipfile import ZipFile

root=Path(__file__).resolve().parents[1]
def sha(f):
    with f.open('rb') as handle:
        return hashlib.file_digest(handle,'sha256').hexdigest()
def check(ok,why):
    if not ok:raise ValueError(why)
def part(name):
    p=PurePosixPath(name)
    check(p.parts and not p.is_absolute() and not PureWindowsPath(name).drive and '..' not in p.parts
        and not any(x in name for x in ('\\',':','\0')) and str(p)==name,'unsafe path '+str(name))
    return Path(*p.parts)
def read_manifest(repo):
    m=json.loads((repo/'distribution.json').read_bytes())
    check(m['format']==1 and 778<=len(m['files'])<=50000 and 1<=len(m['payload'])<=120,'unexpected manifest')
    for n in m['files']:part(n)
    return m
def unpack(repo,m,target):
    files=m['files']
    seen=set()
    for name,digest in sorted(m['payload'].items()):
        rel=part(name)
        volume=repo/rel
        check(rel.parent==Path('payload') and volume.suffix=='.zip' and not volume.is_symlink() and sha(volume)==digest,'volume '+name)
        with ZipFile(volume) as z:
            for entry in z.infolist():
                key=entry.filename
                check(key in files and key not in seen and 0<entry.file_size<120<<20,'invalid or duplicate '+key)
                dst=target/part(key)
                dst.parent.mkdir(parents=True,exist_ok=True)
                with z.open(entry) as f, dst.open('xb') as out:
                    shutil.copyfileobj(f,out,1<<20)
                check(sha(dst)==files[key],'resource '+key)
                seen.add(key)
    check(seen==set(files),'incomplete distribution')
def verify(m,dist):
    errors=[]
    for key,want in m['files'].items():
        f=dist/part(key)
        if f.is_symlink() or not f.is_file() or sha(f)!=want:errors.append(key)
    if errors:raise ValueError(f'{len(errors)} differences, first 20: {errors[:20]}')
def sync(template,link=False):
    for a,b in template:
        if b.is_file() and not b.is_symlink() and sha(a)==sha(b):continue
        if b.is_symlink() or b.exists():raise FileExistsError(f'kept existing file {b}')
        b.parent.mkdir(parents=True,exist_ok=True)
        if link:
            try:
                os.link(a,b)
                continue
            except OSError:
                pass
        with a.open('rb')as src,b.open('xb')as dest:
            shutil.copyfileobj(src,dest)
        if a.suffix=='.sh':b.chmod(0o755)
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--from',dest='repo',type=Path,default=root.parent)
    p.add_argument('--verify',action='store_true',help='check every unpacked distribution resource, including after rebuilding')
    args=p.parse_args()
    repo=args.repo.resolve()
    manifest=read_manifest(repo)
    dist=root/'dist'
    if args.verify:
        verify(manifest,dist)
    else:
        if dist.exists() or dist.is_symlink():
            raise FileExistsError('dist exists. Use --verify or a separate clean checkout. No files changed.')
        with tempfile.TemporaryDirectory(prefix='.restore-',dir=root)as stage:
            target=Path(stage)/'dist'
            unpack(repo,manifest,target)
            target.rename(dist)
        sync(((f,root/'books'/f.name) for f in (dist/'books').glob('*.pdf')),link=True)
        sync(((dist/'examples'/name,root/'pack/examples'/name) for name in ('polarity.html','preview.pdf','powerpoint.zip','plan.docx')))
        sync(((repo/name,root/'distribution'/name) for name in ('AGENTS.md','README.md','ROADMAP.md','.gitattributes','install.sh','install.cmd')))
        for name in ('work/build','output'):(root/name).mkdir(parents=True,exist_ok=True)
    print(len(manifest['files']),'resources verified',sha(repo/'distribution.json')[:10])
if __name__=='__main__':main()
