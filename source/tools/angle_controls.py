"""Check actual touch rotation buttons, zoom and return to the source pose.
Use the QA browser only. These measurements are not hardware acceptance.
"""
import io,json
from PIL import Image,ImageChops,ImageStat
from tools.screens import *
out=Path('work/pose-control');out.mkdir(exist_ok=True)
def scan(t):
 t.wait_for_timeout(180)
 box=t.locator('.screenArea')
 return Image.open(io.BytesIO(box.screenshot())).convert('RGB')
def change(a,b):
 return round(sum(ImageStat.Stat(ImageChops.difference(a,b)).mean)/3,3)
def checks(b,w,h,gpu):
 t=page(b,w,h,force_webgl=gpu);errors=[]
 t.set_default_timeout(20000)
 t.on('pageerror',lambda err: errors.append(str(err)))
 hit=lambda a:t.locator('[data-act="'+a+'"]').first.tap()
 def go(path):
  t.goto(url+'#'+path)
  t.wait_for_function('id=>document.querySelector("main").dataset.visual===id',arg=path)
  t.wait_for_timeout(200)
 results=[]
 for path in ['lab/mol/H2O','lab/mol/C6H6','lab/mol/H2O/NH3']:
  key=path.replace('/','-')+'-'+str(w)+'-'+str(int(gpu))
  go(path)
  before=scan(t)
  hit('mv:fine')
  shoot(t,'pose-control/'+key)
  boxes=t.evaluate("""()=>Array.from(document.querySelectorAll('.screenArea .scene'),s=>{
    const view=s.querySelector('.viewport').getBoundingClientRect(),pad=s.querySelector('.anglePad').getBoundingClientRect()
    const touch=Array.from(s.querySelectorAll('.anglePad button'),b=>[b.offsetWidth,b.offsetHeight])
    return {gap:pad.top-view.bottom,touch,h:view.height,bottom:pad.bottom,tools:document.querySelector('#tools').getBoundingClientRect().top}
   })""")
  assert all(b['gap']>=-.25 and b['h']>30 and b['bottom']<=b['tools']+.25 and len(b['touch'])==4 and all(min(x)>=44 for x in b['touch'])for b in boxes),(key,boxes)
  for arrow in ['left','up','right']:
   hit('rotateStep:0:'+arrow)
  hit('mv:fine')
  turned=scan(t)
  hit('mv:plus')
  zoomed=scan(t)
  hit('mv:minus')
  hit('mv:reset')
  reset=scan(t)
  vals=[change(before,turned),change(turned,zoomed),change(before,reset)]
  sizes=t.evaluate("""()=>Array.from(document.querySelectorAll('.lab .stage button,.lab .thumbRow>.icononly')).map(x=>[x.dataset.act,x.offsetWidth,x.offsetHeight]).filter(([k,w,h])=>w&&h&&(w<44||h<44))""")
  results.append((path,vals,sizes,boxes))
  assert vals[0]>.12 and vals[1]>.3 and vals[2]<.2 and not sizes,(key,vals,sizes)
  assert not errors,errors
 print('PASS',w,h,'WebGL' if gpu else 'software',results,flush=True)
 t.close()
 return results
if __name__=='__main__':
 data=[]
 with sync_playwright() as p:
  for gpu in [False,True]:
   b=launch(p,gpu)
   for w,h in ((1024,600),(1024,768),(1366,768),(1920,1080)):
    data.append(dict(size=[w,h],gpu=gpu,data=checks(b,w,h,gpu)))
    (out/'results.json').write_text(json.dumps(data,indent=1))
   b.close()
