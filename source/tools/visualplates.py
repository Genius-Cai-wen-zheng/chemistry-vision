"""Render the reviewed classroom illustrations from the actual interactive views.

Start the built site over 127.0.0.1 before running. Use --all for regeneration.
"""
from tools.screens import *
import json,sys,base64,io,re,xml.etree.ElementTree as ET
from PIL import ImageDraw,ImageStat
data=Path('dist/data');lib=json.loads((data/'library.json').read_text())
out=Path('work/diagrams');out.mkdir(exist_ok=True)
script=Path('tools/illustrate.js').read_text()
def choose(a):
 return a['kind'] not in ('mol','solid','cloud','compare')
def raster(t,a,dest):
 kind=a['kind']
 node='.stageD'
 if kind=='board':
  node='.black'
  t.locator('[data-act="bstep:2"]').click()
  t.add_style_tag(content='.black>div:first-child,.black .boardFoot{display:none}.blackInner{justify-content:safe center}.black{height:auto;min-height:600px}')
  t.evaluate("""()=>{const inner=document.querySelector('.blackInner');if(inner.scrollHeight>inner.clientHeight)document.querySelector('.black').style.height=inner.scrollHeight+90+'px'}""")
 elif kind=='table':
  node='.elboard'
  t.add_style_tag(content='.el.active{outline:none}.elboard{border:none}')
 elif a['id'].startswith('demos/motion'):
  t.locator('[data-act=trajPivot]').click()
  t.add_style_tag(content='.trajSlider{display:none}')
 else:
  t.add_style_tag(content='.orgMain button,.orgTotals button{background:white!important;border:0!important;box-shadow:none!important}.orgMain .ico{display:none}')
 t.wait_for_timeout(230)
 loc=t.locator(node)
 box=loc.evaluate('n=>[n.clientWidth,n.clientHeight,n.scrollWidth,n.scrollHeight]')
 children=loc.evaluate('n=>[...n.querySelectorAll(".scroll")].map(x=>[x.clientWidth,x.clientHeight,x.scrollWidth,x.scrollHeight])')
 for r in [box,*children]:assert r[2]-r[0]<4 and r[3]-r[1]<4,(a['id'],r)
 raw=loc.screenshot(type='png',animations='disabled')
 im=Image.open(io.BytesIO(raw));im.save(dest,quality=96,method=3)
def output(t,a):
 key=a['key'];path=data/'media'/(key+'.webp');ids=a['id'];vector=path.with_suffix('.svg')
 if not path.is_file() or '--all' in sys.argv or ids in sys.argv:
  t.goto(url+'#'+ids)
  t.wait_for_function('(id)=>document.querySelector("main").dataset.visual===id',arg=ids,timeout=5000)
  if a['kind']=='extra' or ids in ('demos/ph','demos/cell','demos/cell/electrolysis','demos/balance','demos/ions'):
   if ids=='demos/ions':t.eval_on_selector('#mixProgress','n=>{n.value=100;n.dispatchEvent(new Event("input"))}')
   if ids=='demos/ph':t.locator('[data-act=phEq]').click()
   r=t.evaluate(script,{'name':a['name'],'id':a['id']})
   svg=r.pop('vector')
   ET.fromstring(svg)
   assert not re.search(r'<script|onload=|href=["\'](?!#)|url\((?!#)|javascript:|NaN|Infinity|undefined',svg,re.I),ids
   vector.write_text(svg)
   path.write_bytes(base64.b64decode(r.pop('img')))
   (out/(key+'.json')).write_text(json.dumps(r,ensure_ascii=False))
  else:raster(t,a,path)
 im=Image.open(path);assert im.width>1320,(ids,im.size)
 im.thumbnail((312,185))
 assert max(ImageStat.Stat(im).stddev)>4,(ids,im.size)
 return im
with sync_playwright() as p:
 b=launch(p);errors=[]
 def new():
  t=b.new_page(viewport={'width':1620,'height':970},device_scale_factor=1.6,has_touch=True)
  t.set_default_timeout(6500);t.on('pageerror',lambda e:errors.append(str(e)))
  t.goto(url+'#prep')
  return t
 t=new()
 for i,a in enumerate(a for a in lib['assets'] if choose(a)):
  if '--only' in sys.argv and a['id'] not in sys.argv:continue
  if i%20==0:print('Graph',i,a['id'],flush=True)
  if i%20==0 or a['kind']!='extra':t.close();t=new()
  try:tile=output(t,a)
  except Exception as e:print('ERROR',i,a['id'],str(e)[:360],flush=True);errors.append([a['id'],str(e)]);continue
  tile.save(out/(a['key']+'.png'))
 b.close()
 (out/'errors.json').write_text(json.dumps(errors,ensure_ascii=False,indent=1))
items=[a for a in lib['assets'] if choose(a)]
for k in range(0,len(items),20):
 sheet=Image.new('RGB',(4*320,5*218),'#e7eef2');g=ImageDraw.Draw(sheet)
 for j,a in enumerate(items[k:k+20]):
  x,y=j%4*320,j//4*218
  f=out/(a['key']+'.png')
  if f.is_file():
   tile=Image.open(f);sheet.paste(tile,(x+4,y+5+(185-tile.height)//2))
  g.text((x+5,y+194),str(k+j)+' '+a['id'],fill='#0d3441')
 sheet.save(out/f'sheet{k//20}.jpg',quality=95)
print('Illustrations',len(items),'errors',len(errors))
assert not errors,errors[:2]
