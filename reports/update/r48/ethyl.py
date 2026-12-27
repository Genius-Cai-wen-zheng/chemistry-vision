"""Focused touch navigation from the offline classroom landing page to step 2 of organic/56."""
from playwright.sync_api import sync_playwright,TimeoutError
from export import now,read,sha,digest,decode,save,need
from pathlib import Path
import sys,re
def check(root,kit,spacing,trial):
 out=root/'ethyl'/trial;out.mkdir(parents=True)
 id='demos/organic/56'
 m=read(root/'classroom/materials/export.json')
 info=next(x for x in read(kit/'课堂索引.json')['entries']if x['id']==id)
 path=kit/info['href'];v=m['materials'][id];need(sha(path)==v['sha256'],'HTML 不符')
 r=dict(start=now(),script=sha(Path(__file__)),build=read(kit/'课堂索引.json')['version'],matchedMCP=m['stamp'],waitBetweenActionsMs=spacing,resource=id,file=info['href'],sha256=sha(path),homeSHA256=sha(kit/'00-打开化学视界.html'),steps=[],checks=[],errors=[],external=[])
 with sync_playwright() as pw:
  b=pw.firefox.launch(headless=True);r['browser']='Firefox '+b.version
  ctx=b.new_context(offline=True,has_touch=True,locale='zh-CN',viewport={'width':1366,'height':768})
  ctx.on('request',lambda req:r['external'].append(req.url[:90])if req.url.startswith(('http:','https:'))else None)
  home=ctx.new_page();home.goto((kit/'00-打开化学视界.html').resolve().as_uri())
  with ctx.expect_page()as fresh:home.locator('#activities a').filter(has_text='溴乙烷').first.tap()
  p=fresh.value;p.set_default_timeout(15000)
  p.on('pageerror',lambda e:r['errors'].append(type(e).__name__))
  p.wait_for_function('()=>document.querySelector("main")?.dataset.visual==="demos/organic/56"')
  p.evaluate("""()=>{window.__oracle=[];for(let k of ['pointerdown','pointerup','pointercancel','click','close','load','error'])addEventListener(k,e=>{
    let t=e.target,a=t.closest?.('[data-act]')?.dataset.act;
    if(['load','error'].includes(k)&&t.tagName!=='IMG')return;
    window.__oracle.push({t:Math.round(performance.now()),event:k,button:a||'',tag:t.tagName,pointer:e.pointerType||'',x:e.clientX,y:e.clientY,modal:!!document.querySelector('#modal[open]'),trusted:e.isTrusted})
   },{capture:true,passive:true})}""")
  r['offline']=p.evaluate('!navigator.onLine')
  def take():return p.evaluate('()=>window.__oracle.splice(0)')
  def shot(k):
   f=k+'.jpg';p.screenshot(path=out/f,type='jpeg',quality=65);return f
  def locator(a):return p.locator('[data-act="'+a+'"]:visible').first
  def tap(a):
   if spacing:p.wait_for_timeout(spacing)
   locator(a).tap()
  for n in [0,1,2]:
   a='orgStep:'+str(n);tap(a)
   r['steps'].append(dict(act=a,pressed=locator(a).get_attribute('aria-pressed'),events=take()))
  p.wait_for_timeout(180);r['image']=shot('step2');q=p.locator('#modal[open]')
  def attempt(a,k,place):
   before=locator(a).evaluate("""e=>{let r=e.getBoundingClientRect(),v=document.elementFromPoint(r.x+r.width/2,r.y+r.height/2);return {text:e.innerText,box:[r.x,r.y,r.width,r.height],centerTarget:v?.closest('[data-act]')?.dataset.act||v?.tagName,connected:e.isConnected}}""")
   prior=take();tap(a)
   x=dict(action=a,source=k,route=place,before=before,priorEvents=prior)
   try:
    p.wait_for_function('()=>document.querySelector("#modal[open] .standImg img")?.naturalWidth>0',timeout=7500)
    img=q.locator('.standImg img');img.evaluate('i=>i.decode()')
    x['imageSHA']=digest(decode(img.get_attribute('src')));x['caption']=q.inner_text()
    x['pass']=x['imageSHA']==v['images'][k] and f"PDF第{m['sources'][k]['pdf']}页" in re.sub(r'\s+','',x['caption'])
   except TimeoutError:
    x.update({'pass':False,'timeout':True,'dialog':q.count(),'visible':q.inner_text()[:200]if q.count()else None,'screenshot':shot('timeout-'+place+'-'+k)})
   x['events']=take()
   if place.startswith('side')and x['pass']:x['image']=shot('open-'+place+'-'+k)
   if q.count():q.locator('[data-act="close"]').first.tap();q.wait_for(state='hidden')
   x['closeEvents']=take();x['stepStill2']=locator('orgStep:2').get_attribute('aria-pressed')
   r['checks'].append(x);save(out/'actual.json',r)
   print(trial,place,k,x['pass'],[e['button'] for e in x['events']if e['event']=='click'],flush=True)
   return x['pass']
  for k in [info['source']]+info['pages']:
   tap('visualGuide');attempt('source:'+k,k,'guide')
  acts=p.locator('[data-act^="page:"]:visible').evaluate_all('xs=>xs.map(e=>e.dataset.act)')
  r['direct']=sorted(set(acts))
  for a in r['direct']:
   _,book,page=a.split(':');k='B'+str(int(book)+1)+'-P'+page
   if not attempt(a,k,'side'):
    p.wait_for_timeout(480);attempt(a,k,'side-again')
  r['finish']=now();save(out/'actual.json',r)
  b.close()
if __name__=='__main__':check(Path(sys.argv[1]),Path(sys.argv[2]),int(sys.argv[3]),sys.argv[4])
