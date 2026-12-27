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
 origin=read(root/'origins.json');need(origin['script']==sha(root/'origins.py'),'原书核对脚本不同')
 for folder,checks,opened,absent,turns in [('old',98,27,4,5),('new',111,32,0,8)]:
  d=root/folder;m=read(d/'export.json');q=read(d/'run/operation.json')
  need(m['script']==sha(root/('controls/webp_export.py'if folder=='old'else'export.py')),'原服务导出脚本与归档不同')
  need(q['script']==sha(root/'operation.py') and len(q['cases'])==checks and m['materials']==q['materials'],'主流程脚本或数量不同')
  for a in [q,read(d/'first/actual.json'),read(d/'edge/actual.json')]:
   need(not a['external'] and not a['errors'],'存在未报告的浏览器异常')
  need(read(d/'edge/actual.json')['script']==sha(root/'edge.py'),'边界脚本变化')
  misses=success=orients=0
  for c in q['cases']:
   if c['conclusion']=='失败':
    need(c['severity']=='P2','出现其他失败')
    if c['id'].endswith('orientation'):orients+=1
    else:need(c['actual']['images']==0,'页图异常分类');misses+=1
   a=c['actual']
   if a.get('images'):
    k=a['ref'];need(a['sha256']==m['sources'][k]['sha256']==origin['images'][k]['sha256'],'与原书不符 '+k);success+=1
  need(misses==absent and success+misses==opened and orients==turns,'数量与文档不同')
  print(folder,'页窗',opened,'实图',success,'仅定位',misses,'旋转后复位',orients)
 need(read(root/'new/upright/actual.json')['script']==sha(root/'upright.py'),'复位脚本变化')
 need(read(root/'manifest-comparison.json')['script']==sha(root/'manifest_diff.py'),'分卷比较脚本变化')
 need(read(root/'new/linux-runtime.json')['verification']['script']==sha(root/'release_host.py'),'发行程序核对脚本变化')
 e=read(root/'classroom/ba912344/evidence.json')
 need(len(e['cases'])==79 and all(c['conclusion']=='通过'for c in e['cases']),'随堂包结果变化')
 c=read(root/'classroom/catalog/comparison.json')
 need(c['script']==sha(root/'catalog.py')and len(c['cases'])==6 and sum(len(v['clicks'])for v in c['cases'])==14 and all(v['ok']for v in c['cases']),'课程总表结果变化')
 print('指纹',len(files),'内部链接',links,'实际解码截图',images,'完整性通过，已记录的 P2 和现场待验仍保留。')
if __name__=='__main__':check(Path(sys.argv[1])if len(sys.argv)>1 else Path(__file__).parent)
