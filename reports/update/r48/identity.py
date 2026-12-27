"""Verify lecture and genuine native files against the ZIP and release manifest independently."""
from pathlib import Path
from zipfile import ZipFile
from export import read,sha,digest,need,save,now
import json,sys,io,lzma
from mesh_gui import deck_objects
def descriptor(raw):
 return json.JSONDecoder().raw_decode(raw.decode().split('id="native-data">',1)[1])[0]
def inspect(out,dist,release,app,ppt,kit,prior):
 release_hash=sha(release);need(release_hash=='cc62538037120c8681e8c8e237794395d85ba5dc77d09264c1f54ca90417f189','发行版本不同')
 f=read(release)['files']
 r=dict(started=now(),script=sha(Path(__file__)),release=release_hash,files={},prior=sha(prior),current=sha(kit),viewer=sha(app),pptx=sha(ppt))
 for key in ('app.js','app.css','index.html','data/stage.html','data/chemistry.sqlite','data/library.json','data/models.json','data/media/bc0558825d3f9f2c31.glb'):
  h=sha(dist/key);need(h==f[key],'快照与发行清单不符 '+key);r['files'][key]=h
 need(r['files']['app.js'].startswith('f7d64d12')and r['files']['data/stage.html']=='2d7333d92947adea88b4c9aaa32902d745de7ed4e751c5b393c2f4a27cdabc7c','入口或模板变化')
 need(r['prior']=='b43ef807583cf677f53dea712c1230bd942c632d2cf4cb42fe8db6d0972cea8a'and r['current']=='67da851033eaafaec02e2b547446253efad603524da9af9b6f65c349655ae17c','指定课堂版本不符')
 with ZipFile(kit)as z,ZipFile(prior)as old:
  name='三维/ChemistryVision-3D.html';raw=z.read(name)
  need(digest(raw)==r['viewer']=='0b41f6b0cbe01867581647f89ade4c001472ccaeeef785342ac7873be7bea67d','独立网页与包内有差异')
  m,n=descriptor(old.read(name)),descriptor(raw)
  r['previousStamp']=m['stamp'];r['stamp']=n['stamp']
  r['embeddedChanges']=[k for k in sorted(m.keys()|n.keys()) if m.get(k)!=n.get(k)]
  need(r['embeddedChanges']==['stamp'],'内嵌模型数据变化')
  q=json.loads(z.read('三维/catalog.json'));r['counts']=q['counts']
  need(q['stamp']==n['stamp']==json.loads(z.read('课堂索引.json'))['version']and n['stamp']['build']=='228b2e9e54286732','构建号不符')
  need(q['sha256']==r['viewer'] and q['assets']==json.loads(old.read('三维/catalog.json'))['assets'],'三维索引有变化')
  manifest={k:h for h,k in (s.split('  ',1)for s in z.read('三维/SHA256SUMS.txt').decode().splitlines())}
  for k,h in manifest.items():need(digest(z.read('三维/'+k))==h,'三维清单不符 '+k)
  r['nativeManifestItems']=len(manifest)
  r['models']={};r['pointClouds']={};byhash={}
  for k,v in q['assets'].items():
   if v['kind']=='cloud':
    need('file'not in v and 'sha256'not in v and k in n['catalog'],'轨道点云分类异常')
    r['pointClouds'][k]=dict(name=v['name'],source=v['source'],origin=v['origin']);continue
   key='三维/'+v['file'];h=digest(z.read(key));need(h==v['sha256']==n['catalog'][k]['sha256']==digest(old.read(key)),'三维对象来源不符 '+key)
   r['models'][k]=dict(file=key,sha256=h);byhash[h]=k
  need(len(r['models'])==438 and len(r['pointClouds'])==7,'模型、点云数量异常')
  r['deck']=json.loads(z.read('课堂索引.json'))['pptx']
  need(digest(z.read(r['deck']))==r['pptx']==digest(old.read(r['deck'])),'课件已变化')
  r['slides'],r['objects']=deck_objects(ppt,byhash)
  need(r['slides']==12 and [x['number']for x in r['objects']]==[1,4,5,5,6,6,11]and all(x['id']for x in r['objects']),'课件说明与实际不符')
  info=z.read('使用说明.txt').decode();r['guide']=[s.strip()for s in info.splitlines()if any(k in s for k in ['查看网格','原件','定位','须实测'])]
  need(all(t in info for t in ['保存与取材 → 查看网格','1、4、5、6、11','7 个库内原件','本包未在学校希沃真机验收']),'说明缺失')
  a,b=[x.read('00-打开化学视界.html').decode()for x in (old,z)]
  need(a.replace(m['stamp']['build'],n['stamp']['build'])==b,'首页除发行号还有变化')
  r['landingPage']=digest(b.encode())
 r['finished']=now();save(out/'identity.json',r)
 print('发行号',r['release'][:10],'课件页数',r['slides'],'三维对象',len(r['objects']),'独立文件',len(r['models']),'页面数据差异',r['embeddedChanges'])
if __name__=='__main__':inspect(*(Path(v)for v in sys.argv[1:]))
