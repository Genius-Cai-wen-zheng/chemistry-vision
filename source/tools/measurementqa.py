"""Project *exported* GLB centres and tap the real viewports. No app hooks.
Measurements are taken from the toolbar. Read actual 2D text bounds, including
padding, to check the optional canvas callouts without estimating 3D angles."""
from tools.screens import *
import json,math,itertools
directory=Path('work/measurements');directory.mkdir(exist_ok=True)
lib=json.load(open('dist/data/library.json'))
def geometry(id,n):
 a=next(a for a in lib['assets'] if a['id']==id)
 data=Path('dist/data/media',a['key']+'.glb').read_bytes()
 nodes=json.loads(data[20:20+int.from_bytes(data[12:16],'little')])['nodes']
 x,y,z,w=nodes[0]['rotation']
 def point(row):
  u,v,t=row['translation']
  return [(1-2*(y*y+z*z))*u+2*(x*y-z*w)*v+2*(x*z+y*w)*t,2*(x*y+z*w)*u+(1-2*(x*x+z*z))*v+2*(y*z-x*w)*t,2*(x*z-y*w)*u+2*(y*z+x*w)*v+(1-2*(x*x+y*y))*t,row['scale'][0]]
 return list(map(point,nodes[1:n+1]))
def target(box,points,i,ortho=False):
 r=max(math.hypot(x,y,z)+rad for x,y,z,rad in points)
 eye=math.inf if ortho else 3.65*r
 x,y,z,_=points[i-1]
 scale=.447*min(round(box['width']),round(box['height']))*math.sqrt(1-(r/eye)**2)/r/(1-z/eye)
 return box['x']+box['width']/2+x*scale,box['y']+box['height']/2-y*scale
readout="""()=>{
 const proto=CanvasRenderingContext2D.prototype, fill=proto.fillText,clear=proto.clearRect
 proto.clearRect=function(...a){this.canvas.textBoxes=[];return clear.apply(this,a)}
 proto.fillText=function(text,x,y,...rest){
  if(this.canvas.classList.contains('overlay')&&String(text).includes('·#')){
   const wid=this.measureText(text).width+14,ht=1.4*parseFloat(this.font.match(/([0-9.]+)px/)[1])+4
   ;(this.canvas.textBoxes??=[]).push({text,x,y,w:wid,h:ht})
  }
  return fill.call(this,text,x,y,...rest)
 }
}"""
def test(t,engine,w,h):
 t.set_default_timeout(40000);t.add_init_script('('+readout+')()')
 act=lambda name:t.locator('[data-act="'+name+'"]').first.tap()
 box=lambda name:t.locator(name).first.bounding_box()
 out=[]
 def layout(name):
  surface=box('.screenArea');bar=box('#measured');tools=box('.tools')
  assert bar and surface['y']+surface['height']<=bar['y']+.1,(name,surface,bar)
  assert bar['y']+bar['height']<=tools['y']+.1,(name,bar,tools)
  assert tools['y']+tools['height']<h and tools['x']>=0,(name,tools)
  return surface
 def run(id,n,seq,expected,name,stage=None):
  t.goto(url+'#'+id)
  t.wait_for_function("(id)=>document.querySelector('main').dataset.visual===id&&document.querySelector('#scene0[data-engine]')",arg=id)
  assert t.locator('#scene0').get_attribute('data-engine')==engine
  if stage: act('repeat:'+str(stage))
  act('mv:measure')
  t.wait_for_timeout(120)
  current=layout(id);canvas=box('#scene0 canvas');values=[]
  pts=geometry('/'.join(id.split('/')[:3]),n)
  for i,result in zip(seq,expected):
   t.touchscreen.tap(*target(canvas,pts,i))
   t.wait_for_timeout(110)
   line=t.locator('#measured').inner_text()
   assert layout(name)==current and box('#scene0 canvas')==canvas,(name,current,layout(name))
   assert result in line and '#'+str(i) in line,(name,i,result,line,w,h)
   values.append(line)
  t.wait_for_function("()=>document.querySelector('#scene0 canvas.overlay').textBoxes?.length>=3",timeout=3500)
  labels=t.locator('#scene0 canvas.overlay').evaluate('e=>e.textBoxes')
  for a,b in itertools.combinations(labels,2):
   assert abs(a['x']-b['x'])>=(a['w']+b['w'])/2 or abs(a['y']-b['y'])>=(a['h']+b['h'])/2,(name,labels)
  for a in labels:assert a['w']/2<=a['x']<=canvas['width']-a['w']/2 and a['h']/2<=a['y']<=canvas['height']-a['h']/2
  fn=f'{engine}-{w}-{name}.png'
  t.screenshot(path=str(directory/fn))
  out.append(dict(id=id,file=fn,selected=seq,values=values,boxes=labels))
  act('clearPick');assert layout(id)==current
  act('mv:reset');assert not t.locator('#measured').is_visible()
 run('lab/solid/quartz',9,[1,5,9],['Si','pm','144.2°'],'bridge',3)
 run('lab/solid/quartz',21,[1,4,8],['Si','161.3 pm','144.2°'],'network',1)
 run('lab/mol/H2O/NH3',3,[2,1,3],['H·','95.8 pm','104.5°'],'shared')
 if w==1440:
  id='lab/mol/C60';t.goto(url+'#'+id)
  t.wait_for_function("(id)=>document.querySelector('main').dataset.visual===id",arg=id)
  act('mv:measure');t.wait_for_timeout(120)
  before=t.locator('#measured').inner_text();pts=geometry(id,60)
  canvas=box('#scene0 canvas')
  blocked=target(canvas,pts,58)
  t.touchscreen.tap(*blocked)
  assert before==t.locator('#measured').inner_text(),'Picked atom through the #22–#33 bond'
  front=max(range(1,61),key=lambda i:pts[i-1][2])
  t.touchscreen.tap(*target(canvas,pts,front))
  assert 'C·#'+str(front) in t.locator('#measured').inner_text()
  out.append(dict(id=id,blocked=blocked,visible=front))
 print(engine,w,len(out),flush=True)
 return dict(engine=engine,size=[w,h],checks=out)
if __name__=='__main__':
 results=[];errors=[]
 with sync_playwright()as pc:
  for gpu in ([False]if '--quick'in sys.argv else [False,True]):
   b=launch(pc,gpu)
   for w,h in [(1024,600),(1366,768),(1440,930),(1920,1080),(3840,2160)]:
    t=page(b,w,h,force_webgl=gpu)
    t.on('pageerror',lambda e:errors.append(str(e)))
    results.append(test(t,'WebGL' if gpu else 'Canvas',w,h))
    (directory/'qa.json').write_text(json.dumps(dict(cases=results,errors=errors,browser=b.version),ensure_ascii=False,indent=2))
    t.close()
   b.close()
 assert not errors,errors
