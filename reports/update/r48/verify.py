"""Verify immutable evidence, all internal links and the direct image checks without a server."""
from pathlib import Path
from collections import Counter
import hashlib,json,re,sys
from PIL import Image
from export import read,sha,need,IDS
import lzma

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

 i=read(root/'identity.json');d=read(root/'classroom/delta.json');r=read(root/'association.json')
 need(i['release'].startswith('cc62538037')and i['current']==d['new']and i['prior']==d['old'],'发行标识不符')
 need(i['embeddedChanges']==['stamp']and len(i['models'])==438 and len(i['pointClouds'])==7,'模型清单变化')
 need(hashlib.sha256(lzma.open(root/'ChemistryVision-3D.html.xz').read()).hexdigest()==i['viewer']==d['items']['三维/ChemistryVision-3D.html'][1],'核对页不是包内原件')
 need(i['script']==sha(root/'identity.py')and r['script']==sha(root/'association.py'),'身份对照程序变化')
 need(len(d['items'])==471 and len(d['changes'])==10 and not d['courseDelta']and d['courseRemainingChanges']==['stamp']and not d['indexDelta'],'随堂范围有变化')
 need(sum(len(v)for v in r['previousOpening'].values())==103 and sum(r['previousCrossTests'].values())==246,'旧版范围不同')
 for key,m in i['models'].items():need(m['sha256']==d['items'][m['file']][0]==d['items'][m['file']][1],'模型变更 '+key)
 for section,runner in [('new','export.py'),('classroom/materials','kit_export.py')]:
  doc=read(root/section/'export.json')
  need(doc['script']==sha(root/runner) and doc['stamp']==i['stamp'],'导出与实际版本不同')
  need(r['sections'][section]['htmlSHA256']=={k:v['sha256']for k,v in doc['materials'].items()},'独立 HTML 导出不同')
 for name in ['scripts','inline']:
  for k,t in d[name].items():need(t['sha256']==doc['materials'][k]['sha256'],'课件或网页内容不同')
 pkg=root/'classroom';e=read(pkg/'67da8510/evidence.json');catalog=read(pkg/'catalog/actual.json');pictures=read(pkg/'images.json')['pages']
 need(e['sha256']==catalog['zip']==i['current'] and len(e['cases'])==79 and all(c['conclusion']=='通过'for c in e['cases']),'课堂检查结果变化')
 need(len(pictures)==25 and len(catalog['checks'])==6 and all(c['matched']and c['return']for c in catalog['checks']),'目录或页图不符')
 for trial,spacing in [('teacher',360),('fast',0)]:
  t=read(root/'ethyl'/trial/'actual.json')
  need(t['waitBetweenActionsMs']==spacing and t['offline']and not t['external'] and not t['errors']and t['script']==sha(root/'ethyl.py'),'第六课环境变化')
  need(len(t['checks'])==9 and [x['act']for x in t['steps']]==['orgStep:0','orgStep:1','orgStep:2']and all(x['pressed']=='true'for x in t['steps']),'课题或步骤变化')
  need([x['source']for x in t['checks']if x['route']=='side']==['B5-P117','B5-P52','B5-P56'],'侧栏入口不全')
  for x in t['checks']:
   need(x['pass'] and x['stepStill2']=='true'and x['imageSHA']==pictures[x['source']]['imageSHA'],'第六课图像不匹配')
   events={e['event']for e in x['events']if e['button']==x['action']and e['trusted']}
   need({'pointerdown','pointerup','click'}<=events,'缺少实际点按记录')
 live=root/'live-66456';q=read(live/'actual.json');w=read(live/'windows.json')
 need(q['sha256']==d['items'][q['file']][1]and q['script']==sha(root/'live.py')and w['script']==sha(root/'live_report.py') and w['raw']==sha(live/'actual.json'),'互动样课版本不符')
 need(len(q['checks'])==5 and all(c['offline']and c['passed']for c in q['checks'])and sum(x['paper']==6 for x in q['checks'])==3,'互动页与相邻流程有差异')
 hits=[a for case in w['checks']for a in case['actions']];need(len(hits)==25 and all(v['verified']for v in hits),'触点有误')
 need(not q['external'] and not q['errors'],'互动课件有异常')
 tally={'recovery-ffx1024x600':3,'recovery-touchx1920x1080':7,'lesson-1366x768':17,'reset-1920x1080':2,'trace-1920x1080':2,'scroll-1024x600':4,'scroll-1920x1080':4}
 for size in ['1024x600','1366x768','1920x1080','3840x2160']:
  tally['ff-'+size]=26;tally['reach-'+size]=2;tally['touch-'+size]=40 if size=='1024x600'else 38
  for label,t in r['layout'][size]['after'].items():need(not t['hidden']and not t['small']and not t['overflow']and t['minButton']>=43.99,'新版首屏异常')
 need(r['layout']['3840x2160']['before']['ppt']['saveOverrun']==67 and r['priorReach']==5 and r['currentReach']==0,'原 P2 证据不符')
 for loc,n in tally.items():
  path=root/'native'/loc;t=read(path/'actual.json')
  need(len(t['cases'])==n and t['counts']=={'通过':n}and not t['errors']and not t['external'],'操作结果异常 '+loc)
  need(t['offline']==t['browser'].startswith('firefox')and t['expected']['rows']==i['objects'],'环境或课件对象不同')
  need(t['script']==sha(root/'mesh_gui.py')and t['stamp']==i['stamp'],'浏览器脚本或版本不同')
  need(set(t['sources'].values())=={i['viewer'],i['pptx'],i['models']['lab/mol/C6H6']['sha256']},'文件内容不同')
  for k,name in [('reach','reach.py'),('gesture','mesh_touch.py'),('recovery','recovery.py'),('reset','reset_trace.py'),('lesson','lesson.py'),('trace','trace_tap.py'),('scroll','scroll_probe.py')]:
   if k+'Script'in t:need(t[k+'Script']==sha(root/name),'脚本不同 '+name)
  for c in t['cases']:
   a=c['actual']
   if c['id']in ['ppt-report','glb-report']:
    need([v['sha256']for v in read(path/a['file'])['rows']]==a['digestList']==a['expected'],'保存结果不同')
   if c['id'].endswith('-fit'):need(not a['hidden']and not a['overflow']and not a['small'],'控件不完整')
   if c['id'].startswith('slide-'):need(a['active']=='true'and a['id']==a['ref']['id'],'课件对象不同')
 initial=read(root/'controls/first-1920/actual.json')
 need('18000ms'in initial['exception'] and len(initial['cases'])==0,'首轮超时证据缺失')
 print('完整性校验通过。文件',len(files),'相对链接',links,'JPEG',images,'。保留最初超时，希沃和 PowerPoint 放映仍待现场验证。')
if __name__=='__main__':check(Path(sys.argv[1])if len(sys.argv)>1 else Path(__file__).parent)
