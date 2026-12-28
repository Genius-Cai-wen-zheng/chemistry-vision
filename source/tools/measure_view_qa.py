"""Test measurable projections of emitted 3-D geometry in real touch browsers.

Expected angles and tap positions come from the actual GLB. The overlay trace
passively observes dashed paths, including during transitions. It cannot drive
or change the scene. Screen angles only have to match space angles head on.
"""
import argparse,hashlib,json,math
from pathlib import Path
from tools.measurementqa import geometry,target
from tools.screens import launch,page,sync_playwright

OBSERVE="""(()=>{
 const log=new WeakMap(),proto=CanvasRenderingContext2D.prototype
 let frame=0,last=0
 const ticks=(t)=>{frame++;last=t;requestAnimationFrame(ticks)}
 requestAnimationFrame(ticks)
 window.activations=[]
 window.addEventListener('click',e=>{
   const act=e.target.closest('button')?.dataset.act
   if(!act?.startsWith('angleLook:'))return
   const entry={act,at:performance.now(),frame,observed:[]}
   window.activations.push(entry)
   const b=e.target.closest('button')
   const status=new MutationObserver(()=>{
    const busy=b.getAttribute('aria-busy'),r=b.getBoundingClientRect()
    entry.observed.push({busy,text:b.textContent,frame,time:performance.now(),w:r.width,h:r.height,
     overflow:b.scrollWidth-b.clientWidth})
    if(!busy)status.disconnect()
   })
   status.observe(b,{attributes:true,attributeFilter:['aria-busy']})
 },{capture:true,passive:true})
 for(const name of ['beginPath','moveTo','lineTo','stroke','clearRect']){
  const old=proto[name]
  proto[name]=function(...args){
   const result=old.apply(this,args),c=this.canvas
   if(!c.classList.contains('overlay'))return result
   let d=log.get(c)
   if(!d){d={path:[],history:[]};log.set(c,d)}
   if(name==='beginPath')d.path=[]
   if(name==='lineTo'||name==='moveTo')d.path.push(args.slice(0,2))
   if(name==='stroke'&&this.getLineDash().length&&d.path.length===3){
    d.history.push({points:d.path,time:performance.now(),frame,last,v:document.querySelector('#measured').innerText})
   }
   return result
  }
 }
 window.readSegments=(id)=>{const c=document.querySelector(id+' canvas.overlay');return c?(log.get(c)?.history||[]):[]}
})()"""
LAYOUT="""()=>{
 const rect=e=>{const {x,y,width,height,bottom,right}=e.getBoundingClientRect();return {x,y,width,height,bottom,right}}
 const area=rect(document.querySelector('.screenArea')),line=rect(document.querySelector('.readoutLine'))
 const tools=rect(document.querySelector('#tools'))
 const visible=s=>Array.from(document.querySelectorAll(s)).filter(e=>e.getClientRects().length)
 const buttons=visible('.readoutLine button').map(e=>{
  const r=rect(e),p=document.elementFromPoint(r.x+r.width*.5,r.y+r.height*.5)
  return {...r,act:e.dataset.act,text:e.innerText||e.title,hit:e.contains(p)}
 })
 return {area,line,tools,buttons,number:rect(document.querySelector('#measured')),
 overflow:Math.max(...visible('.readoutLine,.readoutLine button,#measured,#measured b').map(el=>el.scrollWidth-el.clientWidth)),
 horizontal:document.documentElement.scrollWidth-innerWidth}
}"""
SIZES=[[1366,768],[1920,1080],[3840,2160],[1024,768],[1280,720],[800,600],[768,1024],[568,320],[667,375],[844,390],[390,844],[320,640]]
ITEMS=[
 ('lab/mol/H2O',0,3,[2,1,3]),('lab/mol/CH4',0,5,[2,1,3]),
 ('lab/mol/NH3',0,4,[2,1,3]),('lab/mol/CO2',0,3,[1,2,3]),
 ('lab/mol/C6H6',0,12,[2,1,6]),('lab/mol/H2O/NH3',0,3,[2,1,3]),
 ('lab/mol/H2O/NH3',1,4,[2,1,3])]
