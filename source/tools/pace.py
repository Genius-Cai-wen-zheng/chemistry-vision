"""Browser wall timings, for trend comparison only. Not a hardware measurement.
Use python tools/pace.py [--baseline] [--both] [--cpu] [--gpu]"""
from tools.screens import *
import json,hashlib,statistics,math,time
path=Path("work/pace");path.mkdir(exist_ok=True)
baseline='--baseline' in sys.argv
label=os.getenv('OUT','old' if baseline else 'candidate')
source=Path(path/'old.js'if baseline else 'dist/app.js')
def p95(lst):
 return round(sorted(lst)[math.ceil(.95*len(lst))-1],1)
def run(p,gpu,size,out):
 b=launch(p,gpu);t=page(b,*size,force_webgl=gpu and '--auto' not in sys.argv);t.set_default_timeout(60000)
 if baseline:t.route('**/app.js',lambda route:route.fulfill(path=str(source.resolve()),content_type='text/javascript'))
 for i,id in enumerate(os.getenv('SCENES','lab/mol/H2O lab/mol/C6H6 demos/motion lab/mol/CH4/NH3 lab/solid/ice-Ih lab/mol/C60').split()):
  start=time.monotonic()
  t.goto(url+'#'+id)
  selector='trajPlay' if id.startswith('demos')else'mv:spin'
  target=t.locator('[data-act="'+selector+'"]').first
  target.wait_for()
  t.wait_for_function('''()=>!!document.querySelector(".viewport canvas")''')
  t.evaluate("()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r(1))))")
  ms=round((time.monotonic()-start)*1000)
  t.wait_for_timeout(125)
  q=t.evaluate("""async ([selector,seconds])=>{
  let dom=document.querySelector('.viewport'),c=dom.querySelector('canvas')
  let frames=[],sizes=[],count=0
  let prev=performance.now()
  const toggle=()=>document.querySelector('[data-act="'+selector+'"]').click()
  toggle()
  const start=performance.now()
  while(prev-start<seconds*1000||frames.length<14){
   await new Promise(r=>requestAnimationFrame(r))
   let now=performance.now()
   frames.push(now-prev);prev=now
   sizes.push([c.width,c.height])
  }
  toggle()
  await new Promise(r=>setTimeout(r,360))
  return {engine:dom.dataset.engine,frames,sizes,final:[c.width,c.height],play:selector==='trajPlay'?document.querySelector('#trajAt').value:null}
 }""",[selector,float(os.getenv('SECONDS_PER','2.2'))])
  frames=q.pop('frames');sizes=q.pop('sizes')
  s=dict(id=id,hw='Linux headless Chromium; software execution',browser=b.version,
   engine=q['engine'],size=size,sha256=hashlib.sha256(source.read_bytes()).hexdigest()[:12],
   startup_ms=ms,p95_ms=p95(frames),median_ms=round(statistics.median(frames),1),fps=round(len(frames)*1000/sum(frames),1),n=len(frames),last=sizes[-1],still=q['final'])
  print(id,q['engine'],size,ms,s['p95_ms'],s['median_ms'],s['fps'],s['last'],s['still'],flush=True)
  out.append(s|dict(frame_ms=[round(x,1)for x in frames],sizes=sizes))
  (path/(label+'.json')).write_text(json.dumps(out,indent=1))
  assert q['engine']==('WebGL' if gpu and '--auto'not in sys.argv else 'Canvas')
  if q['play']!=None:assert int(q['play'])>0
 b.close()
if __name__=='__main__':
 out=[]
 with sync_playwright()as p:
  for size in ([(1366,768),(1920,1080)] if '--both'in sys.argv else [(int(os.getenv('W',1366)),int(os.getenv('H',768)))]):
   for gpu in ([True]if '--gpu'in sys.argv else [False]if '--cpu'in sys.argv else [False,True]):
    run(p,gpu,size,out)
