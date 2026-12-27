"""Check the local portable ZIP against the candidate source and manifests.
Use --wine with an isolated Wine prefix, or --native on a Windows test machine,
only for a trusted build. This script neither installs nor configures Kimi.
"""
from pathlib import Path,PureWindowsPath
from zipfile import ZipFile
from tempfile import TemporaryDirectory
import argparse,json,subprocess,hashlib,platform,sys,shutil,os

def digest(p):
    with p.open('rb')as h:return hashlib.file_digest(h,'sha256').hexdigest()
def check(flag,why):
    if not flag:raise ValueError(str(why))
parser=argparse.ArgumentParser(description=__doc__)
modes=parser.add_mutually_exclusive_group()
modes.add_argument('--wine',action='store_true')
modes.add_argument('--native',action='store_true')
parser.add_argument('--repo',type=Path,default=Path('work/repo'))
args=parser.parse_args()
if args.native:check(os.name=='nt','--native requires Windows')
repo=args.repo.resolve()
root=Path('output')
folder=Path('work/portable-qa')
folder.mkdir(exist_ok=True,parents=True)
archive=root/'ChemistryVision-Windows-x64.zip'
plugin=root/'ChemistryVision-Kimi-Work-Windows.zip'
remote=json.loads((repo/'distribution.json').read_bytes())
checksum=digest(archive)
check(archive.with_suffix('.zip.sha256').read_text().split()==[checksum,archive.name],'checksum')
trusted={}
for line in (repo/'SHA256SUMS').read_text().splitlines():
    sha,name=line.split('  ',1)
    check(digest(repo/name)==sha,name)
    trusted[name]=sha
check(trusted['distribution.json']==digest(repo/'distribution.json'),'index')
with ZipFile(plugin)as z:
    expected={k.removeprefix('kimi-work/'):v for k,v in trusted.items()if k.startswith('kimi-work/')}
    check(len(z.namelist())==len(set(z.namelist()))and set(z.namelist())==set(expected),'plugin entries')
    for k,want in expected.items():check(hashlib.sha256(z.read(k)).hexdigest()==want,k)
result=dict(portableSHA=checksum,distributionSHA=trusted['distribution.json'],pluginSHA=digest(plugin),
    pluginFiles=len(expected),version=remote['version'],host=platform.system(),python=platform.python_version(),
    runtime='archive only')
print('package index + Work plugin verified',len(expected),flush=True)
with TemporaryDirectory(dir=folder) as temp,ZipFile(archive) as z:
    base=Path(temp).resolve()/'化学 教师 甲'
    base.mkdir()
    d=json.loads(z.read('distribution.json'))
    check(d['payload']=={} and d['format']==1 and d['version']==remote['version'] and d['files']==remote['files'],'distribution')
    wanted=d['files'].copy()
    wanted['chemview.exe']=remote['binaries']['windows-amd64']
    check(d['binaries']=={'windows-amd64':wanted['chemview.exe']} and trusted['runtime/windows-amd64/chemview.exe']==wanted['chemview.exe'],'exe manifest')
    extras=[*Path('pack').glob('*.cmd'),Path('pack/AGENTS.md'),Path('pack/教案/空间结构与极性.docx'),Path('pack/使用前请读.txt')]
    check(len(extras)>=12,'shortcuts')
    for p in extras:
        wanted[p.relative_to('pack').as_posix()]=digest(p)
    entries=z.infolist()
    check(len(set(e.filename.casefold()for e in entries))==len(entries),'duplicate name')
    check(set(z.namelist())==set(wanted)|{'distribution.json'},'unexpected entry')
    total=0
    for i,e in enumerate(entries,1):
        k=e.filename
        full=base/k
        check(not PureWindowsPath(k).drive and not k.startswith(('/','\\')) and '\\'not in k and ':'not in k and '..'not in full.parts and full.is_relative_to(base),k)
        check(0<e.file_size<120*(1<<20),k)
        total+=e.file_size
        check(total<3*(1<<30),'size')
        full.parent.mkdir(exist_ok=True,parents=True)
        with z.open(e) as src,full.open('xb') as out:shutil.copyfileobj(src,out,1<<20)
        if k!='distribution.json':check(digest(full)==wanted[k],k)
        if i%2500==0:print(i,len(entries),'files',flush=True)
    result.update(files=len(entries),unpackedBytes=total,programSHA=wanted['chemview.exe'],resources=len(d['files']))
    if args.wine or args.native:
        exe=[str(base/'chemview.exe')]
        if args.wine:
            check(os.environ.get('WINEPREFIX'),'Use a test WINEPREFIX')
            exe.insert(0,'wine64')
            result['runtime']=subprocess.check_output(['wine64','--version'],text=True).strip()
        else:result['runtime']=platform.platform()
        run=subprocess.run([*exe,'verify'],cwd=base,timeout=600,capture_output=True)
        output=run.stdout.decode('utf-8','replace').strip()
        check(run.returncode==0 and '778'in output and '65'in output,(run.returncode,output[-190:],run.stderr[-170:]))
        result['verify']=output
(folder/'result.json').write_text(json.dumps(result,ensure_ascii=False,indent=1)+'\n')
print(result)
