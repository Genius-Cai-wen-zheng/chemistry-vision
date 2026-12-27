"""Build the native Kimi Work plugin for each supported host."""
from pathlib import Path
import shutil,subprocess,json,os,re
from zipfile import ZipFile,ZIP_DEFLATED,ZipInfo
release=Path('work/build/workplugin')
def manifest(win,version):
 cmd='./cv-link'+('.exe' if win else '')
 prefilter=re.search(r'const hookPrefilter = `([^`]+)`',Path('server/scope.go').read_text()).group(1)
 return dict(id="chemistry-vision",name="chemistry-vision",version=version,displayName="化学视界",
    description="高中化学私有参考库。跨册查教材原页、图表、三维演示，按你的教案和风格做课件，也可以带依据编辑个人版本。",
    interface=dict(displayName="化学视界",shortDescription="查教材，选演示，做课件。按原页核对出处。",defaultPrompt=["用本地课本对比水和氨的键角，附上可旋转的对照模型。","根据教案需要补充哪几张教材原图？请逐张标明出处。","把上次的气体平衡讲解卡换成深蓝底大字，重查原页，另存草稿。"]),
    trustLevel="local-process",
    skills=["./skills"],mcpServers={"chemview":dict(transport="stdio",command=cmd,args=["mcp"],deferred=True,toolTimeoutMs=230000)},
    hooks=[dict(event="UserPromptSubmit",matcher=prefilter,command=cmd+" context",timeout=8)],
    systemPrompt="遇到高中课程能涵盖的化学问题或化学备课、教案、PPTX、网页讲课、实验、方程式和素材编辑，请主动用 chemistry-vision:high-school-chemistry 技能和本机 chemview MCP 查实物出处。未明确说高中也适用。允许查公开资料并独立判断。工具可能需先搜索后调用，重复连接用一套即可。不相关请求无需查库。只在用户授权范围使用私有材料，不上传原页、笔记和教案到其他服务。改稿须查证、保存新草稿，禁止覆盖原稿或替教师批准。")
def build_plugins(platforms,version):
 release.mkdir(parents=True,exist_ok=True)
 for key in platforms:
  system,arch=key.split('-')
  slug='win' if system=='windows' else 'unix'
  (release/(slug+'.json')).write_text(json.dumps(manifest(slug=='win',version),ensure_ascii=False,indent=2)+'\n')
  binary=(release/key).absolute()
  subprocess.run(['go','build','-trimpath','-buildvcs=false','-ldflags','-s -w','-o',str(binary),'./cmd/workbridge'],cwd='server',check=True,env=dict(os.environ,GOOS=system,GOARCH=arch,CGO_ENABLED='0'))
  binary.chmod(0o755)

def local_files(key,files):
 yield 'kimi.plugin.json', release/('win.json' if key.startswith('windows-')else'unix.json')
 yield 'cv-link.exe' if key.startswith('windows-')else'cv-link', release/key
 for rel,path in files.items():
  if rel.startswith('skill/'):yield 'skills/high-school-chemistry/'+rel[6:],path

def offer_plugin(target,key,files,zip_path=None):
 folder=target/'kimi-work'
 folder.mkdir(exist_ok=True,parents=True)
 names=set()
 for rel,p in local_files(key,files):
  copy=folder/rel
  names.add(rel)
  copy.parent.mkdir(exist_ok=True,parents=True)
  if not copy.exists() or copy.read_bytes()!=p.read_bytes():shutil.copyfile(p,copy)
  copy.chmod(0o755 if rel.startswith('cv-link')else 0o644)
 if zip_path:
  with ZipFile(zip_path,'w')as z:
   for rel in sorted(names):
    item=ZipInfo(rel,(2026,12,26,0,0,0))
    item.create_system=3; item.external_attr=(0o100755 if rel.startswith('cv-link')else 0o100644)<<16
    z.writestr(item,(folder/rel).read_bytes(),compress_type=ZIP_DEFLATED)
 return [folder/rel for rel in sorted(names)]

if __name__=='__main__':
 import sys
 keys=sys.argv[1:]or['linux-amd64','windows-amd64']
 build_plugins(keys,'1.0.0')
 files={f.relative_to('pack').as_posix():f for f in Path('pack/skill').rglob('*')if f.is_file()}
 for key in keys:offer_plugin(Path('work/kwork/demo')/key,key,files)

