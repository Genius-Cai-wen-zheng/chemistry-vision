"""Collect the read-only evidence subset. No changes to original measurements, screenshots or code."""
from pathlib import Path
import os,re,json,hashlib,shutil,argparse
from pack_capture import checked,sha,sha_bytes,dumps,read
AREAS={'assembly','fixtures','look-before','look-after','d07','edges','fit','page-control','page-gpuoff','page-retry','page-narrow','raw'}
ROOT={'.json','.csv','.html','.py','.sh','.md','.zip'}
RAW={'.png','.log','.json'}
def capture(root,out):
    assert root.is_relative_to(Path('work/seewo-audit').resolve())and out.parent==root and not out.exists()
    assert '<!-- INSERT_'not in (root/'README.md').read_text()
    out.mkdir()
    files=[f for f in root.iterdir()if f.is_file() and f.suffix in ROOT]
    for directory in AREAS:
        assert (root/directory).is_dir()
        for f in (root/directory).rglob('*'):
            if not f.is_file() or '__pycache__'in f.parts or 'office-profile'in f.parts:continue
            if directory=='raw':
                if f.suffix not in RAW:continue
                if f.parent.name=='presentation'and f.name[0]=='V':continue
            files.append(f)
    relative={};seen=set()
    for path in sorted(files):
        k=checked(path.relative_to(root).as_posix())
        assert not path.is_symlink() and k.casefold()not in seen
        assert len(k)<112 and not re.search('[?*<>|"]',k)
        seen.add(k.casefold())
        target=out/k;target.parent.mkdir(exist_ok=True,parents=True)
        data=path.read_bytes()
        if path.suffix=='.log':
            b=data.replace((str(root)+'/').encode(),b'')
            if b!=data:relative[k]={'original':sha_bytes(data),'relative':sha_bytes(b)}
            data=b
        if path.suffix in {'.txt','.md','.log','.html','.json','.sh','.csv','.py'}:
            for name in [str(Path.cwd().resolve())+'/',str(Path.home())+'/',str(root),'/dev/shm/'+chr(99)+'v-assembly-']:
                assert name.encode()not in data,(k,'请先相对化日志路径')
        target.write_bytes(data)
    dumps(out/'relative.json',dict(note='仅将程序堆栈中脚本前的本机目录改为相对路径，保留文件名、行号、原日志摘要及所有原始测量。',logs=relative))
    items=sorted(f for f in out.rglob('*')if f.is_file())
    with (out/'SHA256SUMS.txt').open('x')as f:
        for path in items:f.write(sha(path)+'  '+path.relative_to(out).as_posix()+'\n')
    print(len(items),sum(f.stat().st_size for f in items),'bytes',max(len(f.relative_to(out).as_posix())for f in items),'characters')
    print(sha(out/'SHA256SUMS.txt'),relative)
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--root',type=Path,required=True);a.add_argument('--out',type=Path,required=True);o=a.parse_args()
    capture(o.root.resolve(),o.out.resolve())
