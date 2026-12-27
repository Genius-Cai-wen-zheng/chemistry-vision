"""Touch-through of the offline HTML lesson. These are browser tests only."""
import hashlib,json,sys,traceback
from pathlib import Path
from tools.screens import page,launch,sync_playwright
from tools.inlineqa import state
from tools.measurementqa import geometry,target
folder=Path(__file__).resolve().parent
out=folder/'live-check';out.mkdir(exist_ok=True)
f=Path('output/Polarity-Live.html').resolve()
manifest=json.loads((folder/'live-manifest.json').read_text())
url='http://127.0.0.1:35098/local.html'
asserter="""()=>{
 const r=document.getElementById('page')
 const issues=[]
 for(const e of document.querySelectorAll('button,iframe,h1,h3,p,img')){
  if(!e.getClientRects().length||e.matches('dialog *'))continue
  const b=e.getBoundingClientRect()
  const isButton=e.matches('button')
  if((isButton&&(b.width<43.99||b.height<43.99||!e.contains(document.elementFromPoint(b.x+b.width/2,b.y+b.height/2))))||
    b.x<-.5||b.right>innerWidth+.5||b.y<-.5||b.bottom>(e.closest('nav')?innerHeight:r.getBoundingClientRect().bottom)+.5||
    (e.matches('img')&&!e.naturalWidth))issues.push([e.tagName,(e.dataset.action||e.textContent).slice(0,23),[b.x,b.y,b.width,b.height].map(Math.round)])
 }
 return {issues,overflow:[r.scrollWidth-r.clientWidth,r.scrollHeight-r.clientHeight],nav:document.getElementById('nav').scrollWidth-innerWidth}
}"""
# Passive capture in the outer lesson. Log button identities and event order
# without changing focus, cancelling events, retrying taps or raising timeouts.
observe=r"""(()=>{
 if(window.top!==window)return
 const q=s=>document.querySelector(s)
 const id=e=>e?.closest?.('[data-action]')?.dataset.action||e?.id||e?.tagName||''
 window.qaActions=[]
 const note=(event,extra)=>window.qaActions.push({
   event,ms:+performance.now().toFixed(2),page:q('#counter')?.innerText,
   modal:!!q('#dialog[open]'),hasScene:!!q('#dialogBody iframe'),...extra})
 for(const type of ['pointerdown','pointerup','pointercancel','touchstart','touchend','touchcancel','contextmenu','click']){
   addEventListener(type,e=>{
    const point=e.changedTouches?.[0]||e
    const x=point.clientX||0,y=point.clientY||0
    note(type,{target:id(e.target),hit:id(document.elementFromPoint(x,y)),trusted:e.isTrusted,
      detail:e.detail,type:e.pointerType,x,y,age:+(performance.now()-e.timeStamp).toFixed(1)})
    if(type==='click')queueMicrotask(()=>note('after',{target:id(e.target),defaultPrevented:e.defaultPrevented}))
   },{capture:true,passive:true})
 }
 addEventListener('DOMContentLoaded',()=>{
   new MutationObserver(()=>note('modal',{})).observe(q('#dialog'),{attributes:true,attributeFilter:['open']})
 })
})()"""
def check(pc,browser,w,h,deep,shots=True):
 name=f'{browser}-{w}'
 b=pc.firefox.launch() if browser=='firefox' else launch(pc,False)
 t=page(b,w,h);t.set_default_timeout(7500)
 results=dict(manifest=manifest,width=w,height=h,engine=browser,version=b.version,errors=[],visits=[],steps=[],jumps=[],external=[])
 err=results['errors']
 t.on('pageerror',lambda e:err.append(['error',str(e)[:170]]))
 t.add_init_script(observe)
 results['sourceSHA256']=hashlib.sha256(f.read_bytes()).hexdigest()
 t.add_init_script("window.received=[];addEventListener('message',e=>{if(e.data?.type==='chemistry-vision/v1')received.push(e.data)})")
 t.context.set_offline(True)
 if browser=='firefox':t.goto(f.as_uri()+'#p1',timeout=45000)
 else:
  def intercept(r):
   if r.request.url.split('#')[0]==url:return r.fulfill(body=f.read_bytes(),content_type='text/html; charset=utf-8')
   results['external'].append(r.request.url[:160]);r.abort()
  t.route('**/*',intercept)
  t.goto(url+'#p1',timeout=45000)
 def shot(s):
  if shots:t.screenshot(path=out/(name+'-'+str(s)+'.png'),timeout=9000)
 def press(a):t.locator('[data-action="'+a+'"]').last.tap()
 def wait():t.wait_for_timeout(290)
 def iframe(container):
  q=t.locator(container+' iframe')
  q.wait_for(state='visible')
  fr=q.element_handle().content_frame()
  fr.wait_for_selector('main[data-visual]')
  return fr
 def measure(fr):
  fr.locator('[data-act="mv:measure"]').first.tap()
  fr.wait_for_selector('#measured')
  canvas=fr.locator('#scene0 canvas').first.bounding_box()
  pts=geometry('lab/mol/CH4',5)
  m=[]
  for i in [2,1,3]:
   t.touchscreen.tap(*target(canvas,pts,i))
   t.wait_for_timeout(130)
   m.append(fr.locator('#measured').inner_text())
  shot('angle')
  results['taps']=m
  if '109.5°' not in m[-1]:err.append(['angle',m])
  fr.locator('[data-act="mv:reset"]').first.tap()
 try:
  for n in range(1,13):
   t.wait_for_function('n=>document.querySelector("#counter").innerText.startsWith(String(n).padStart(2,"0"))',arg=n)
   wait()
   item={'page':n}
   results['visits'].append(item)
   if t.locator('#page iframe').count():
    fr=iframe('#page')
    fr.wait_for_selector('.inlineTools')
    wait()
    st=state(fr)
    item.update(st)
    if st['issue'] or st['overflow']>1 or any(r['filled']<45 or r['clip']>20 for r in st['views']):err.append([n,'model',st])
    if deep:
     act=lambda key:fr.locator('[data-act="'+key+'"]').first.tap()
     keys=lambda:[r['k']for r in state(fr)['views']]
     act('mini:reset')
     orig=keys();act('mini:left')
     if any(a==b for a,b in zip(keys(),orig)):err.append([n,'rotation'])
     act('mini:reset')
     if orig!=keys():err.append([n,'reset'])
     if n==4:
      act('visualGuide')
      assert fr.locator('#modal').is_visible()
      act('close')
      act('expandModel');t.wait_for_selector('#page iframe.open');fr.wait_for_selector('#scene0')
      wait();shot('expanded');act('collapseModel')
      t.wait_for_selector('#page iframe:not(.open)');fr.wait_for_selector('.inlineTools')
      wait()
     if n==8:
      def drawPose():
       return t.evaluate("""()=>{
        const c=document.querySelector('#ink'),a=c.getContext('2d').getImageData(0,0,c.width,c.height).data;
        let n=0,x=0,y=0;for(let i=0;i<c.width*c.height;i++)if(a[4*i+3]>64){n++;x+=i%c.width;y+=Math.floor(i/c.width)}
        const b=c.getBoundingClientRect();return [b.x+x/n,b.y+y/n,n]
        }""")
      def moleculeCenter():
       area=fr.locator('.viewport').first.bounding_box()
       return area['x']+area['width']/2,area['y']+area['height']/2
      act('mini:left');act('mini:in');wait()
      base=keys()
      cx,cy=moleculeCenter()
      press('pen');t.wait_for_selector('#ink:visible');wait()
      t.mouse.move(cx-50,cy+50);t.mouse.down();t.mouse.move(cx+50,cy-50,steps=10);t.mouse.up()
      press('pen');wait()
      assert t.locator('.inkGate').is_visible()and t.locator('#page iframe').get_attribute('inert')is not None
      a=drawPose()
      assert abs(cx-a[0])<2 and abs(cy-a[1])<2 and a[2]>240,(a,cx,cy)
      shot('anchored')
      press('hideInk');wait()
      assert not t.locator('#ink').is_visible()
      for _ in range(6):act('mini:right')
      changed=keys()
      assert changed!=base and not t.locator('#ink').is_visible()
      shot('turned')
      press('pen');t.wait_for_selector('#ink:visible');wait()
      assert keys()==base and drawPose()==a
      press('pen')
      t.set_viewport_size(dict(width=1024,height=600));wait();wait()
      resized=drawPose();u,v=moleculeCenter()
      assert abs(u-resized[0])<2 and abs(v-resized[1])<2,(u,v,resized)
      t.set_viewport_size(dict(width=w,height=h));wait();wait()
      press('next');wait();press('prev');wait()
      fr=iframe('#page');t.wait_for_selector('#ink:visible');wait()
      shot('restored')
      assert keys()==base,(keys(),base)
      ret=drawPose()
      assert all(abs(ret[i]-a[i])<2 for i in range(2)),(ret,a)
      item['anchors']=dict(initial=base,afterSixRotations=changed,restored=keys(),stroke=a,resized=resized,returned=ret)
      press('pen');t.wait_for_selector('#ink:visible');press('clear');press('pen')
      assert not t.locator('#ink').is_visible()
      act('mini:reset')
     if n==5:
      before=keys()
      press('pairs');wait()
      item['lonePairChange']=before!=keys()
      if not item['lonePairChange']:err.append([n,'pairs'])
   before=t.evaluate(asserter)
   item['layout']=before
   if before['issues']or max(*before['overflow'],before['nav'])>1:err.append([n,before])
   if t.locator('#page [data-action=show]').count():
    press('show')
    assert t.locator('#answer').is_visible()
    after=t.evaluate(asserter)
    item['reveal']=after
    if after['issues']or max(*after['overflow'],after['nav'])>1:err.append([n,'answer',after])
   shot(n)
   if deep:
    press('notes')
    item['notes']=t.locator('#dialogBody').inner_text()
    press('close')
    if n==2:
     press('full');t.wait_for_function('!!document.fullscreenElement')
     wait();press('full');t.wait_for_function('!document.fullscreenElement')
     wait();press('pen')
     t.mouse.move(w*.21,h*.33);t.mouse.down();t.mouse.move(w*.36,h*.51,steps=10);t.mouse.up()
     shot('pen');press('pen')
     assert t.locator('#ink').is_visible()
     press('next');wait()
     assert t.locator('#ink').is_hidden()
     press('prev');wait()
     assert t.locator('#ink').is_visible()
     press('pen');press('undo');press('pen')
     assert t.locator('#ink').is_hidden()
    for el in t.locator('#page [data-action^="step/"],#page [data-action^="lab/"],#page [data-action^="image/"]').all():
     action=el.get_attribute('data-action')
     t.evaluate('received.length=0')
     el.tap()
     if action.startswith('image'):
      assert t.locator('#dialogBody img').is_visible()
     else:
      fr2=iframe('#dialogBody')
      rid=fr2.locator('main').first.get_attribute('data-visual')
      assert rid==manifest['components'][action.split('/')[1]]['id'],(action,rid)
      if action.startswith('step'):
       s=int(action.split('/')[2])
       t.wait_for_function('k=>received.some(e=>e.event==="step"&&e.step===k)',arg=s)
       results['steps'].append([n,rid,s])
      else:
       fr2.wait_for_selector('#scene0')
       wait()
       if n==4:measure(fr2)
     wait()
     shot(action.replace('/','-'))
     press('close');t.wait_for_selector('#dialog:not([open])',state='attached')
     results['jumps'].append(action)
   print(name,n,len(err),flush=True)
   press('next')
  wait();press('index')
  press('goto/11');wait();press('goto/3');wait();press('goto/11');wait()
  assert t.locator('#counter').inner_text().startswith('11')
 except Exception:
  shot('error');err.append(['test',traceback.format_exc()[-1000:]])
 results['actions']=t.evaluate('qaActions')
 if err:print('Last captured actions',str(results['actions'][-5:])[:1150],flush=True)
 (out/(name+'.json')).write_text(json.dumps(results,ensure_ascii=False,indent=2))
 print(name,'external',results['external'],'issues',str(err)[:750],flush=True)
 b.close()
 return len(err)+len(results['external'])
if __name__=='__main__':
 with sync_playwright()as pc:
  tests=[('chromium',1366,768,True),('firefox',1366,768,True),('chromium',1024,600,False),('chromium',1920,1080,False,False),('chromium',3840,2160,False,False)]
  assert not sum(check(pc,*args)for args in tests if len(sys.argv)==1 or args[0]+'-'+str(args[1])in sys.argv)
