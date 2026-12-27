"""Derive named step sequences for PowerPoint from inputs of the actual teaching scenes."""
from tools.screens import *
import json,sys,collections,re,hashlib,io,base64
from xml.etree import ElementTree as ET
from PIL import ImageStat, ImageDraw
folder=Path('work/states');folder.mkdir(exist_ok=True)
data=Path('dist/data')
lib=json.loads((data/'library.json').read_text())
run=Path('tools/state.js').read_text()
illustrate=Path('tools/illustrate.js').read_text()
items=[a for a in lib['assets'] if a['kind']=='extra']
def open_view(t,a):
 t.goto(url+'#'+a['id'])
 t.wait_for_function('id=>document.querySelector("main").dataset.visual===id',arg=a['id'])
def batch(fn):
 with sync_playwright()as p:
  b=launch(p,False)
  errors=[]
  t=None
  for i,a in enumerate(items):
   if '--only' in sys.argv and a['id'].split('/')[-1] not in sys.argv:continue
   if t==None or i%40==0:
    if t:t.close()
    t=page(b,1600,950);t.set_default_timeout(30000)
    t.on('pageerror',lambda ex:errors.append([a['id'],str(ex)]))
   try:
    fn(t,i,a)
   except Exception as e: print('ERROR',i,a['id'],str(e)[:340],flush=True);errors.append([a['id'],str(e)])
  b.close()
  (folder/'errors.json').write_text(json.dumps(errors,ensure_ascii=False,indent=1))
  if errors:raise ValueError(errors[:1])
def inventory():
 listing={};lines=[]
 def info(t,i,a):
  open_view(t,a)
  info=t.evaluate(run,None)['info']
  listing[a['id']]=info
  def title(c):
   if 'opts' in c:return c['name']+'%s'%c['cur']+' '+('/'.join(c['opts']))
   return c['name']+' %g-%g/%g^%g'%(c['lo'],c['hi'],c['step'],c['cur'])
  lines.append(str(i)+' '+a['id'].split('/')[-1]+' '+ ' | '.join(title(c)for c in info))
 batch(info)
 (folder/'inventory.json').write_text(json.dumps(listing,ensure_ascii=False,indent=1))
 (folder/'overview.txt').write_text('\n'.join(lines)+'\n')
 print('events collected',len(listing))
if __name__=='__main__' and '--inventory' in sys.argv:
 inventory();exit()


import itertools
paths={slug:fmt for index,slug,fmt in (s.strip().split()for s in Path('tools/step_paths.txt').read_text().splitlines()if s.strip()and s[0]!='#')}
def requests(slug,cs):
 seen=set()
 for sub in paths[slug].split('+'):
  spec=[]
  expr=sub.replace('/','')
  for x in re.finditer(r'([a-z])([0-9,.\-]*)',expr):
   ix=ord(x[1])-97
   c=cs[ix]
   if x[2]:
    values=[float(v) for v in x[2].split(',')]
    lo,hi=(0,len(c['opts'])-1)if 'opts'in c else(c['lo'],c['hi'])
    if min(values)<lo or max(values)>hi:raise ValueError((c['name'],lo,hi,values))
   elif 'opts'in c:values=range(len(c['opts']))
   else:
    n=round((c['hi']-c['lo'])/c['step'])
    grid=list(range(n+1))if n<=5 else sorted(set([0,n,round((c['cur']-c['lo'])/c['step']),round(n/2)]))
    values=[round(c['lo']+k*c['step'],6) for k in grid]
   spec.append([(ix,v)for v in values])
  for query in itertools.product(*spec):
   if query not in seen:seen.add(query);yield list(query)
def lint():
 inv=json.loads((folder/'inventory.json').read_text())
 count=0
 for a in items:
  try:count+=len(list(requests(a['id'].split('/')[-1],inv[a['id']])))
  except Exception as e:print(a['id'],e)
 print('states requested',count)
if '--lint' in sys.argv:lint();exit()
def plots(t,i,a):
 slug=a['id'].split('/')[-1];k=a['key']
 target=data/'media'/(k+'.steps.json')
 if target.exists()and not ('--all' in sys.argv or '--dry' in sys.argv or '--only' in sys.argv):return
 if i%8==0:print(i,slug,flush=True)
 open_view(t,a)
 source=t.evaluate(run,None)
 cs=source['info']
 frames=[];seen=set()
 dry='--dry' in sys.argv
 for query in requests(slug,cs):
  t.evaluate(run,'reset')
  try:d=t.evaluate(run,query)
  except Exception as e:
   if '未找到选项' in str(e):continue
   raise
  settings=d.pop('info')
  d['source']=d.pop('source','') or a['source']
  d['question']=d.pop('question','') or a.get('question','')
  if d['source'] not in [a['source'],*a['additional']]:raise ValueError((a['id'],d['source']))
  key=tuple((c['name'],c['label'])for c in settings)
  if key in seen:continue
  seen.add(key)
  if not dry:
   r=t.evaluate(illustrate,dict(name=a['name'],id=a['id'],scale=2.25))
   img=base64.b64decode(r.pop('img'))
   svg=r.pop('vector')
   ET.fromstring(svg)
   assert not re.search(r'<script|onload=|href=["\'](?!#)|url\((?!#)|javascript:|NaN|Infinity|undefined',svg,re.I),slug
   sig=hashlib.sha256(svg.encode()).hexdigest()
   if sig in seen:continue
   seen.add(sig)
   dest=data/'media'/(k+'.s%02d'%(len(frames)+1))
   Path(str(dest)+'.webp').write_bytes(img)
   Path(str(dest)+'.svg').write_text(svg)
   d.update(r)
  d['parameters']=[{'label':c['name'],'value':c['label']or str(c['cur'])}for c in settings]
  d['input']=query
  frames.append(d)
 if not 2<=len(frames)<=32:raise ValueError((slug,len(frames)))
 n=len(frames)
 variants={e['label']for d in frames for e in d['parameters']if len({e2['value']for other in frames for e2 in other['parameters']if e2['label']==e['label']})>1}
 for j,v in enumerate(frames):
  v['name']=' · '.join((p['label']+' 'if re.match(r'[+−\d\-.0℃]',p['value']) and len(p['label'])<16 else '')+p['value']for p in v['parameters']if p['label']in variants)
  if not v['name']:v['name']='第 %d 个状态'%(j+1)
  if len(v['name'])>72:v['name']=v['name'][:71]+'…'
 if len({d['name']for d in frames})<n:
  for j,v in enumerate(frames):v['name']=str(j+1)+'　'+v['name']
 dump=json.dumps(frames,ensure_ascii=False,separators=(',',':'))
 if not dry:target.write_text(dump)
 else:(folder/(slug+'.json')).write_text(dump)
if __name__=='__main__':batch(plots)

