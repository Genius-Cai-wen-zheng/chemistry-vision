"""Initial direct click evidence. Not a performance test."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from export import sha,now,need,save,read,digest,decode
import sys
folder=Path(sys.argv[1]);md=read(folder/'export.json')
out=folder/'first';out.mkdir()
r=dict(start=now(),build=md['stamp'],external=[],errors=[],checks=[])
with sync_playwright()as pw:
 b=pw.firefox.launch(headless=True);r['browser']='Firefox '+b.version
 p=b.new_page(offline=True,has_touch=True,locale='zh-CN',viewport=dict(width=1366,height=768))
 p.on('request',lambda req:r['external'].append(req.url[:90])if req.url.startswith(('http:','https:'))else None)
 p.on('pageerror',lambda err:r['errors'].append(type(err).__name__))
 def tap(a):p.locator('[data-act="'+a+'"]').first.tap()
 for k,v in md['materials'].items():
  f=folder/'fixtures'/v['file'];need(sha(f)==v['sha256'],'HTML 指纹不符')
  p.goto(f.resolve().as_uri());p.wait_for_selector('main[data-visual]')
  if k=='demos/cell':tap('cellTab:electrolysis')
  live=p.locator('main').get_attribute('data-visual')
  n=58 if k=='demos/ions'else 25;button='page:'+('0'if n==58 else'2')+':'+str(n)
  d=dict(id=k,file=v['file'],sha256=sha(f),source=live,button=button,offline=p.evaluate('!navigator.onLine'),body=p.locator('main').inner_text().replace('\n',' ')[:850])
  tap(button);q=p.locator('#modal[open]');d['caption']=q.inner_text()[:290];d['images']=q.locator('img').count()
  if d['images']:
   img=q.locator('img').first;img.evaluate("i=>i.decode()");d['imgSHA']=digest(decode(img.get_attribute('src')))
  d['image']=v['file']+'.jpg';p.screenshot(path=out/d['image'],type='jpeg',quality=79)
  r['checks'].append(d);save(out/'actual.json',r)
  print(k,live,n,d['images'],d['caption'].replace('\n',' ')[:100],flush=True)
 b.close()
r['finish']=now();save(out/'actual.json',r)
