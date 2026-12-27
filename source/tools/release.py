"""Build private, offline-first distributions from the reviewed snapshot.

Run after building the service and web assets. Copies only allowlisted product files.
The release tree never contains a teacher workspace, a test profile, or credentials.
"""
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED,ZIP_STORED
import hashlib,subprocess,argparse,json,os,shutil,sys,re
root=Path(__file__).resolve().parents[1];os.chdir(root)
p=argparse.ArgumentParser()
p.add_argument('--target',default='work/repo')
p.add_argument('--version',default='1.0.0')
p.add_argument('--platforms',default='windows-amd64,linux-amd64,windows-arm64,linux-arm64,darwin-amd64,darwin-arm64')
p.add_argument('--keep-bins',action='store_true')
p.add_argument('--draft',action='store_true',help='permit missing media while developing')
p.add_argument('--portable',action='store_true',help='also package a Windows x64 ZIP')
p.add_argument('--exe-only',action='store_true')
args=p.parse_args()
target=Path(args.target).resolve()
assert target.is_relative_to(root/'work') and len(target.relative_to(root).parts)>1
assert re.fullmatch('[a-z0-9.-]{1,24}',args.version)
target.mkdir(parents=True,exist_ok=True)
D=Path('dist');K=Path('pack');O=Path('output');O.mkdir(exist_ok=True)
def metadata(content):return (json.dumps(content,ensure_ascii=False,indent=1,sort_keys=True)+'\n').encode()
def sha256(path):
 with open(path,'rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def outfile(dst,data):
 dst.parent.mkdir(exist_ok=True,parents=True)
 if dst.is_file() and dst.read_bytes()==data:return
 dst.write_bytes(data)
def build(platform):
 os_name,arch=platform.split('-')
 assert os_name in ('windows','darwin','linux') and arch in ('arm64','amd64')
 binary=target/'runtime'/platform/('chemview.exe' if os_name=='windows' else 'chemview')
 if not (args.keep_bins and binary.exists()):
  print('build',platform,flush=True)
  subprocess.run(['go','build','-trimpath','-buildvcs=false','-ldflags','-s -w','-o',str(binary),'.'],cwd='server',check=True,env=dict(os.environ,GOOS=os_name,GOARCH=arch,CGO_ENABLED='0'))
  binary.chmod(0o755)
 return binary
platforms={k:build(k)for k in args.platforms.split(',')}
if args.exe_only:exit()
from tools.workplugin import build_plugins,release as bridge_dir,offer_plugin
build_plugins(platforms,args.version)
def ident(path,default):return path.as_posix() if path else default
def gather():
 doc=json.loads((D/'data/library.json').read_text())
 files={}
 def add(f,rel=None):
  assert f.is_file() and not f.is_symlink(),f
  key=rel or f.relative_to(D).as_posix()
  assert key not in files and '\\' not in key and key[:1]!='.' and '..' not in key,key
  files[key]=f
 for name in ('index.html','app.js','app.css','app.js.LEGAL.txt','data/library.json','data/chemistry.sqlite','data/models.json','data/scope.json','data/stage.html'):
  add(D/name)
 for weight in ('Regular','Bold'):add(D/'data/fonts'/f'NotoSansCJKsc-{weight}.otf')
 for q,book in enumerate(doc['books'],1):
  add(D/'books'/book['asset']);assert sha256(D/'books'/book['asset'])==book['sha256']
  add(D/'pages'/str(q)/'cover.webp')
  for page in range(1,book['pages']+1):add(D/'pages'/str(q)/f'{page}.js')
 for page in doc['pages']:
  for n,_ in enumerate(page['figures'],1):
   add(D/'previews'/f"{page['book']}_{page['pdf']}_{n}.webp")
 for asset in doc['assets']:
  for ext in ['webp','thumb.webp','glb','svg','mp4']:
   if ext=='glb' and asset.get('parts'):continue
   if ext not in ('webp','thumb.webp') and ext not in asset['formats']:continue
   f=D/'data/media'/(asset['key']+'.'+ext)
   if args.draft and not f.exists():continue
   add(f)
  if asset.get('stepCount'):
   stem=asset['key']
   add(D/'data/media'/(stem+'.steps.json'))
   for step in range(1,asset['stepCount']+1):
    add(D/'data/media'/f"{stem}.s{step:02d}.webp")
    if 'svg'in asset['formats']:add(D/'data/media'/f"{stem}.s{step:02d}.svg")
 for k in [*platforms,*sorted(set("win.json" if x.startswith("windows-")else "unix.json" for x in platforms))]:
  add(bridge_dir/k,"workplugin/"+k)
 for sub in ('skill','guides','licenses'):
  for f in sorted((K/sub).rglob('*')):
   if f.is_file() and f.suffix.lower() in ('.md','.txt','.html','.json'):add(f,f.relative_to(K).as_posix())
 add(K/'教案/空间结构与极性.docx','examples/空间结构与极性.docx')
 add(Path('tools/field_sheet.html'),'guides/希沃课堂记录单.html')
 for name in ('polarity.html','preview.pdf','powerpoint.zip','plan.docx'):
  path=D/'examples'/name
  assert sha256(path)==sha256(K/'examples'/name),path
  add(path)
 assert sha256(D/'examples/plan.docx')==sha256(K/'教案/空间结构与极性.docx')
 if not args.draft:
  for k in ('guides/题库.md','guides/个人资料.md','skill/references/extension.md','skill/references/pptx.md','licenses/NOTICE.md','guides/使用指南.md'):assert k in files,k
 return files
def write(z,k,f,force_store=False):
 data=f if type(f)==bytes else Path(f).read_bytes()
 info=ZipInfo(k,(2026,12,26,0,0,0))
 info.create_system=3
 info.external_attr=0o100644<<16
 method=ZIP_STORED if force_store or Path(k).suffix in ('.png','.jpg','.webp','.mp4','.docx') else ZIP_DEFLATED
 z.writestr(info,data,method,compresslevel=5)
files=gather()
info={'format':1,'version':args.version,'files':{k:sha256(f) for k,f in files.items()},'payload':{},'binaries':{k:sha256(b)for k,b in platforms.items()}}
# Group files by classroom use to avoid replacing all of them on minor updates.
groups={}
for k in files:
 s=k.split('/')
 group=s[0]
 if group=='data' and s[1]=='media':group='media-'+s[2].split('.')[-1]
 if group=='pages':group='pages-'+s[1]
 if group=='previews':group='figures-'+s[1][0]
 if group in ('data',) or len(s)==1:group='viewer'
 groups.setdefault(group,[]).append(k)
def commit_segment(group,i,items):
 if not items:return
 key=f'payload/{group}-{i:02}.zip';zpath=target/key
 zpath.parent.mkdir(exist_ok=True)
 now=hashlib.sha256(metadata({k:info['files'][k]for k in items})).hexdigest()
 cache=root/'work'/'segments'/now
 if cache.is_file() and zpath.is_file() and sha256(zpath)==cache.read_text():
  info['payload'][key]=cache.read_text()
  return
 with ZipFile(zpath,'w')as z:
  for k in sorted(items):write(z,k,files[k])
 assert zpath.stat().st_size<45*2**20,zpath
 info['payload'][key]=sha256(zpath)
 outfile(cache,info['payload'][key].encode())
for group,entries in sorted(groups.items()):
 size=0;part=[];i=1
 for k in sorted(entries):
  n=files[k].stat().st_size+500
  if size+n>44.65*2**20 and part:
   commit_segment(group,i,part)
   part=[];size=0;i+=1
  part.append(k);size+=n
 commit_segment(group,i,part)
for f in (target/'payload').glob('*.zip'):
 if f.relative_to(target).as_posix() not in info['payload']:f.unlink()
outfile(target/'distribution.json',metadata(info))
for f in Path('distribution').iterdir():
 if f.is_file():
  outfile(target/f.name,f.read_bytes())
  if f.suffix=='.sh':(target/f.name).chmod(0o755)
names=[*platforms.values(),target/'distribution.json',target/'install.sh',target/'install.cmd']
if 'windows-amd64' in platforms:
 names.extend(offer_plugin(target,'windows-amd64',files,O/'ChemistryVision-Kimi-Work-Windows.zip'))
outfile(target/'SHA256SUMS',''.join(sha256(f)+'  '+f.relative_to(target).as_posix()+'\n' for f in names).encode())
print(len(files),'resources,',len(info['payload']),'volumes,',sum(f.stat().st_size for f in files.values())>>20,'MiB installed',sha256(target/'distribution.json')[:10],flush=True)
if args.portable:
 key='windows-amd64';path=O/'ChemistryVision-Windows-x64.zip'
 meta=dict(info,payload={},binaries={key:info['binaries'][key]})
 with ZipFile(path,'w')as z:
  for k in sorted(files):write(z,k,files[k])
  write(z,'chemview.exe',platforms[key]);write(z,'distribution.json',metadata(meta))
  for f in sorted(K.glob('*.cmd')):write(z,f.name,f)
  for f in [K/'AGENTS.md',K/'教案/空间结构与极性.docx',K/'使用前请读.txt']:
   if f.exists():write(z,f.relative_to(K).as_posix(),f)
 checksum=sha256(path)
 outfile(O/(path.name+'.sha256'),(checksum+'  '+path.name+'\n').encode())
 print('portable',path,path.stat().st_size>>20,'MiB',checksum)
