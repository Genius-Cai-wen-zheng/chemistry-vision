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
  m=read(folder/'export.json');f=read(folder/'first/actual.json')
  need(m['script']==sha(root/'export.py') and f['script']==sha(root/'first.py')and len(f['checks'])==5,'首次录入失配')
  need(not f['external']and not f['errors'],'首次异常')
  for t in f['checks']:
   if t.get('key'):
    need(t['images']==(0 if mode=='old'else 1),'修前修后缺图数量不同')
    if mode=='new':need(t['same'],'修后原图不同')
   else:
    current=t['current'];target=m['materials'][current['active']]['name']
    ok=target in current['title'] and target in t['caption']
    need(ok==(mode=='new'),'标题复测不同')
 for kind,count,issues,opened,displayed,script in [('run',113,0,33,33,'operation.py'),('cross',109,3,32,26,'cross.py')]:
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
 pkg=root/'classroom';ev=read(pkg/'e840cf44/evidence.json');pages=read(pkg/'pages/actual.json')
 delta=read(pkg/'delta.json');pictures=read(pkg/'images.json')['pages'];catalog=read(pkg/'catalog/actual.json')
 need(pages['zip']==delta['new']==catalog['zip']==ev['sha256'],'随堂版本不同')
 need(len(ev['cases'])==79 and all(c['conclusion']=='通过'for c in ev['cases']),'随堂课堂项目变化')
 need(len(pages['checks'])==15 and all(c['passed']for c in pages['checks'])and not pages['external']and not pages['errors'],'网页实测变化')
 calls=[x for c in pages['checks']for x in c['calls']];need(len(calls)==103 and all(x['matched']and x['returned']and x['imageSHA']==pictures[x['key']]['imageSHA']for x in calls),'随堂开窗或页图不一致')
 need(len(pictures)==25 and len(catalog['checks'])==6 and all(c['matched']and c['return']for c in catalog['checks']),'目录或图片出现差异')
 print('原始文件',len(files),'归档内链接',links,'截图',images,'均通过完整性检查。P2 及真机待验保留。')
if __name__=='__main__':check(Path(sys.argv[1])if len(sys.argv)>1 else Path(__file__).parent)
