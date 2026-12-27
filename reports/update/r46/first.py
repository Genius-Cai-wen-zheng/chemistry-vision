"""Same original failure paths before and after actual MCP export. Capture raw modal and absent image evidence."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from export import IDS,read,sha,save,now,digest,decode,need
import sys
folder=Path(sys.argv[1]);md=read(folder/'export.json')
out=folder/'first';out.mkdir()
r=dict(start=now(),build=md['stamp'],script=sha(Path(__file__)),external=[],errors=[],checks=[])
helpkeys=[('precipHelp','B3-P120'),None,None,('eqNote','B3-P85'),('eInfo','B2-P14')]
with sync_playwright()as pw:
 b=pw.firefox.launch(headless=True);r['browser']='Firefox '+b.version
 p=b.new_page(offline=True,has_touch=True,locale='zh-CN',viewport=dict(width=1366,height=768));p.set_default_timeout(11000)
 p.on('request',lambda req:r['external'].append(req.url[:90])if req.url.startswith(('http:','https:'))else None)
 p.on('pageerror',lambda err:r['errors'].append(type(err).__name__))
 modal=p.locator('#modal[open]')
 def tap(a):
  scope=modal if modal.count() else p
  e=scope.locator('[data-act="'+a+'"]:visible').first;e.tap()
  p.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r(1))))')
 def shot(k):
  path=out/(v['file'][:3]+'-'+k+'.jpg');p.screenshot(path=path,type='jpeg',quality=70);return path.name
 def context():
  return dict(title=p.title(),header=p.locator('#visual-controls').inner_text(),active=p.locator('main').get_attribute('data-visual'),body=p.locator('main').inner_text()[:950])
 for i,(k,v) in enumerate(md['materials'].items()):
  f=folder/'fixtures'/v['file'];need(sha(f)==v['sha256'],'HTML 指纹不符')
  p.goto(f.resolve().as_uri());p.wait_for_selector('main[data-visual]')
  d=dict(id=k,file=f.name,sha256=sha(f),offline=p.evaluate('!navigator.onLine'),initial=context())
  r['checks'].append(d)
  if helpkeys[i]:
   button,key=helpkeys[i];book,paper=key[1:].split('-P');target='page:'+str(int(book)-1)+':'+paper
   d['steps']=[button,target];tap(button);d['text']=modal.inner_text()
   d['buttons']=modal.locator('[data-act]').evaluate_all('els=>els.map(e=>e.dataset.act)');d['beforeShot']=shot('help')
   save(out/'actual.json',r);tap(target);d['caption']=modal.inner_text();d['images']=modal.locator('img').count()
   if d['images']:
    im=modal.locator('img').first;im.evaluate("i=>i.decode()");d['imgSHA']=digest(decode(im.get_attribute('src')))
    d['same']=d['imgSHA']==md['sources'][key]['sha256']
   d['image']=shot('page');tap('close');d['returned']=context();d['key']=key
   print(k,key,d['images'],d.get('same'),d['caption'].splitlines()[0],flush=True)
  else:
   button='cellTab:'+('electrolysis' if i==1 else 'battery')
   d['steps']=[button,'visualGuide'];tap(button);d['current']=context();d['beforeShot']=shot('mode')
   tap('visualGuide');d['caption']=modal.inner_text();d['buttons']=modal.locator('[data-act]').evaluate_all('els=>els.map(e=>e.dataset.act)');d['image']=shot('guide')
   tap('close');tap('initial');d['returned']=context()
   print(k,d['current']['active'],d['current']['title'],d['caption'].splitlines()[1],flush=True)
  save(out/'actual.json',r)
 b.close()
r['finish']=now();save(out/'actual.json',r)
