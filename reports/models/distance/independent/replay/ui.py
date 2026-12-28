from geometry import *
import base64,io
from PIL import Image
PRE=(P/'observers.js').read_text()
class Device:
 def __init__(s,p,w=1280,h=800,touch=False,engine='chromium'):
  s.b,s.g,s.err=go(p,w,h,touch=touch,pre=PRE,engine=engine);s.touch=touch;s.w=w;s.h=h
  s.g.set_default_timeout(15000)
  s.meta=dict(html=os.path.relpath(HTML,ROOT),digest=DIGEST,platform=platform.platform(),engine=engine,version=s.b.version,size=[w,h],touch=touch)
 def pause(s,t=125):s.g.wait_for_timeout(t)
 def proj(s):return s.g.locator('#scene0').get_attribute('data-projection')
 def act(s,a,pause=100):
  elem=s.g.locator(f'[data-act="{a}"]').first
  if s.touch:elem.tap()
  else:elem.click()
  if pause:s.pause(pause)
 def set(s,k):
  kind,name=k.split('/')
  if s.g.locator(f'[data-act="model:{name}"]').count()==0:s.act('domain:'+kind)
  s.act('model:'+name,150)
 def live(s,a):return s.g.evaluate('a=>audit.hit(audit.by(a))',a)
 def snap(s,full=False):
  return s.g.evaluate('full=>audit.shot(full)',full)
 def screen(s,n):s.g.screenshot(path=RUN/(n+'.png'))
 def tap(s,x,y):
  if s.touch:s.g.touchscreen.tap(float(x),float(y))
  else:s.g.mouse.click(float(x),float(y))
  s.pause(85)
 def points(s,k,idx=0):
  o=s.g.evaluate("i=>audit.read(document.querySelector('#scene'+i+'>canvas:not(.overlay)'))",idx)
  assert o['proj']=='orthographic',o
  return centers(k,o)
 def pick(s,k,ids,idx=0,verbose=False):
  pos=s.points(k,idx);result=[]
  for i in ids:
   x,y=pos[i-1];s.tap(x,y);txt=s.g.evaluate("()=>document.body.innerText.split(/自动旋转|微调/)[0].trim().split('\\n').slice(-5).join(' ')")
   if verbose:print(k,i,round(x),round(y),txt,flush=True)
   result.append(dict(ix=i,xy=[round(x,2),round(y,2)],txt=txt))
  return result
 def close(s):s.b.close()
def centers(k,o):
 m=instance(k);x=m['X'][:,:2]*np.array([1,-1]);r=m['r'][:,None]
 lo=(x-r).min(0);hi=(x+r).max(0);extent=hi-lo
 left,top,right,bottom=o['bounds']
 sx,sy=([right-left,bottom-top]/extent);scale=(sx*extent[0]+sy*extent[1])/sum(extent)
 xx,yy,w,h=o['box']
 return (x*scale+[o['w']/2,o['h']/2])*[w/o['w'],h/o['h']]+[xx,yy]
def pixels(o):
 return np.asarray(Image.open(io.BytesIO(base64.b64decode(o['png'].split(',')[1]))).convert('RGBA'))
def trim(x):
 return json.loads(json.dumps(x,ensure_ascii=False,default=float),object_hook=lambda d:{k:v for k,v in d.items() if k not in ['png','history']})
def show(x):
 print(x['txt'][-145:],[(j,o['proj'],o['hash'],o['bounds']) for j,o in enumerate(x['models'])])
 print([(a,b[0],b[1],b[2],b[4]) for a,b in x['controls'].items() if a.startswith('angle') or a in ('syncPair','mv:measure')])
 print(x['ink'])
def slim(out,v):
 with open(out,'a') as f:f.write(json.dumps(trim(v),ensure_ascii=False,separators=(',',':'))+'\n')
def stable(t,delay=740):
 t.pause(delay)
 t.g.evaluate("""async()=>{
 let old='',same=0
 for(let j=0;j<32;j++){
  await new Promise(r=>requestAnimationFrame(r))
  let h=[...document.querySelectorAll('.viewport>canvas:not(.overlay)')].map(c=>[c.width,c.height,audit.read(c).hash]).join('|')
  if(h===old){if(++same>=2)return}
  else same=0
  old=h
 }
 throw new Error('canvas continued changing')
}""")
def input_sha(suffix='inputs'):
 path=RUN/(suffix+'.sha256')
 import hashlib
 raw=''.join(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+os.path.relpath(p,ROOT)+'\n' for p in [HTML,LIB,*sorted(MEDIA.glob('*.glb'))])
 if path.exists():assert path.read_text()==raw, 'input changed'
 else:path.write_text(raw)
 assert hashlib.sha256(HTML.read_bytes()).hexdigest()==DIGEST
def save_blob(m,tag):
 where=RUN/(tag+'.png');where.write_bytes(base64.b64decode(m['png'].split(',')[1]))
 m['image']=where.name
 m['sha256']=hashlib.sha256(where.read_bytes()).hexdigest()
