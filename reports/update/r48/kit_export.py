"""Use the actual application service in an isolated, disposable profile."""
from pathlib import Path
import argparse,asyncio,base64,hashlib,json,os,shutil,tempfile
from datetime import datetime,timezone
from importlib.metadata import version
from mcp import ClientSession,StdioServerParameters
from mcp.client.stdio import stdio_client
IDS=['demos/ions', 'demos/organic/2', 'demos/motion', 'demos/ph', 'demos/organic/56', 'lab/mol/H2O/CO2', 'lab/mol/CH4', 'lab/mol/CH4/NH3', 'lab/mol/H2O/NH3', 'lab/mol/CCl4', 'explore/x4-vectors', 'explore/x4-pairs', 'lab/mol/H2O', 'lab/mol/CO2', 'explore/x4-centers']
def sha(f):
 with f.open('rb')as io:return hashlib.file_digest(io,'sha256').hexdigest()
def digest(b):return hashlib.sha256(b).hexdigest()
def read(f):return json.loads(f.read_bytes())
def save(f,d):f.write_text(json.dumps(d,ensure_ascii=False,indent=1)+'\n',encoding='utf8')
def need(v,n):
 if not v:raise ValueError(n)
def data(f):
 raw=f.read_text()
 return json.JSONDecoder().raw_decode(raw.split('<script id="visual-data" type="application/json">',1)[1])[0]
def decode(src):return base64.b64decode(src.partition(',')[2],validate=True)
def pagebytes(f):
 if f.suffix=='.webp':return f.read_bytes()
 raw=f.read_text().strip()
 need(raw.startswith('window.chemPage(') and raw.endswith(');'),'页图外壳格式')
 k,u=json.loads('['+raw[len('window.chemPage('):-2]+']')
 need(k==f.parent.name+'/'+f.stem and u.startswith('data:image/webp;base64,'),'页图编号或格式错误')
 return decode(u)
def now():return datetime.now(timezone.utc).isoformat()
async def export(o):
 base=o.project.resolve();dist=base/'dist';service=base/'work/chemview'
 out=o.out.resolve();out.mkdir(parents=True,exist_ok=False);files=out/'fixtures';files.mkdir()
 stamp=read(base/'work/build/scene-version.json')
 lib=read(dist/'data/library.json');assets={a['id']:a for a in lib['assets']if a['id']in IDS}
 REFS={k for a in assets.values()for k in [a['source']]+a['additional']}
 pages={p['id']:p for p in lib['pages'] if p['id']in REFS}
 inputs=['work/chemview','work/build/scene-version.json','dist/app.js','dist/app.css','dist/index.html','dist/data/library.json','dist/data/models.json','dist/data/stage.html','dist/data/chemistry.sqlite']
 for a in assets.values():
  if (dist/'data/media'/(a['key']+'.steps.json')).is_file():inputs.append('dist/data/media/'+a['key']+'.steps.json')
 def pageinput(page):
  stem='dist/pages/'+str(page['book'])+'/'+str(page['pdf'])
  return stem+('.js'if (base/(stem+'.js')).is_file()else'.webp')
 for page in pages.values():inputs.append(pageinput(page))
 def manifest():return {s:sha(base/s)for s in inputs}
 basecopy=manifest()
 need(o.build==stamp['build']and stamp['build']in (dist/'app.js').read_text(),'构建不符')
 d=dict(started=now(),stamp=stamp,files=basecopy,script=sha(Path(__file__)),release=o.label,materials={},sources={},mcp=version('mcp'))
 for k,p in pages.items():
  expected=pageinput(p)
  d['sources'][k]=dict(book=p['book'],paper=p['paper'],pdf=p['pdf'],file=expected,sha256=digest(pagebytes(base/expected)))
 params=dict(visuals=IDS,visualFormats=['html'],title='离线原书核验')
 d['request']=params
 with tempfile.TemporaryDirectory(dir=out)as name:
  temp=Path(name)
  for s in ['data','books','pages','previews']:(temp/s).symlink_to(dist/s,target_is_directory=True)
  for f in ['app.js','app.css','index.html']:shutil.copyfile(dist/f,temp/f)
  for name in ['教案','个人资料','题库','课件']:(temp/name).mkdir()
  argv=StdioServerParameters(command=str(service),args=['--root',str(temp),'mcp'],env=dict(os.environ,GOMAXPROCS='2',HOME=str(temp)))
  async with stdio_client(argv)as pipes:
   async with ClientSession(*pipes)as api:
    info=await api.initialize();d['server']=[info.serverInfo.name,info.serverInfo.version]
    resp=await api.call_tool('export_materials',params)
    need(not resp.isError,'MCP 导出失败')
    body=json.loads(resp.content[0].text)
    dest=temp/'备课素材'/Path(body['folder'].replace(chr(92),'/')).name
    md=dest/'materials.json';d['manifestSHA']=sha(md);rows=read(md)['materials']
    need([r['id']for r in rows]==IDS,'素材次序错误')
    for row in rows:
     k=row['id'];f=dest/row['files']['html'];need(f.resolve().is_relative_to(dest)and f.suffix=='.html','导出路径不符')
     shutil.copyfile(f,files/f.name)
     payload=data(f);v=payload['asset'];a=assets[k]
     need(v['id']==k and v['source']==a['source']==row['source'] and v.get('additional',[])==a['additional'],'页码元数据不符')
     images={r:digest(decode(u))for r,u in payload['images'].items()}
     need(all(h==d['sources'][r]['sha256']for r,h in images.items()),'嵌入图与 dist 页图不一致')
     d['materials'][k]=dict(file=f.name,key=a['key'],name=a['name'],size=f.stat().st_size,sha256=sha(f),primary=a['source'],additional=a['additional'],images=images,steps=len(payload.get('states')or []),tip=a.get('tip'),question=a.get('question'),guide=a.get('guide'),origin=a.get('origin'))
 need(basecopy==manifest(),'导出时原文件变化')
 d['finished']=now();save(out/'export.json',d)
 for k,m in d['materials'].items():print(k,m['file'],list(m['images']),m['sha256'][:14])
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--project',type=Path,default=Path('.'));p.add_argument('--out',type=Path,required=True)
 p.add_argument('--build',required=True);p.add_argument('--label',default='');asyncio.run(export(p.parse_args()))
