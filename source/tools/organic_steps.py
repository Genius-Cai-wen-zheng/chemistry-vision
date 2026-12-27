"""Export classroom steps for demos/organic/<n> from the actual UI.

Run from the project root after 'source env.sh'. All products stay under
work/organic-routes, ready to sync into the media directory before indexing.
Each set uses the existing library key, ordinary preview, thumbnail and three
WebP steps. The classroom player uses the real resetState and [0,step] vectors.

python tools/organic_routes.py --check
python tools/organic_steps.py                         # export missing/changed
python tools/organic_steps.py --only 0 5 143 --force  # regenerate a selection
python tools/organic_steps.py --verify                # revalidate saved files
"""
import argparse,hashlib,io,json,subprocess,sys
from pathlib import Path
from PIL import Image, ImageStat
from playwright.sync_api import sync_playwright

D = Path('work/organic-routes')
MEDIA = D/'media'
BUNDLE = D/'organic-render'
CACHE = D/'signatures'
DATA = Path('src/organic-data.json')
STEPS = ('预测产物','比较结构','核对守恒')
W,H = 1620,970
ENTRY = """
import './src/app.css'
import './src/lab.css'
import {demos} from './src/demos'
import {run} from './src/core'
import {resetState} from './src/study'
import {setRendererMode} from './src/render3d'
setRendererMode('gpu')
let clean
document.addEventListener('click',e=>{const b=e.target.closest('[data-act]'); if(b&&!b.disabled)run(b.dataset.act,b)})
window.orgMount=i=>{clean?.(); clean=demos('organic',String(i))}
window.orgSlide=async (step)=>{
 resetState({state:[[0,step]]})
 await document.fonts.ready
 await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))
 const n=document.querySelector('.orgStage'), b=n.getBoundingClientRect()
 const labels=['.orgStage','.orgNotation','.orgSheet','.orgTitle','.orgTerm','.orgTotals','.orgMain','.orgGuess','.orgScope','.molPart']
 for(const el of n.parentElement.querySelectorAll(labels.join(','))){
  if(el.scrollWidth-el.clientWidth>3||el.scrollHeight-el.clientHeight>3)throw Error('Overflow '+el.className)
 }
 if(step!=n.dataset.step||!n.querySelector('.orgScope').textContent.includes('微观示意'))throw Error('State mismatch')
 for(const v of n.querySelectorAll('.viewport')){
  if(!v.querySelector('canvas')?.width||v.clientHeight<100)throw Error('Molecule not mounted')
 }
 return {x:b.x,y:b.y,width:b.width,height:b.height}
}
"""
STYLE = """
.orgMain button,.orgTotals button{background:transparent!important;border-color:transparent!important;box-shadow:none!important}
.orgMain .ico{display:none}
.orgMain button,.orgTotals button,.orgMain .orgCaption{font-weight:650}
*,*::before,*::after{animation:none!important;transition:none!important}
"""
def hash_bytes(b):
 return hashlib.sha256(b).hexdigest()

def metadata(row):
 name,raw,typ,cond,point,ref,d=row
 output=[]
 for i,label in enumerate(STEPS):
  stats=[]
  if i==2:
   stats=[[el,f'{n} = {n}'] for el,n in d['rows']]
  elif i==1:
   stats=[['反应类型',typ],['反应条件',cond]]
  else:
   stats=[['反应物','、'.join(z['name'] for z in d['species'][:d['cut']])],['反应条件',cond]]
  output.append({
   'name':label,'caption':[d['prompt'],point,d['equation']][i],
   'explanation':([cond+'。',d['limit'],point+' '+d['limit']][i])+' '+d['scope'],
   'parameters':[{'label':'观察步骤','value':label}],
   'input':[[0,i]],'stats':stats
  })
 return output

def key(i):
 return hash_bytes(f'demos/organic/{i}'.encode())[:18]

def names(i):
 k=key(i)
 return [MEDIA/f'{k}.{ext}' for ext in ('webp','thumb.webp','steps.json','s01.webp','s02.webp','s03.webp')]

def size_check(img,thumb=False):
 assert img.format=='WEBP' and (img.width>1320 if not thumb else 220<img.width<=548),img.size
 img.thumbnail((310,165)); assert max(ImageStat.Stat(img).stddev)>4

