"""After a failed reset, try an ordinary teacher's two ways of returning to the original page."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from export import read,save,need,sha,now,digest,decode
import sys
folder=Path(sys.argv[1]);md=read(folder/'export.json');out=folder/'upright';out.mkdir()
r=dict(start=now(),script=sha(Path(__file__)),build=md['stamp'],checks=[],external=[],errors=[])
with sync_playwright() as pw:
 b=pw.firefox.launch(headless=True);r['browser']='Firefox '+b.version
 p=b.new_page(offline=True,has_touch=True,locale='zh-CN',viewport={'width':1366,'height':768});p.set_default_timeout(12000)
 p.on('request',lambda req:r['external'].append(req.url[:90])if req.url.startswith(('http:','https:'))else None)
 p.on('pageerror',lambda err:r['errors'].append(type(err).__name__))
 def tap(act):
  p.locator('[data-act="'+act+'"]:visible').first.tap()
  p.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r(1))))')
 def record(tag):
  q=p.locator('#modal[open] img').first;q.evaluate('i=>i.decode()')
  state=q.evaluate('i=>{let x=i.getBoundingClientRect();return {transform:getComputedStyle(i).transform,w:x.width,h:x.height,x:x.x,y:x.y}}')
  state['sha256']=digest(decode(q.get_attribute('src')))
  state['image']=d['key']+'-'+tag+'.jpg'
  p.screenshot(path=out/state['image'],type='jpeg',quality=66)
  d[tag]=state
 def openpage():
  for a in seq:tap(a)
 for (id,v),k,seq in zip(md['materials'].items(),['B1-P61','B3-P14','B3-P24'],[['visualGuide','source:B1-P61'],['page:2:14'],['page:2:24']]):
  f=folder/'fixtures'/v['file'];need(sha(f)==v['sha256'],'HTML 不同')
  p.goto(f.resolve().as_uri());p.wait_for_selector('main[data-visual]')
  d=dict(asset=id,file=f.name,key=k,open=seq,offline=p.evaluate('!navigator.onLine'))
  openpage()
  record('original')
  for act in ['in','rot','reset']:tap('paperZoom:'+act)
  record('reset')
  for _ in range(3):tap('paperZoom:rot')
  record('cycle')
  tap('paperZoom:rot');tap('close');openpage()
  record('reopen')
  def equal(a,b):return a['sha256']==b['sha256']==md['sources'][k]['sha256'] and all(abs(a[j]-b[j])<0.5 for j in ('x','y','w','h')) and a['transform']==b['transform']
  d['sameAsOriginal']={k:equal(d[k],d['original'])for k in ('reset','cycle','reopen')}
  print(k,d['sameAsOriginal'],flush=True)
  r['checks'].append(d);save(out/'actual.json',r)
 b.close()
r['finish']=now();save(out/'actual.json',r)
need(not r['external'] and not r['errors']and all(c['sameAsOriginal']['cycle']and c['sameAsOriginal']['reopen'] for c in r['checks']),'恢复方式异常')
