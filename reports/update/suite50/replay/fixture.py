"""Recreate the release from independently checksummed inputs without writing to the working build."""
from pathlib import Path
import json,sys,gzip,lzma,base64,argparse,hashlib,shutil,os,re,zipfile,datetime
STAMP={'version':'1.0.0','build':'69350c6f0f146867','sceneVersion':'75ca6398b267311f'}
LIB='180ad28b38668bc8246833e86731f1d673a985e3a33892077d3d30d6d5f89760'
APP='ebcf11102eff5baa04e772515417bc70c21919fe64601eda876974f526920d34'
CLI='6d59ee1d7f4c4ce0e628bbc409efb4d5257e04786c00735709cce735e07b936f'
def digest(b):return hashlib.sha256(b).hexdigest()
def sha(path):
    with Path(path).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(f):return json.loads(Path(f).read_bytes())
def save(f,d):
    with f.open('x')as out:json.dump(d,out,ensure_ascii=False,indent=1)
def utc():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def validate(k):
    assert not Path(k).is_absolute() and '..'not in Path(k).parts and ':'not in k and chr(92)not in k
    return k
def prepare(o):
    root=o.out.resolve();rep=o.repo.resolve();source=o.source.resolve();ref=o.reference.resolve()
    assert root.is_relative_to(Path('work/seewo-audit').resolve()) and not(root/'runtime').exists()
    control=root/'control';control.mkdir(parents=True,exist_ok=True)
    path=rep/'distribution.json';assert sha(path)==o.manifest
    manifest=read(path);files=manifest['files']
    assert len(files)==len({k.casefold()for k in files}) and files['app.js']==APP
    assert read(source/'work/build/scene-version.json')==STAMP
    assert sha(source/'output/ChemistryVision-3D.html')==LIB
    assert manifest['binaries']['linux-amd64']==sha(source/'work/chemview')==CLI
    runtime=root/'runtime';dist=runtime/'dist';dist.mkdir(parents=True)
    info=dict(start=utc(),distribution=o.manifest,files=len(files),version=STAMP,source={},launchers={},runtime={},
              evidenceSheets=0,standalone={},script=sha(Path(__file__)),developerLinuxHost=CLI)
    def add(a,b,h,copy=False):
        b.parent.mkdir(exist_ok=True,parents=True)
        assert b.is_relative_to(runtime)and not b.exists()and a.is_file()and not a.is_symlink()
        if copy or a.stat().st_dev!=b.parent.stat().st_dev:shutil.copy2(a,b)
        else:os.link(a,b)
        assert sha(b)==h,(b.relative_to(runtime).as_posix(),'SHA mismatch')
    for i,(k,h)in enumerate(files.items(),1):
        validate(k)
        a=source/'dist'/k
        if not a.is_file():
            assert k=='examples/空间结构与极性.docx' and h==files['examples/plan.docx']
            with zipfile.ZipFile(rep/'payload/examples-01.zip')as zip:
                b=zip.read(k);assert digest(b)==h
                (dist/k).parent.mkdir(exist_ok=True,parents=True)
                (dist/k).write_bytes(b)
            info['payloadOnly']={k:h}
        else:add(a,dist/k,h,k in ('app.js','app.css','data/stage.html','index.html') or k.startswith('skill/'))
        if i%4000==0:print('content',i,'/',len(files),flush=True)
    for k in ['01-打开化学视界.cmd','10-希沃课堂演练.cmd','11-分子的空间结构与极性.cmd']:
        p=source/'pack'/k;val=sha(p);info['launchers'][k]=val;add(p,dist/k,val,True)
    for key,sub in [('linux-amd64','work/chemview'),('windows-amd64','dist/chemview.exe')]:
        p=rep/'runtime'/key/Path(sub).name;h=manifest['binaries'][key];info['runtime'][key]=h
        assert sha(p)==sha(source/sub)==h
        add(source/sub,runtime/sub,h)
    stamp=source/'work/build/scene-version.json';add(stamp,runtime/'work/build/scene-version.json',sha(stamp),True)
    for f in (source/'src').rglob('*'):
        if f.is_file():
            k=f.relative_to(source).as_posix();h=sha(f);info['source'][k]=h;add(f,runtime/k,h,True)
    for f in sorted((source/'output').iterdir()):
        if f.is_file():
            h=sha(f);info['standalone'][f.name]=h
            add(f,runtime/'output'/f.name,h)
    for name,h in files.items():
        match=re.fullmatch(r'pages/(\d+)/(\d+)\.js',name)
        if match:
            k='/'.join(match.groups());name='pages/'+k+'.webp'
            raw=(dist/('pages/'+k+'.js')).read_bytes()
            prefix=('window.chemPage("'+k+'","data:image/webp;base64,').encode()
            assert raw.startswith(prefix)and raw.endswith(b'");')
            check=digest(base64.b64decode(raw[len(prefix):-3],validate=True))
            if (dist/name).is_file():assert sha(dist/name)==check
            else:add(ref/name,dist/name,check)
            info['evidenceSheets']+=1
    assert info['evidenceSheets']==778
    for k,v in manifest['binaries'].items():
        loc=rep/'runtime'/k/('chemview.exe' if k.startswith('windows-')else'chemview')
        assert sha(loc)==v
    actual={};count=0
    for k,v in manifest['payload'].items():
        z=rep/validate(k)
        if not z.is_file():z=rep/'payload'/validate(k)
        assert sha(z)==v,k
        with zipfile.ZipFile(z)as pack:
            for record in pack.infolist():
                if record.is_dir():continue
                name=validate(record.filename)
                assert name not in actual and name in files,name
                with pack.open(record)as blob:h=hashlib.file_digest(blob,'sha256').hexdigest()
                assert files[name]==h,name
                actual[name]=h
        count+=1
    assert actual==files
    (control/'distribution.json.gz').write_bytes(gzip.compress(path.read_bytes(),compresslevel=2,mtime=0))
    info.update(payload=count,packedMatches=len(actual),checkedBinaries=manifest['binaries'],finished=utc(),
        scope='逐包解压至内存，对照本地副本和每项文件摘要。增加核查用的 778 张图、三个启动脚本、程序、源码与教师下载件。')
    save(control/'fixture.json',info)
    print('release',info['distribution'],info['payload'],info['files'],'images',info['evidenceSheets'])
if __name__=='__main__':
    a=argparse.ArgumentParser()
    for arg in ['repo','source','reference','out']:a.add_argument('--'+arg,type=Path,required=True)
    a.add_argument('--manifest',required=True)
    prepare(a.parse_args())
