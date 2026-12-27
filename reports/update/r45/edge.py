"""Collect evidence from modal explanation and cross-topic navigation, outside sidebars."""
from pathlib import Path
import sys
from playwright.sync_api import sync_playwright
from export import read,save,sha,digest,need,now,decode
folder=Path(sys.argv[1]);md=read(folder/'export.json')
out=folder/'edge';out.mkdir()
r=dict(start=now(),script=sha(Path(__file__)),build=md['stamp'],external=[],errors=[],checks=[])
with sync_playwright() as pw:
 b=pw.firefox.launch(headless=True);r['browser']='Firefox '+b.version
 p=b.new_page(offline=True,has_touch=True,locale='zh-CN',viewport={'width':1366,'height':768});p.set_default_timeout(9000)
 p.on('request',lambda req:r['external'].append(req.url[:90])if req.url.startswith(('http:','https:'))else None)
 p.on('pageerror',lambda err:r['errors'].append(type(err).__name__))
 def tap(a):p.locator('[data-act="'+a+'"]:visible').first.tap()
 def note(kind,seq):
  for act in seq:tap(act)
  q=p.locator('#modal[open]');text=q.inner_text()
  d=dict(id=kind,file=v['file'],sha256=v['sha256'],opened=k,live=p.locator('main').get_attribute('data-visual'),title=p.title(),steps=seq,offline=p.evaluate('!navigator.onLine'),body=p.locator('main').inner_text().replace('\n',' ')[:850],caption=text,images=q.locator('img').count(),actions=q.locator('[data-act]').evaluate_all('(a)=>a.map(e=>e.dataset.act)'))
  if d['images']:
   img=q.locator('img').first;img.evaluate("i=>i.decode()");d['imgSHA']=digest(decode(img.get_attribute('src')))
  d['image']=kind+'.jpg';p.screenshot(path=out/d['image'],type='jpeg',quality=72)
  r['checks'].append(d);save(out/'actual.json',r)
  print(kind,d['images'],text[:92].replace('\n',' '),flush=True)
  tap('close');tap('initial')
 for k,v in md['materials'].items():
  f=folder/'fixtures'/v['file'];need(sha(f)==v['sha256'],'HTML 指纹不符')
  p.goto(f.resolve().as_uri());p.wait_for_selector('main[data-visual]')
  if k=='demos/ions':
   note('ions-help',['precipHelp'])
   note('ions-help-P120',['precipHelp','page:2:120'])
   note('other-topic-B3P14',['demoNav:cell','page:2:14'])
   note('other-topic-B3P25',['demoNav:cell','cellTab:electrolysis','page:2:25'])
  else:
   alt='electrolysis'if k=='demos/cell'else'battery'
   note(alt+'-from-other-mode',['cellTab:'+alt,'visualGuide'])
   if alt=='electrolysis':note('other-topic-B1P58',['demoNav:ions','page:0:58'])
 b.close()
r['finish']=now();save(out/'actual.json',r)
