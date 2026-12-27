"""Play → draw → resume. Run on served UI and actual standalone exports in browsers."""
import json,tempfile,asyncio,hashlib,sys
from pathlib import Path
from tools.screens import launch,sync_playwright,page,url
from tools.session import chem
from tools.personalqa import prepare
out=Path('work/inkqa');out.mkdir(exist_ok=True)
matrix=[
 ('lab/mol/CH4','mv:spin','#scene0 canvas'),
 ('lab/mol/H2O/CO2','mv:spin','#scene1 canvas'),
 ('demos/motion','trajPlay','#trajAt'),
 ('demos/cell','cellPlay','#cellProgress'),
 ('demos/ions','mixPlay','#mixProgress'),
 ('demos/ph','phPlay','#pHAmount'),
 ('demos/balance','eqPlay','#eqProgress'),
 ('explore/x1-dispersion','[data-xplay]','.xb-slider input'),
 ('explore/x3-no2','[data-rx3="play"]','.rx3-player input'),
 ('explore/x4-flow','[data-play="t"]','[data-slider="t"]')]
async def export(path):
 prepare(path)
 async with chem(path)as tool:
  res=await tool('export_materials',title='板书暂停检查',visuals=[c[0]for c in matrix],visualFormats=['html'])
  d=Path(res['folder'])
  return {a['id']:d/a['files']['html']for a in json.loads((d/'materials.json').read_bytes())['materials']}
def test(browser,files=None,gpu=False):
 fromFiles=files is not None
 t=page(browser,1366,768,force_webgl=gpu)
 t.set_default_timeout(26000)
 if fromFiles:t.context.set_offline(True)
 which='firefox'if fromFiles else 'gpu' if gpu else 'cpu'
 errors=[];rows=[]
 t.on('pageerror',lambda e:errors.append(str(e)))
 for i,(id,play,s) in enumerate(matrix):
  target=files[id].as_uri() if fromFiles else url+'#'+id
  t.goto(target)
  t.wait_for_function("v=>document.querySelector('main')?.dataset.visual===v",arg=id)
  t.locator(s).first.wait_for()
  def hit(k):
   selector=k if k[0]=='[' else f'[data-act="{k}"]'
   t.locator(selector).first.tap()
  canvas='canvas'in s
  def value():
   r=t.locator(s).first.evaluate("""c=>{
    if(!(c instanceof HTMLCanvasElement))return c.value
    const b=document.createElement('canvas');b.width=140;b.height=106
    const ctx=b.getContext('2d');ctx.drawImage(c,0,0,b.width,b.height)
    return b.toDataURL()
   }""")
   return hashlib.sha256(r.encode()).hexdigest()[:16] if canvas else r
  def moved():
   t.wait_for_timeout(710 if 'flow'in id else 275)
  def begin():
   hit('ink')
   t.wait_for_function("document.querySelector('#ink.inking canvas')&&document.querySelector('main').inert")
  def end():
   hit('inkTool:end')
   assert not t.locator('#ink canvas').count()
   assert not t.locator('main').first.evaluate('e=>e.inert')
  t.wait_for_timeout(330)
  fixed=value();begin();end();moved()
  assert value()==fixed,(id,'unexpected autoplay',fixed,value())
  # Short timelines may reach their last step before a loaded host can touch ink.
  # Exercise pause/resume away from the endpoint, after checking initial state.
  if id in ('explore/x4-flow','explore/x1-dispersion'):
   t.locator(s).first.evaluate("c=>{c.value=c.min;c.dispatchEvent(new Event('input',{bubbles:true}))}")
  start=value()
  hit(play)
  def advance(prev):
   import time
   until=time.monotonic()+5
   while time.monotonic()<until:
    t.wait_for_timeout(95)
    now=value()
    if now!=prev:return now
   raise AssertionError((id,'did not advance',prev,value()))
  first=advance(start)
  begin()
  t.wait_for_timeout(150)
  pin=value()
  t.mouse.move(192,271);t.mouse.down();t.mouse.move(348,387,steps=8);t.mouse.up()
  moved()
  still=value()
  assert pin==still,(id,'changed while writing',pin,still)
  pixels=t.locator('#ink canvas').evaluate("c=>c.getContext('2d').getImageData(0,0,400,400).data.filter((v,i)=>i%4===3&&v>128).length")
  assert pixels>90,(id,pixels)
  if i in (0,2,9):t.screenshot(path=out/(which+'-'+str(i)+'.png'))
  if id=='explore/x4-flow':assert not t.locator(s).first.evaluate('e=>e.value==e.max'),(id,'already at last step',pin)
  end();after=advance(pin)
  assert after!=pin,(id,'no resume',fixed,first,pin,after)
  rows.append(dict(id=id,initial=fixed,beforePlayback=start,playing=first,frozen=pin,afterInk=still,resumed=after,pixels=pixels))
  print(which,id,fixed,first,pin,still,after,flush=True)
  (out/(which+'.json')).write_text(json.dumps(dict(browser=browser.version,tests=rows,errors=errors),ensure_ascii=False,indent=1))
 assert not errors,errors
 t.close()
if __name__=='__main__':
 with tempfile.TemporaryDirectory(dir=out.resolve())as tmp:
  args=sys.argv[1:] or ['cpu','gpu','firefox']
  files=asyncio.run(export(Path(tmp)))if 'firefox'in args else {}
  with sync_playwright()as pc:
   for variant in args:
    b=pc.firefox.launch() if variant=='firefox'else launch(pc,variant=='gpu')
    test(b,files if variant=='firefox'else None,variant=='gpu')
    b.close()
