"""Verify or reproduce the archived R50 test inputs from a trusted R51 checkout.
No networking, installation, command execution or modification of existing files.
"""
import argparse
from hashlib import sha256, file_digest
from io import BytesIO
import json
from pathlib import Path
import shutil
import sys
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED, ZIP_STORED
import zlib

HERE = Path(__file__).resolve().parent
BASE = 'a439bc0452c340321972cac7b53508b6e81da26201eb5f010c268c7b2e3a89cb'
NEW = '86a52e5994cac2167b516567326029b89a8d2a767c640ba604a87e13da202b49'


def digest(f):
    if isinstance(f,bytes):
        return sha256(f).hexdigest()
    with f.open('rb') as x:
        return file_digest(x,'sha256').hexdigest()


def read_index():
    if digest(HERE / 'edition.sha') != BASE:
        raise ValueError('edition.sha differs from the R50 test snapshot')
    rows = (HERE/'edition.sha').read_text('utf-8').splitlines()
    result = {name:key for key,name in (row.split('  ',1) for row in rows)}
    assert len(result)==len(rows)==72
    for s in result:
        assert not Path(s).is_absolute() and '..' not in Path(s).parts
    return result


def rebuild(src,patch,expected):
    # Same ordering, timestamps and flags as source/tools/release.py.
    saved = BytesIO()
    with ZipFile(src) as original, ZipFile(saved,'w') as out:
        keys=original.namelist()
        assert len(set(keys))==len(keys)
        for k in sorted(keys):
            data=patch[k] if k in patch else original.read(k)
            assert digest(data)==expected[k],k
            entry=ZipInfo(k,(2026,12,26,0,0,0))
            entry.create_system=3
            entry.external_attr=0o100644<<16
            method=ZIP_STORED if Path(k).suffix in ('.png','.jpg','.webp','.mp4','.docx') else ZIP_DEFLATED
            out.writestr(entry,data,method,compresslevel=5)
    return saved.getvalue()


def verify(root,out):
    if not __debug__:
        raise ValueError('Run without -O')
    root=root.resolve(strict=True)
    if out is not None:
        out=out.resolve()
        if out.exists() or out.is_relative_to(root) or out.is_relative_to(HERE):
            raise ValueError('Use a new path outside the source checkout')
        out.mkdir(parents=False)
    before=read_index()
    newer=root/'distribution.json'
    older=HERE/'distribution.json'
    assert digest(newer)==NEW and digest(older)==before['distribution.json']
    a,b=[json.loads(f.read_bytes()) for f in (older,newer)]
    assert set(a['files'])==set(b['files']) and len(a['files'])==17215
    assert a['binaries']==b['binaries']
    unchanged,volumes=0,{}
    fields={k for k in a['files'] if a['files'][k]!=b['files'][k]}
    assert len(fields)==7
    with ZipFile(HERE/'test-inputs.zip') as z:
        assert len(z.namelist())==7 and set(z.namelist())==fields
        for i in z.infolist():
            assert i.file_size<=24*1024**2
        patch={k:z.read(k) for k in fields}
    assert all(digest(v)==a['files'][k] for k,v in patch.items())
    for k,expected in sorted(before.items()):
        f=root/k
        if k=='distribution.json':
            f=older
        elif k=='SHA256SUMS':
            f=HERE/'release.SHA256SUMS'
        elif k=='README.md':
            f=HERE.parent/'r51'/'edition-README.txt'
        elif k in ['kimi-work/skills/high-school-chemistry/references/html.md',
                   'kimi-work/skills/high-school-chemistry/references/visuals.md']:
            f=patch['skill/references/'+Path(k).name]
        elif k in a['payload'] and b['payload'][k]!=a['payload'][k]:
            assert digest(f)==b['payload'][k]
            f=rebuild(f,patch,a['files'])
            volumes[k]=digest(f)
        else:
            unchanged+=1
        assert digest(f)==expected,(k,'different bytes')
        if out is not None:
            to=out/k
            to.parent.mkdir(parents=True,exist_ok=True)
            if isinstance(f,bytes):
                with to.open('xb') as s:s.write(f)
            else:shutil.copy2(f,to)
            assert digest(to)==expected
    assert len(volumes)==5
    print(json.dumps(dict(python=sys.version.split()[0],zlib=zlib.ZLIB_RUNTIME_VERSION,release=before['distribution.json'],
        inputs=sorted(fields),checked=len(before),volumes=volumes,matchedWithoutChanges=unchanged,output=out is not None),indent=1,ensure_ascii=False))


if __name__=='__main__':
    arg=argparse.ArgumentParser(description=__doc__)
    arg.add_argument('--root',type=Path,default=HERE.parents[2],help='R51 root folder')
    arg.add_argument('--out',type=Path,help='Optional, a new path for an isolated test copy')
    args=arg.parse_args()
    verify(args.root,args.out)
