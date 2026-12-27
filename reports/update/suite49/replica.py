"""Isolate the candidate classroom root. Keep publisher files read-only throughout."""
from pathlib import Path
import gzip,csv,json,io,os,base64,hashlib,argparse,shutil,tempfile
from pack_capture import read,dumps,sha,sha_bytes,checked,utc,NEW
ROUTES=['01-打开化学视界.cmd','10-希沃课堂演练.cmd','11-分子的空间结构与极性.cmd']
def replicate(o):
    dst=o.out.resolve();parent=Path('work/seewo-audit').resolve();source=o.source.resolve()
    assert dst.is_relative_to(parent) and dst!=parent and not (dst/'runtime').exists()
    meta=read(o.assembly/'result.json')
    doc=gzip.decompress((o.assembly/'after.json.gz').read_bytes())
    assert sha_bytes(doc)==NEW==meta['new']
    manifest=json.loads(doc)
    cpu=source/'work/chemview';win=source/'dist/chemview.exe'
    assert sha(cpu)==manifest['binaries']['linux-amd64'] and sha(win)==manifest['binaries']['windows-amd64']
    evidence=read(o.science/'page-bytes.json')['pages']
    runtime=dst/'runtime';install=runtime/'dist'
    cfg=dict(started=utc(),stamp=meta['stamp'],rootEntries=0,pageBytes=0,routeSha256={},manifest=NEW,script=sha(Path(__file__)))
    def mirror(src,to,digest):
        assert to.is_relative_to(runtime)and not to.exists()
        to.parent.mkdir(exist_ok=True,parents=True)
        assert src.is_file()and not src.is_symlink()
        if src.stat().st_dev!=to.parent.stat().st_dev:raise OSError('复验目录应与课件在同一文件系统')
        os.link(src,to)
        assert os.path.samefile(src,to)and sha(to)==digest
    for i,(k,h)in enumerate(manifest['files'].items(),1):
        checked(k);mirror(source/'dist'/k,install/k,h)
        cfg['rootEntries']+=1
        if i%3500==0:print(i,flush=True)
    for k in ROUTES:
        p=source/'pack'/k
        h=sha(p);cfg['routeSha256'][k]=h
        mirror(p,install/k,h)
    for path,to,host in [(cpu,runtime/'work/chemview','linux-amd64'),(win,install/'chemview.exe','windows-amd64')]:
        mirror(path,to,manifest['binaries'][host])
    stamp=source/'work/build/scene-version.json';assert read(stamp)==meta['stamp']
    mirror(stamp,runtime/'work/build/scene-version.json',sha(stamp))
    for k,info in evidence.items():
        js=install/'pages'/(k+'.js')
        data=js.read_bytes()
        assert info['matches'] and sha_bytes(data)==info['js']==manifest['files']['pages/'+k+'.js']
        prefix=('window.chemPage("'+k+'","data:image/webp;base64,').encode()
        assert data.startswith(prefix) and data.endswith(b'");')
        decoded=base64.b64decode(data[len(prefix):-3],validate=True)
        assert sha_bytes(decoded)==info['decoded'] and len(decoded)==info['bytes']
        f=o.reference/'pages'/(k+'.webp')
        if not (install/'pages'/(k+'.webp')).exists():
            mirror(f,install/'pages'/(k+'.webp'),info['decoded'])
        assert sha(install/'pages'/(k+'.webp'))==info['decoded']
        cfg['pageBytes']+=1
    cfg.update(finished=utc(),sourcePageHashes=sha(o.science/'page-bytes.json'))
    dumps(dst/'replica.json',cfg)
    print('files',cfg['rootEntries'],'pages',cfg['pageBytes'],flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ('assembly','science','source','reference','out'):p.add_argument('--'+k,type=Path,required=True)
    replicate(p.parse_args())
