"""Collect distinct animation frames, keyed on canvas pixels. Frame rates are not benchmarked."""
from ui import *
from retake import save
CAPTURE="""()=>{
 let active=true,last='',frames=[]
 function record(ts){
  if(!active)return
  let c=document.querySelector('#scene0>canvas:not(.overlay)'),o=document.querySelector('#scene0>canvas.overlay')
  if(c&&o){
   let x=bulk.extract(c,true),k=[x.w,x.h,x.hash].join(':')
   if(k!==last&&x.num){
    last=k;delete x.raw
    frames.push({...x,ts,ow:o.width,oh:o.height,ink:audit.inks.get(o)||[]})
   }
  }
  requestAnimationFrame(record)
 }
 requestAnimationFrame(record);window.traceEnd=()=>{active=false;return frames}
}"""
def capture(t,k,ids):
 t.set(k)
 if t.proj()!='orthographic':t.act('mv:projection')
 if 'chosen' not in t.g.locator('[data-act="mv:measure"]').first.get_attribute('class'):t.act('mv:measure')
 stable(t,180);picks=t.pick(k,ids,verbose=True);stable(t,150)
 states=[]
 for d in ['front','side','back']:
  t.g.evaluate(CAPTURE);t.pause(65)
  t.act('angleLook:'+d,0);stable(t,850)
  frames=t.g.evaluate('()=>traceEnd()')
  print(k,d,len(frames),[(v['w'],v['h']) for v in (frames[0],frames[-1])])
  states.append(dict(d=d,frames=frames,text=t.g.evaluate('()=>bulk.text()')))
 return dict(key=k,ids=ids,picks=picks,states=states)
def run(t):
 t.g.evaluate((P/'bulk.js').read_text())
 all=[]
 for k,ids in [('mol/halogenS',[1,4,2]),('mol/halogenR',[1,4,2]),('mol/lacticS',[1,4,6])]:
  all.append(capture(t,k,ids))
  save(all,RUN/'motion.jsonl.gz',dict(t.meta,err=t.err))
if __name__=='__main__':
 input_sha()
 with sync_playwright() as p:
  t=Device(p,1080,670,touch=True)
  try:run(t)
  finally:t.close()