def verify(i,row):
 default,thumb,meta,*steps=names(i)
 assert default.read_bytes()==steps[2].read_bytes()
 assert json.loads(meta.read_text())==metadata(row)
 assert len({hash_bytes(x.read_bytes())for x in steps})==3,i
 for p in steps+[thumb]:
  with Image.open(p)as im:size_check(im,p==thumb)

def compile_ui():
 subprocess.run(['node_modules/.bin/esbuild','--bundle','--minify','--platform=browser','--outfile='+str(BUNDLE)+'.js'],input=ENTRY.encode(),check=True)
 return hash_bytes(Path(__file__).read_bytes()+BUNDLE.with_suffix('.js').read_bytes()+BUNDLE.with_suffix('.css').read_bytes())

def page(browser,errors):
 p=browser.new_page(viewport={'width':W,'height':H},has_touch=True,device_scale_factor=1.6)
 p.set_default_timeout(25000)
 p.on('pageerror',lambda e:errors.append(str(e)))
 p.set_content('<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"></head><body><header></header><main class="demos" id="app"></main><dialog id="modal"></dialog><div id="notify"></div></body></html>')
 p.add_style_tag(path=BUNDLE.with_suffix('.css'))
 p.add_style_tag(content=STYLE)
 p.add_script_tag(path=BUNDLE.with_suffix('.js'))
 return p

def capture(i,row,p,signature):
 default,thumb,meta,*steps=names(i)
 p.evaluate('window.orgMount',i)
 assert p.locator('main').get_attribute('data-visual')=='demos/organic/'+str(i)
 for j,dest in enumerate(steps):
  box=p.evaluate('window.orgSlide',j)
  image=p.screenshot(type='png',clip=box,scale='device')
  with Image.open(io.BytesIO(image)) as im:
   im.save(dest,format='WEBP',quality=96,method=3,exact=True)
   if j==2:
    default.write_bytes(dest.read_bytes())
    im.thumbnail((548,288),Image.Resampling.LANCZOS)
    im.save(thumb,quality=89,method=4,exact=True)
 meta.write_text(json.dumps(metadata(row),ensure_ascii=False,separators=(',',':')))
 verify(i,row)
 (CACHE/key(i)).write_text(signature)

def main():
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument('--force',action='store_true')
 parser.add_argument('--only',nargs='+',type=int)
 parser.add_argument('--gpu',action='store_true',help='Use the WebGL renderer instead of the built-in Canvas renderer')
 parser.add_argument('--verify',action='store_true')
 args=parser.parse_args()
 rows=json.loads(DATA.read_text())
 selected=args.only if args.only else list(range(len(rows)))
 if args.verify:
  for i in selected:verify(i,rows[i])
  print('Verified',len(selected),'sets with',3*len(selected),'distinct step pictures')
  return
 for path in (D,MEDIA,CACHE):path.mkdir(exist_ok=True,parents=True)
 sig=compile_ui()+('/gl' if args.gpu else '/canvas')
 todo=[]
 for i in selected:
  cache=CACHE/key(i)
  if not args.force and cache.is_file() and cache.read_text()==sig and all(p.is_file()for p in names(i)):
   verify(i,rows[i]);continue
  todo.append(i)
 print('Rendering',len(todo),'organic demonstrations',flush=True)
 if not todo:return
 with sync_playwright() as pw:
  options=['--no-sandbox','--disable-dev-shm-usage','--enable-unsafe-swiftshader']+([] if args.gpu else ['--disable-webgl'])
  b=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=options)
  errors=[];p=None
  for serial,i in enumerate(todo):
   if serial%30==0:
    if p:p.close()
    p=page(b,errors)
   if serial%5==0:print(f'{serial}/{len(todo)}',i,rows[i][0],flush=True)
   try:capture(i,rows[i],p,sig)
   except Exception:
    print(f'Failed on route {i}',file=sys.stderr);raise
   if errors:raise RuntimeError(errors[0])
  b.close()
 print('Verified',len(selected),'sets with',3*len(selected),'distinct step pictures',flush=True)

if __name__=='__main__':main()
