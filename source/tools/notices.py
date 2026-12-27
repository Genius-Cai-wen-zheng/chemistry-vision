"""Collect shipped license files from the locked local software installation.
PDFium notices come from the upstream Chromium 8193 PDFium wasm source bundle.
The embedded executable module itself is supplied by go-pdfium, not that bundle.
Optional PDFium license refresh uses a previously downloaded, checked archive.
"""
from pathlib import Path
import hashlib,sys,tarfile,re,subprocess
home=Path('pack/licenses');home.mkdir(exist_ok=True)
def copy(f,path):
 path.parent.mkdir(exist_ok=True,parents=True)
 path.write_bytes(f.read_bytes())
for package in ('three','lucide'):
 copy(Path('node_modules')/package/'LICENSE',home/(package+'.txt'))
def go(*args):return subprocess.check_output(['go',*args],cwd='server',text=True).strip()
sources={'Go':Path(go('env','GOROOT'))}
records=go('list','-deps','-f','{{if .Module}}{{.Module.Path}} {{.Module.Dir}}{{end}}','.','./cmd/workbridge')
for m in sorted(set(records.splitlines())):
 name,d=m.split(' ',1)
 if name=='chemview':continue
 sources[name]=Path(d)
log=[]
for name,d in sorted(sources.items()):
 log.append(name+' '+(go('version').split(' ')[2]if name=='Go'else d.name.split('@')[-1]))
 count=0
 for file in ('LICENSE','NOTICE','PATENTS'):
  if (d/file).is_file():
   copy(d/file,home/'go'/(name.replace('/','-')+'-'+file+'.txt'))
   count+=1
 assert count,name
(home/'go'/'versions.txt').write_text('\n'.join(log)+'\n')
if '--pdfium' in sys.argv:
 archive=Path('work/licenses/pdf.tgz')
 assert hashlib.sha256(archive.read_bytes()).hexdigest()=='52c8ff3dcc065439e3eb39244f25cec554768a4537a882adc42381c23475ade5'
 p=home/'pdfium'
 p.mkdir(exist_ok=True)
 with tarfile.open(archive)as bundle:
  for item in bundle:
   if not item.isfile() or not (item.name=='LICENSE'or re.fullmatch('licenses/[\\w.-]+',item.name)):continue
   (p/(Path(item.name).name+'.txt'if not item.name.endswith('.txt')else Path(item.name).name)).write_bytes(bundle.extractfile(item).read())
assert (home/'pdfium/pdfium.txt').is_file()
print(len(log),'Go runtime and modules,',len(list(home.rglob('*.txt'))),'notice files')
