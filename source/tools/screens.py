import os,sys
from playwright.sync_api import sync_playwright
from pathlib import Path
from PIL import Image
url=os.getenv('URL','http://127.0.0.1:3547/')
def launch(p,gpu=True):
 return p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox','--enable-unsafe-swiftshader','--disable-dev-shm-usage']+([] if gpu else ['--disable-webgl']))
def page(b,w=1440,h=900,force_webgl=False,dpr=1):
 pg=b.new_page(viewport={'width':w,'height':h},has_touch=True,device_scale_factor=dpr)
 if force_webgl:pg.add_init_script("""try{if(!localStorage.getItem('chem1:renderer3D'))localStorage.setItem('chem1:renderer3D','"gpu"')}catch{}""")
 pg.on('pageerror',lambda e: print('ERROR',e))
 pg.on('console',lambda m: print('console',m.text[:180]) if m.type=='error' else None)
 return pg
def shoot(pg,name,wait=450):
 pg.wait_for_timeout(wait);pg.screenshot(path='work/'+name+'.png',timeout=10000)
 im=Image.open('work/'+name+'.png');im.thumbnail((1050,730));im.save('work/'+name+'-s.png')
if __name__=='__main__':
 with sync_playwright() as p:
  b=launch(p,not os.getenv('CPU'))
  pg=page(b,int(os.getenv('W',1440)),int(os.getenv('H',900)))
  for i,r in enumerate(sys.argv[1:] or ['lab']):
   pg.goto(url+'#'+r)
   shoot(pg,os.getenv('NAME','screen')+str(i))
   print(r,pg.evaluate('[document.title,document.querySelector(".viewport")?.dataset.engine,Array.from(document.querySelectorAll(".scroll")).map(x=>[x.clientHeight,x.scrollHeight])]'))
  b.close()
