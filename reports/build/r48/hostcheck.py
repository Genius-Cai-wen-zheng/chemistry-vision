from pathlib import Path
import json,hashlib,subprocess,os
from tools.workplugin import build_plugins
repo=Path('../repo')
m=json.loads((repo/'distribution.json').read_bytes())
targets=['windows-amd64','linux-amd64','windows-arm64','linux-arm64','darwin-amd64','darwin-arm64']
out=Path('../ver48/host-builds.json')
test={'version':m['version'],'go':subprocess.check_output(['go','version'],text=True).strip(),'binaries':{},'plugins':{}}
for name in targets:
 print(name,flush=True)
 system,arch=name.split('-')
 binary=Path("work/qa") / ('chemview.exe' if system=='windows' else 'chemview')
 binary.parent.mkdir(parents=True,exist_ok=True)
 subprocess.run(['go','build','-trimpath','-buildvcs=false','-ldflags','-s -w','-o',str(binary.absolute()),'.'],cwd='server',check=True,env=dict(os.environ,GOOS=system,GOARCH=arch,CGO_ENABLED='0'))
 data=binary.read_bytes()
 f=repo/'runtime'/name/binary.name
 assert data==f.read_bytes()
 digest=hashlib.sha256(data).hexdigest()
 assert digest==m['binaries'][name]
 test['binaries'][name]=digest
 build_plugins([name],m['version'])
 for key in (name,'win.json' if system=='windows' else 'unix.json'):
  raw=Path('work/build/workplugin',key).read_bytes()
  sha=hashlib.sha256(raw).hexdigest()
  assert sha==m['files']['workplugin/'+key] and raw==Path('dist/workplugin',key).read_bytes()
  test['plugins'][key]=sha
 out.write_text(json.dumps(test,indent=1)+'\n')
 print(digest,'and plugin identical',flush=True)
print('6/6 main programs, 6/6 plugin bridges, 2/2 descriptors reproduced from exported source')
