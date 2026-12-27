"""Verify immutable evidence, all internal links and the direct image checks without a server."""
from pathlib import Path
from collections import Counter
import hashlib,json,re,sys
from PIL import Image
from export import read,sha,need,IDS
from fixtures import run

def check(root):
 root=root.resolve();items=(root/'SHA256SUMS.txt').read_text().splitlines()
 refs={s[66:]:s[:64]for s in items}
 files={s.relative_to(root).as_posix()for s in root.rglob('*')if s.is_file() and s.name!='SHA256SUMS.txt' and '__pycache__'not in s.parts}
 need(len(items)==len(files)==len(refs)and set(refs)==files,'清单成员不同')
 links=images=0
 for name,h in refs.items():
  f=root/name;need(sha(f)==h,'指纹变化 '+name)
  if f.suffix in ('.md','.log','.txt','.json'):
   s=f.read_text();need(not re.search('/'+'workspace/|/'+'opt/codex/|/'+'tmp/',s),'绝对路径 '+name)
  if f.suffix=='.md':
   for target in re.findall(r'\]\(([^)]+)\)',s):
    path=(f.parent/target).resolve()
    need(path.is_file() and path.is_relative_to(root),'未找到相对链接 '+target);links+=1
  if f.suffix=='.jpg':
   with Image.open(f)as img:img.load()
   images+=1

 run(root,'verify')
 for mode in ('old','new'):
  folder=root/mode
  m=read(folder/'export.json')
  need(m['script']==sha(root/'export.py'),'单文件导出版本不同')
 before=read(root/'old/cross/operation.json')
 need(before['script']==sha(root/'cross.py')and len(before['cases'])==109 and [c['id']for c in before['cases']if c['conclusion']=='失败']==['V01-toBattery-direct-label','V01-toElectrolysis-direct-label','V02-toIons-direct-label'],'原 R46 结论变化')
 need(m['files']['dist/data/stage.html']=='2d7333d92947adea88b4c9aaa32902d745de7ed4e751c5b393c2f4a27cdabc7c','模板不同')
 marker=read(root/'new/markers/actual.json')
 need(marker['script']==sha(root/'markers.py')and not marker['external'] and not marker['errors'],'定位脚本或外部请求异常')
 for screen in [[1024,600],[1366,768]]:
  cells=[c for c in marker['checks']if c['screen']==screen]
  need(len(cells)==12 and sum(c['embedded']for c in cells)==6,'定位对照组错误')
  for v in cells:
   b=v['controls'];need(v['pass'] and v['reset']and v['offline'] and b['markerFits']and min(b['box'][2:])>=43.99,'实际触点变化')
   if v['embedded']:need(v['images']==1 and v['imageSHA']==m['sources'][v['key']]['sha256'] and b['count']==0,'有图入口异常')
   else:need(v['images']==0 and b['count']==1 and b['marker']=='定位' and '教材定位'in v['visible'],'缺图提示不符')
 for kind,count,issues,opened,displayed,script in [('run',113,0,33,33,'operation.py'),('cross',109,0,32,26,'cross.py')]:
  q=read(root/'new'/kind/'operation.json')
  need(not q['external'] and not q['errors'] and q['script']==sha(root/script)and len(q['cases'])==count,'过程记录失配')
  bugs=[v for v in q['cases'] if v['conclusion']=='失败'];need(len(bugs)==issues and all(v['severity']=='P2'and v['id'].endswith('-direct-label')for v in bugs),'缺陷类别变化')
  windows=[v['actual'] for v in q['cases']if 'images'in v['actual']]
  need(len(windows)==opened and sum(v['images']for v in windows)==displayed,'图片次数不同')
  for a in windows:
   key=a.get('ref',a.get('page'));h=a.get('sha256',a.get('imageSHA'))
   if a['images']:need(h==m['sources'][key]['sha256'],'原图不同 '+key)
  print(kind,'实点项',len(q['cases']),'开窗',opened,'实图',displayed,'附带 P2',len(bugs))
 for name,p in [('origins.json','origins.py'),('classroom/images.json','kit_images.py'),('classroom/materials/export.json','kit_export.py'),('classroom/delta.json','kit_pages.py'),('classroom/pages/actual.json','kit_pages.py'),('classroom/catalog/actual.json','catalog.py')]:
  need(read(root/name)['script']==sha(root/p),'脚本版本不同 '+p)
 pkg=root/'classroom';ev=read(pkg/'b43ef807/evidence.json');pages=read(pkg/'pages/actual.json')
 delta=read(pkg/'delta.json');pictures=read(pkg/'images.json')['pages'];catalog=read(pkg/'catalog/actual.json')
 need(pages['zip']==delta['new']==catalog['zip']==ev['sha256'],'随堂版本不同')
 need(len(ev['cases'])==79 and all(c['conclusion']=='通过'for c in ev['cases']),'随堂课堂项目变化')
 need(len(pages['checks'])==15 and all(c['passed']for c in pages['checks'])and not pages['external']and not pages['errors'],'网页实测变化')
 calls=[x for c in pages['checks']for x in c['calls']];need(len(calls)==103 and all(x['matched']and x['returned']and x['imageSHA']==pictures[x['key']]['imageSHA']for x in calls),'随堂开窗或页图不一致')
 need(len(pictures)==25 and len(catalog['checks'])==6 and all(c['matched']and c['return']for c in catalog['checks']),'目录或图片出现差异')
 need(len(delta['changes'])==21 and delta['amounts']==dict(members=471,standalone=12,inline=10,unique=15,imageReferences=53),'包比对数量不符')
 for trial,spacing in [('teacher',360),('fast',0)]:
  t=read(root/'ethyl'/trial/'actual.json')
  need(t['waitBetweenActionsMs']==spacing and t['offline']and not t['external'] and not t['errors']and t['script']==sha(root/'ethyl.py'),'第六课环境变化')
  need(len(t['checks'])==9 and [x['act']for x in t['steps']]==['orgStep:0','orgStep:1','orgStep:2']and all(x['pressed']=='true'for x in t['steps']),'课题或步骤变化')
  need([x['source']for x in t['checks']if x['route']=='side']==['B5-P117','B5-P52','B5-P56'],'侧栏入口不全')
  for x in t['checks']:
   need(x['pass'] and x['stepStill2']=='true'and x['imageSHA']==pictures[x['source']]['imageSHA'],'第六课图像不匹配')
   events={e['event']for e in x['events']if e['button']==x['action']and e['trusted']}
   need({'pointerdown','pointerup','click'}<=events,'缺少实际点按记录')
 import lzma
 expected=read(root/'pilot/actual.json')['files']
 need(hashlib.sha256(lzma.open(root/'ChemistryVision-3D.html.xz','rb').read()).hexdigest()==expected['ChemistryVision-3D.html'],'独立核对页不同')
 need(sha(root/'bc0558825d3f9f2c31.glb')==expected['bc0558825d3f9f2c31.glb'],'苯文件变化')
 tally={'ff-1024x600':26,'ff-1366x768':26,'ff-1920x1080':26,'ff-3840x2160':26,'touch-1024x600':40,'touch-1366x768':38,'recovery-ffx1024x600':3,'recovery-touchx1920x1080':7,'reach-3840x2160':2}
 bugs=[]
 for loc,ct in tally.items():
  path=root/'native'/loc;t=read(path/'actual.json')
  need(t['sources']==expected and len(t['cases'])==ct and not t['errors'] and not t['external'] and t['offline']==('ff'in loc),'核对页来源或环境变化')
  need(t['script']==sha(root/'mesh_gui.py')and t.get('finished'),'核对页异常')
  for key,name in [('gestureScript','mesh_touch.py'),('recoveryScript','recovery.py'),('reachScript','reach.py')]:
   if key in t:need(t[key]==sha(root/name),'脚本来源不符 '+name)
  for c in t['cases']:
   if c['conclusion']!='通过':bugs.append((loc,c['id'],c['severity']))
   if c['id'] in ['ppt-report','glb-report']:
    a=c['actual'];doc=read(path/a['file'])
    need([i['sha256']for i in doc['rows']]==a['digestList']==a['expected'],'下载的核对记录不同')
   if c['id'].startswith('slide-'):
    v=t['expected']['rows'][int(c['id'][6:])-1];a=c['actual']
    need(a['id']==v['id'] and a['active']=='true' and a['ref']==v and a['zoom']==1,'所选对象不对应')
 need(bugs==[('ff-3840x2160','ppt-size','P2'),('reach-3840x2160','initial-list','P2')],'与保留的 P2 不同')
 print('保留原始失效与复验记录。希沃真机及 PowerPoint 放映未核验。')
 print('原始文件',len(files),'归档内链接',links,'截图',images,'均通过完整性检查。P2 及真机待验保留。')
if __name__=='__main__':check(Path(sys.argv[1])if len(sys.argv)>1 else Path(__file__).parent)