def sha(b):return hashlib.sha256(b).hexdigest()
def minus(x,y):return [a-b for a,b in zip(x,y)]
def dot(x,y):return sum(u*v for u,v in zip(x,y))
def degrees(trio):
 a,b,c=trio;u=minus(a,b);v=minus(c,b)
 return math.degrees(math.acos(min(1,max(-1,dot(u,v)/(math.hypot(*u)*math.hypot(*v))))))
def exercise(b,kind,opt):
 source=opt.page.resolve()
 out=opt.out/kind;out.mkdir(exist_ok=True,parents=True)
 host='https://measure.invalid/'
 origin=source.as_uri() if kind=='firefox' else host
 current=page(b,1366,768,force_webgl=kind=='webgl')
 ctx=current.context
 ctx.set_offline(True)
 ctx.add_init_script(OBSERVE)
 current.set_default_timeout(30000)
 result=dict(engine=kind,version=b.version,delivery='local file'if kind=='firefox'else 'intercept',inputs={source.name:sha(source.read_bytes()),'script':sha(Path(__file__).read_bytes())},cases=[],errors=[],requests=[],complete=False)
 def intercept(r):
  if r.request.url==host and kind!='firefox':
   result['requests'].append(host);return r.fulfill(path=source,content_type='text/html; charset=utf-8')
  result['errors'].append(r.request.url[:120]);r.abort()
 ctx.route('http**://**/*',intercept)
 current.on('pageerror',lambda e:result['errors'].append(str(e)[:300]))
 def save():
  (out/'observations.json').write_text(json.dumps(result,ensure_ascii=False,indent=1)+'\n')
 def nav(candidate):
  dest=origin+'#'+candidate
  if current.url==dest:current.reload(wait_until='domcontentloaded')
  else:current.goto(dest,wait_until='domcontentloaded')
  current.wait_for_function("v=>document.querySelector('main')?.dataset.visual===v&&document.querySelector('#scene0[data-pipeline] canvas')",arg=candidate)
  current.wait_for_timeout(280)
  pc=current.locator('#scene0').get_attribute('data-pipeline')
  assert pc==('webgl-mesh'if kind=='webgl' else'raycast-zbuffer'),pc
 def act(cmd):
  current.locator('[data-act="'+cmd+'"]:visible').first.tap()
 def snap(label):
  f=out/(label+'.png');current.screenshot(path=f)
  d.setdefault('snapshots',{})[f.name]=sha(f.read_bytes())
 def history(id):return current.evaluate('id=>window.readSegments(id)',id)
 def pixels(id):
  data=current.locator(id+' canvas').first.evaluate('e=>e.toDataURL().split(",")[1]')
  assert len(data)>2300
  return sha(data.encode())
 def check_layout():
  v=current.evaluate(LAYOUT);d['layout']=v
  assert v['area']['bottom']<=v['line']['y']+.5 and v['line']['bottom']<=v['tools']['y']+.5,v
  assert v['horizontal']<=1 and v['overflow']<=1,v
  assert len(v['buttons'])==4 and all(min(b['width'],b['height'])>=43.99 and b['hit'] for b in v['buttons']),v
  return v
 def sample(route,idx,n,ids,w,h,check=True,reduced=False):
  nonlocal d
  d=dict(route=route,index=idx,taps=ids,size=[w,h],reduced=reduced,states=[])
  result['cases'].append(d)
  current.emulate_media(reduced_motion='reduce' if reduced else 'no-preference')
  current.set_viewport_size(dict(width=w,height=h))
  nav(route)
  act('mv:measure');current.wait_for_timeout(240)
  id='#scene'+str(idx)
  key='/'.join(route.split('/')[:2]+[route.split('/')[2+idx]])
  pts=geometry(key,n);d['glbCentres']=pts
  d['expectedAngle']=theta=degrees([pts[i-1][:3]for i in ids])
  box=current.locator(id+' canvas').first.bounding_box()
  for i in ids:
   current.touchscreen.tap(*target(box,pts,i))
   current.wait_for_timeout(170)
   line=current.locator('#measured').inner_text()
   d.setdefault('afterTap',[]).append(line)
   assert '#'+str(i) in line,line
  assert '空间角' in line and ('%.1f°'%theta) in line,(line,theta)
  current.wait_for_timeout(180)
  v=check_layout()
  assert len(history(id)),id
  title=str(w)+'-'+key.split('/')[-1]+'-'+('pair'+str(idx)if len(route.split('/'))==4 else'single')
  if w in (1366,3840,390,320,568,667,844) and (n<=5):snap(title+'-picked')
  if not check:return
  def inspect(tag,after):
   hist=history(id)[after:]
   assert hist and all(s['v']==line for s in hist),(line,hist[-2:])
   points=hist[-1]['points'];distance=math.dist(points[0],points[-1])
   r=dict(tag=tag,hash=pixels(id),projected=points,separation=distance,projection=current.locator(id).get_attribute('data-projection'),frames=hist)
   d['states'].append(r)
   if tag=='front':
    observed=degrees(points);r['screenAngle']=observed
    assert abs(observed-theta)<.005,(observed,theta)
   if tag=='side':
    assert distance<.03,distance
    if theta>=179.99999:assert math.dist(points[0],points[1])<.03
   return r
  base=inspect('picked',0)
  for action in ('front','side','back'):
   at=len(history(id));act('angleLook:'+action)
   current.wait_for_timeout(300 if reduced else 990)
   # Preserve the original fixed-delay observation and then sample again
   # after callbacks. Never use agreement with an expected angle as the
   # condition for finishing or deciding if a transition has stopped.
   witness=current.evaluate("""id=>({at:performance.now(),frames:readSegments(id).length,
      last:readSegments(id).at(-1),click:activations.at(-1)})""",id)
   d.setdefault('sampleAtDelay',[]).append(witness)
   current.wait_for_function("()=>!document.querySelector('#angleTools [aria-busy=true]')",timeout=12000)
   witness['cycle']=current.evaluate("()=>activations.at(-1).observed")
   assert [s['busy']for s in witness['cycle']]==['true',None],witness
   if not reduced:assert witness['cycle'][0]['text']=='转动中'
   assert all(e['overflow']<=1 for e in witness['cycle'])
   current.evaluate("""()=>new Promise(resolve=>{
    const step=i=>requestAnimationFrame(t=>i<4?step(i+1):resolve(t))
    step(0)
   })""")
   r=inspect(action,at)
   witness['changedLater']=max(math.dist(a,b) for a,b in zip(witness['last']['points'],r['projected']))>.03
   witness['lastOffsetMs']=r['frames'][-1]['time']-witness['click']['at']
   assert r['projection']==('perspective' if action=='back'else'orthographic'),r
   if reduced:assert len(r['frames'])<=3
   if action=='back':
    assert r['hash']==base['hash'] and max(math.dist(a,b)for a,b in zip(r['projected'],base['projected']))<.01
   if w==1366 and idx==0 and action!='back' and n<=5:snap(title+'-'+action)
  assert len({r['hash']for r in d['states']})>=2
  assert current.locator('#measured').inner_text()==line
  act('clearPick')
  assert current.locator('#angleTools').is_hidden()and'两点测距'in current.locator('#measured').inner_text()
  act('mv:reset');assert not current.locator('.readoutLine').is_visible()
  print(kind,title,'angle',round(theta,3),'ok',flush=True)
 d={}
 try:
  for item in (ITEMS[:2]if opt.quick else ITEMS):
   sample(*item,1366,768)
   save()
  for w,h in (SIZES[-2:] if opt.quick else SIZES[1:]):
   sample(*ITEMS[0],w,h,reduced=True)
   save()
  assert not result['errors'],result['errors']
  result['complete']=True
 except Exception as e:
  d['error']=str(e)[:950]
  snap('failure');raise
 finally:
  save()
  ctx.close()
if __name__=='__main__':
 p=argparse.ArgumentParser()
 p.add_argument('--engine',choices=['software','webgl','firefox','all'],default='all')
 p.add_argument('--out',type=Path,default=Path('work/measure-views/browser'))
 p.add_argument('--page',type=Path,default=Path('output/ChemistryVision-3D.html'))
 p.add_argument('--quick',action='store_true')
 opt=p.parse_args()
 with sync_playwright()as pc:
  for mode in (['software','webgl','firefox']if opt.engine=='all'else[opt.engine]):
   web=pc.firefox.launch() if mode=='firefox'else launch(pc,mode=='webgl')
   try:exercise(web,mode,opt)
   finally:web.close()
