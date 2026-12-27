"""Independent touch navigation at #p6 and neighboring teaching controls in the original offline sample."""
from pathlib import Path
from playwright.sync_api import sync_playwright,TimeoutError
from export import sha,read,save,need,now
from mesh_gui import local_text
import sys
OBSERVE="""(()=>{
 let seen=[];window.__readDeckObservations=()=>seen.slice()
 for(let k of ['pointerdown','pointerup','pointercancel','touchstart','touchend','touchcancel','click','focusin','close','cancel','load']){
  addEventListener(k,e=>{
   let t=e.target,b=t?.closest?.('[data-action]'),f=e.changedTouches?.[0]||e;
   if(k==='load'&&t?.tagName!=='IFRAME')return;
   seen.push({kind:k,ms:performance.now(),trusted:e.isTrusted,tag:t?.tagName,id:t?.id||'',action:b?.dataset.action||'',x:f.clientX,y:f.clientY,dialog:!!document.querySelector('#dialog[open]'),frames:document.querySelectorAll('#dialogBody iframe').length})
  },{capture:true,passive:true})
 }
})()"""
def target(el):
 return el.evaluate("""e=>{let b=e.closest('[data-action]')||e,r=b.getBoundingClientRect(),t=document.elementFromPoint(r.x+r.width/2,r.y+r.height/2);
 return {ms:performance.now(),text:b.innerText,act:b.dataset.action||b.id,box:[r.x,r.y,r.width,r.height],center:t?.closest('[data-action]')?.dataset.action||t?.id,hit:t===b||b.contains(t),shown:document.visibilityState,open:document.querySelector('#dialog').open}}""")
def check(root,f,order):
 name='live-'+order;out=root/name;out.mkdir();log=out/'actual.json'
 q=dict(start=now(),script=sha(Path(__file__)),file='课件/互动课件.html',sha256=sha(f),errors=[],external=[],checks=[],viewport=[1366,768])
 need(q['sha256']=='324a85b77cd9de96c8cedd3e8ad43f7f944c5a6e9b25ee249423950d02035204','样课版本不同')
 with sync_playwright()as pw:
  b=pw.firefox.launch(headless=True);q['browser']='Firefox '+b.version
  for i,n in enumerate(order):
   name=str(i+1)+'-page'+n;ctx=b.new_context(offline=True,has_touch=True,locale='zh-CN',viewport=dict(width=1366,height=768))
   p=ctx.new_page();p.set_default_timeout(18000);p.add_init_script(OBSERVE)
   p.on('request',lambda req:q['external'].append(req.url[:90])if req.url.startswith(('http:','https:'))else None)
   p.on('pageerror',lambda e:q['errors'].append(local_text(e)))
   r=dict(id=name,paper=int(n),path='#p'+n,events=[],targets=[],passed=False)
   q['checks'].append(r)
   def capture(s):
    pic=name+'-'+s+'.jpg';p.screenshot(path=out/pic,type='jpeg',quality=69);return pic
   def events():return p.evaluate('()=>window.__readDeckObservations()')
   def tap(x):
    el=p.locator(x).first;el.wait_for(state='visible')
    r['targets'].append(target(el));el.tap()
   def view(host):
    frame=p.locator(host+' iframe').first;frame.wait_for(state='visible',timeout=7500)
    obj=frame.element_handle().content_frame();obj.wait_for_selector('main[data-visual]',timeout=26000)
    obj.wait_for_function('()=>document.querySelector(".viewport")?.dataset.pipeline',timeout=26000)
    return dict(id=obj.locator('main').get_attribute('data-visual'),views=obj.locator('.viewport').evaluate_all('xs=>xs.map(x=>x.dataset.pipeline)'))
   try:
    p.goto(f.resolve().as_uri()+'#p'+n,wait_until='load',timeout=55000)
    r['offline']=p.evaluate('!navigator.onLine')
    p.wait_for_function('n=>location.hash==="#p"+n && !document.querySelector("#page").classList.contains("pageTurn")',arg=n)
    r['startModel']=view('#page')
    tap('#page [data-action="show"]');p.locator('#answer').wait_for(state='visible');r['answer']=p.locator('#answer').inner_text()
    tap('nav [data-action="notes"]');p.locator('#dialog').wait_for(state='visible');r['notes']=p.locator('#dialogBody').inner_text()
    tap('#done');p.locator('#dialog').wait_for(state='hidden')
    if n=='5':
     tap('#page [data-action="pairs"]');r['after']=p.locator('#page [data-action="pairs"]').inner_text()
     tap('#page [data-action="pairs"]');r['back']=p.locator('#page [data-action="pairs"]').inner_text()
     r['passed']='隐藏孤电子对'in r['after']and '显示孤电子对'in r['back'] and '三角锥形'in r['answer']
    else:
     key='lab/4'if n=='6'else'lab/2'
     tap('#page [data-action="'+key+'"]')
     r['expanded']=view('#dialogBody')
     r['openImage']=capture('open')
     tap('#done');p.locator('#dialog').wait_for(state='hidden');r['returned']=p.evaluate('location.hash')
     r['passed']=r['returned']=='#p'+n and r['expanded']['id']==r['startModel']['id'] and (('104.5°'in r['answer'] and '107.3°'in r['answer'] and '106.7°'in r['notes'])if n=='6'else '109.5°'in r['answer'])
    r['resultImage']=capture('after')
   except Exception as e:
    r['exception']=local_text(e);r['failedImage']=capture('failed')
    r['state']=p.evaluate("()=>({dialog:document.querySelector('#dialog')?.open,frames:document.querySelectorAll('#dialogBody iframe').length,hash:location.hash})")
   r['events']=events();ev=r['events']
   for t in r['targets']:
    t['events']=[x['kind']for x in ev if x['trusted'] and x['ms']>=t['ms'] and (x['action']==t['act'] or x['id']==t['act'])]
   print(name,r['passed'],[(t['act'],t['hit'],t['events'].count('click'))for t in r['targets']],r.get('exception','')[:65],flush=True)
   ctx.close();save(log,q)
  b.close()
 q['finish']=now();save(log,q)
if __name__=='__main__':check(Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3])
