from pathlib import Path
import os,sys,hashlib,json,re,struct,platform,math,collections,time
from playwright.sync_api import sync_playwright
P=Path(__file__).resolve().parent
ROOT=Path(os.environ['CHEMISTRY_ROOT']).resolve()
HTML=Path(os.environ['AUDIT_PATH']).resolve()
H=HTML.read_bytes()
DIGEST=hashlib.sha256(H).hexdigest()
RUN=Path(os.environ['ANGLE_OUTPUT']).resolve(); RUN.mkdir(parents=True,exist_ok=True)
LIB=ROOT/'dist/data/library.json'
MEDIA=ROOT/'dist/data/media'
A={v['id'][4:]:v for v in json.loads(LIB.read_text())['assets'] if v['kind'] in ['mol','solid','compare']}
def glb(k):
 b=(MEDIA/(A[k]['key']+'.glb')).read_bytes()
 n=struct.unpack_from('<I',b,12)[0]
 return json.loads(b[20:20+n])
def go(p, w=1366,h=768, engine='chromium', touch=False,pre=None,doc='top'):
 if engine=='chromium':b=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--enable-unsafe-swiftshader','--no-sandbox','--disable-dev-shm-usage'])
 else:b=p.firefox.launch(headless=True)
 ctx=b.new_context(viewport={"width":w,"height":h},has_touch=touch,**({'is_mobile':True} if touch and engine=='chromium' else {}),service_workers='block')
 url='https://chemistry.invalid/offline.html' if engine=='chromium' else HTML.as_uri()
 bad=[]
 def route(r):
  if r.request.url==url: r.fulfill(path=str(HTML),content_type='text/html; charset=utf-8')
  elif r.request.url.startswith('data:'):r.continue_()
  else:bad.append(r.request.url[:120]);r.abort()
 ctx.route('**/*', route)
 if pre:ctx.add_init_script(script=pre)
 g=ctx.new_page()
 g.on('pageerror',lambda err: (print("PAGE ERROR",str(err)[:200]),bad.append(str(err)[:200])))
 g.on("console",lambda msg:print(msg.type,msg.text[:200]) if msg.type=='error' else None)
 g.set_default_timeout(120000)
 g.goto(url,wait_until='domcontentloaded')
 g.wait_for_timeout(200)
 return b,g,bad
