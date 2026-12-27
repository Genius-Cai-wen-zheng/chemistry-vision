"""Load only manifest files by hard links plus explicitly certified page comparands.
No source rewriting or recursive copy. The helper binary comes from runtime/linux-amd64.
"""
import os,sys,lzma,argparse,shutil,json,hashlib,datetime
from pathlib import Path
sys.path.insert(0,str(Path('acceptance').resolve()))
from evidence import sha,dump,read,AUDIT
MANIFEST='cc62538037120c8681e8c8e237794395d85ba5dc77d09264c1f54ca90417f189'
def prepare(o):
    root=o.out.resolve();rep=o.repo.resolve();sc=o.science.resolve()
    assert root.is_relative_to(AUDIT) and root!=AUDIT and not (root/'runtime').exists()
    m=rep/'distribution.json'; assert sha(m)==MANIFEST
    doc=read(m); files=doc['files']; assert len(files)==17215
    assert files=={line[66:]:line[:64] for line in lzma.open(sc/'dist.sha256.xz','rt').read().splitlines()}
    src=Path('dist').resolve()
    dst=root/'runtime';data=dst/'dist';dwork=dst/'work'
    data.mkdir(parents=True);(dwork/'build').mkdir(parents=True)
    dt=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
    info=dict(start=dt(),distribution=MANIFEST,files=len(files),launchers={},runtime={},evidenceSheets=0)
    def link(f,target,v):
        assert f.is_file() and not f.is_symlink() and target.is_relative_to(dst)
        target.parent.mkdir(parents=True,exist_ok=True)
        os.link(f,target)
        assert os.path.samefile(f,target) and sha(target)==v, f.name
    for i,(key,checksum) in enumerate(files.items()):
        assert key and not Path(key).is_absolute() and '..'not in Path(key).parts
        link(src/key,data/key,checksum)
        if i and i%2000==0: print('manifest hardlinks',i,flush=True)
    for k in ('01-打开化学视界.cmd','10-希沃课堂演练.cmd','11-分子的空间结构与极性.cmd'):
        path=rep/'source/pack'/k; v=sha(path);link(src/k,data/k,v);info['launchers'][k]=v
    for platform,fn,base in [('linux-amd64','chemview',dwork),('windows-amd64','chemview.exe',data)]:
        path=rep/'runtime'/platform/fn
        v=doc['binaries'][platform]
        assert sha(path)==v
        shutil.copy2(path,base/fn);assert sha(base/fn)==v
        if platform=='windows-amd64': assert sha(src/fn)==v
        info['runtime'][platform]=v
    info['developerLinuxHost']=sha(Path('work/chemview'))
    label=read(sc/'release-before.json')
    assert label['manifest']==MANIFEST
    link(Path('work/build/scene-version.json'),dwork/'build/scene-version.json',label['stampSHA'])
    info['version']=label['stamp']
    for key,part in read(sc/'page-bytes.json')['pages'].items():
        assert part['matches'] and files['pages/'+key+'.js']==part['js']
        rel='pages/'+key+'.webp';link(src/rel,data/rel,part['decoded']);info['evidenceSheets']+=1
    assert info['evidenceSheets']==778
    info.update(finished=dt(),scope='发行清单与镜像硬链接逐一校验。另带 778 张从发行 JS 逐字节核对的教材原图，用于检查离线导出。Linux 运行真实发行程序，Windows 程序仅核对摘要和格式。')
    dump(root/'control/fixture.json',info)
    print(info['files'],info['evidenceSheets'],info['runtime'])
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--repo',type=Path,required=True);p.add_argument('--science',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    prepare(p.parse_args())
