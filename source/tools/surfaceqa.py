"""Simulate WebGL context loss on live scenes. This is not a physical GPU fault test."""
import io,json
from tools.screens import *
from PIL import ImageChops,ImageStat
out=Path('work/recovery');out.mkdir(parents=True,exist_ok=True)
def image(el):
 return Image.open(io.BytesIO(el.screenshot(timeout=20000))).convert('RGB')
def change(a,b):
 return sum(ImageStat.Stat(ImageChops.difference(a,b)).mean)/3
def run(b):
 t=page(b,1366,768,force_webgl=True);errors=[]
 t.on('pageerror',lambda e:errors.append(str(e)))
 t.set_default_timeout(16000)
 tests=[]
 for key in ['mol/HCl','mol/C6H6','mol/CH3CH2OH','mol/H2O/NH3','solid/NaCl','cloud/2p_z']:
  t.goto(url+'#lab/'+key)
  t.wait_for_function("key=>document.querySelector('main').dataset.visual==='lab/'+key&&document.querySelector('#scene0[data-engine=WebGL]')",arg=key)
  v=t.locator('#scene0')
  def tap(act):
   t.locator('[data-act="'+act+'"]').first.tap()
   t.wait_for_timeout(120)
  if key=='mol/HCl':tap('style:space')
  if key=='mol/CH3CH2OH':tap('mv:projection')
  if key.startswith('mol'):tap('mv:labels')
  tap('mv:fine');tap('rotateStep:0:left');tap('mv:fine')
  tap('mv:plus')
  projection=v.get_attribute('data-projection')
  a=image(v)
  assert v.evaluate("""el=>{
   const gl=el.querySelector('canvas').getContext('webgl2'),ext=gl.getExtension('WEBGL_lose_context')
   if(!ext)return false
   ext.loseContext();return true
  }"""),'Driver simulation unavailable'
  t.wait_for_function("document.querySelector('#scene0').dataset.pipeline==='raycast-zbuffer'")
  b2=image(v)
  assert v.get_attribute('data-projection')==projection
  assert v.locator('canvas').count()==2
  assert v.locator('canvas').first.evaluate("c=>getComputedStyle(c).touchAction==='none'")
  if key.count('/')==2:assert t.locator('#scene1').get_attribute('data-engine')=='WebGL'
  for im,n in [(a,'mesh'),(b2,'ray')]:im.save(out/(key.replace('/','-')+'-'+n+'.png'))
  tap('mv:reset')
  c=image(v)
  box=v.bounding_box()
  x=box['x']+box['width']/2;y=box['y']+box['height']/2
  t.mouse.move(x,y);t.mouse.down();t.mouse.move(x+80,y+41,steps=5);t.mouse.up()
  t.wait_for_timeout(120)
  d=image(v)
  tap('mv:reset')
  e=image(v)
  diff=[round(change(a,b2),3),round(change(b2,c),3),round(change(c,d),3),round(change(c,e),3)]
  assert diff[0]<11 and diff[1]>.18 and diff[2]>.1 and diff[3]<.1 and not errors,(key,diff,errors)
  print(key,diff,flush=True)
  tests.append(dict(route='lab/'+key,projection=projection,mesh_to_ray=diff[0],reset=diff[1],drag=diff[2],second_reset_error=diff[3]))
  (out/'simulation.json').write_text(json.dumps(dict(browser=b.version,platform='Linux',viewport=[1366,768],tests=tests),indent=1))
 t.close()
def switch(b,gpu=True):
 t=page(b,1366,768);errors=[]
 t.on('pageerror',lambda e:errors.append(str(e)))
 t.set_default_timeout(25000)
 t.goto(url+'#lab/mol/CO2')
 t.wait_for_selector('#scene0[data-engine]')
 def tap(action):
  t.locator('[data-act="'+action+'"]').first.tap()
  t.wait_for_timeout(120)
 def assert_engine(engine):
  t.wait_for_function("x=>[...document.querySelectorAll('.viewport')].every(e=>e.dataset.engine===x&&e.querySelectorAll('canvas').length===2)&&document.querySelector('.viewport')!==null",arg=engine)
 def choose(mode):
  tap('sources');tap('choose3d:'+mode)
  assert_engine('WebGL' if mode=='gpu' and gpu else 'Canvas')
 tap('mv:measure')
 box=t.locator('#scene0').bounding_box()
 for r in [0,.32]:
  t.touchscreen.tap(box['x']+box['width']/2+min(box['width'],box['height'])*r,box['y']+box['height']/2)
 value=t.locator('#measured').text_content()
 assert '116.2 pm'in value,value
 tap('mv:projection');tap('mv:plus')
 v=t.locator('#scene0')
 a=image(v)
 for mode in ['software','gpu']:
  choose(mode)
  assert v.get_attribute('data-projection')=='orthographic'
  assert t.locator('#measured').text_content()==value
  diff=change(a,image(v))
  assert diff<8,(mode,diff)
  print('switch',gpu,mode,round(diff,3),value,flush=True)
 choose('software')
 t.goto(url+'#lab/mol/H2O/NH3')
 t.wait_for_selector('#scene1[data-engine]')
 assert_engine('Canvas')
 t.reload();t.wait_for_selector('#scene1[data-engine]');assert_engine('Canvas')
 choose('gpu')
 choose('auto')
 assert_engine('Canvas')
 assert not errors,errors
 t.close()
if __name__=='__main__':
 with sync_playwright()as p:
  for gpu in (True,False):
   browser=launch(p,gpu)
   if gpu and '--switch' not in sys.argv:run(browser)
   switch(browser,gpu);browser.close()
