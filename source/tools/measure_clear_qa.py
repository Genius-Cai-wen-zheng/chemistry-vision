"""Investigate a delayed clear or reset after returning a paired projection.

Run on an unmodified offline shelf with a real Playwright tap. Capture evidence
both immediately and after a fixed observation window. Do not reissue a tap
or wait for the desired text to appear.
"""
import argparse,hashlib,json,math
from pathlib import Path
from tools.screens import launch,page,sync_playwright
from tools.measure_view_qa import OBSERVE,LAYOUT,geometry,target

TRACK="""(()=>{
 window.pressLog=[]
 window.stateNow=()=>{
   const strip=document.querySelector('#measured')
   return {t:performance.now(),reading:strip?.textContent,visible:!!strip?.getClientRects().length,
      angles:!!document.querySelector('#angleTools')?.getClientRects().length}
 }
 const push=(kind,o={})=>pressLog.push({kind,...stateNow(),...o})
 for(const type of ['pointerdown','pointerup','pointercancel','click','touchstart','touchend','touchcancel','contextmenu']){
   window.addEventListener(type,e=>{
    const p=e.changedTouches?.[0]||e,x=p.clientX,y=p.clientY
    const id=b=>b?.closest?.('button')?.dataset.act
    push(type,{target:id(e.target),hit:id(document.elementFromPoint(x,y)),trusted:e.isTrusted,timeStamp:e.timeStamp,
         pointer:e.pointerId,origin:e.pointerType,xy:[x,y],detail:e.detail,source:e.target.nodeName})
   },{passive:true,capture:true})
 }
 window.trackStrip=()=>{
  if(window.stripObserver)stripObserver.disconnect()
  window.stripObserver=new MutationObserver(items=>push('mutation',{items:items.map(a=>[a.target.id,a.type,a.attributeName])}))
  for(const key of ['measured','angleTools'])stripObserver.observe(document.getElementById(key),{childList:true,attributes:true})
 }
})()"""
def sha(b):return hashlib.sha256(b).hexdigest()
def run(browser,opt,kind):
    root=opt.out/kind;root.mkdir(exist_ok=True,parents=True)
    t=page(browser,1366,768)
    t.context.set_offline(True)
    t.add_init_script(OBSERVE)
    t.add_init_script(TRACK)
    t.set_default_timeout(25000)
    data=dict(library=sha(opt.page.read_bytes()),engine=kind,version=browser.version,
      tests=sha(Path(__file__).read_bytes()),samples=[],errors=[],complete=False)
    def save():(root/'events.json').write_text(json.dumps(data,indent=1,ensure_ascii=False)+'\n')
    def shot(name):
        path=root/(name+'.png')
        t.screenshot(path=path,timeout=30000)
        return dict(path=path.name,sha=sha(path.read_bytes()))
    outside='https://touch-check.invalid/'
    def receiver(r):
        if kind=='chromium' and r.request.url==outside:return r.fulfill(path=opt.page.resolve(),content_type='text/html; charset=utf-8')
        data['errors'].append(r.request.url[:100])
        r.abort()
    t.context.route('http**://**/*',receiver)
    t.on('pageerror',lambda err:data['errors'].append(str(err)[:200]))
    origin=opt.page.resolve().as_uri() if kind=='firefox' else outside
    def tap(action):t.locator('[data-act="'+action+'"]:visible').first.tap()
    def ticks(n=3):t.evaluate("n=>new Promise(r=>{const step=()=>--n>0?requestAnimationFrame(step):r(1);requestAnimationFrame(step)})",n)
    def press(key,cycle):
        pre=t.evaluate("()=>({i:pressLog.length,...stateNow()})")
        tap(key)
        # Same immediate check as the original failing call.
        if key=='clearPick':immediate=t.locator('#angleTools').is_hidden() and '两点测距' in t.locator('#measured').inner_text()
        else:immediate=not t.locator('.readoutLine').is_visible()
        snapshot=t.evaluate("stateNow()")
        t.wait_for_timeout(525)
        ticks()
        result=t.evaluate("i=>({after:stateNow(),events:pressLog.slice(i)})",pre['i'])
        observe=result['after']
        evidence=dict(key=key,before=pre,immediate=immediate,snapshot=snapshot,**result)
        cycle.setdefault('presses',[]).append(evidence)
        for item in ('pointerdown','pointerup','click'):
            events=[e for e in result['events'] if e['kind']==item]
            if len(events)!=1 or events[0].get('target')!=key or not events[0]['trusted']:
                evidence['anomaly']='event '+item
                return False
        down,up,click=[next(e for e in result['events']if e['kind']==target) for target in ('pointerdown','pointerup','click')]
        assert down['pointer']==up['pointer']
        ev=[e for e in result['events'] if e['kind']=='mutation']
        evidence['elapsedToClickMs']=click['t']-up['t']
        evidence['elapsedToPaintRequestMs']=ev[0]['t']-up['t'] if ev else None
        ok=not observe['angles'] and not any(e['kind'] in ('contextmenu','pointercancel')for e in result['events'])
        ok=ok and ((observe['visible'] and '两点测距' in observe['reading']) if key=='clearPick' else (not observe['visible'] and not observe['reading']))
        evidence['passed']=bool(ev and ok)
        return evidence['passed']
    try:
        t.goto(origin+'#lab/mol/H2O/NH3',wait_until='domcontentloaded',timeout=60000)
        t.wait_for_selector('#scene1 canvas')
        t.evaluate('trackStrip()')
        count=0
        for i in range(opt.rounds):
            index=(i//2)%2
            key=['lab/mol/H2O','lab/mol/NH3'][index]
            pts=geometry(key,3+index)
            turn='reduce' if i%2 else 'no-preference'
            cohort=dict(number=i+1,id=key,pane=index,motion=turn)
            data['samples'].append(cohort)
            t.emulate_media(reduced_motion=turn)
            tap('mv:measure')
            ticks(4)
            bounds=t.locator(f'#scene{index} canvas').first.bounding_box()
            cohort['taps']=[]
            for j in (2,1,3):
                pos=target(bounds,pts,j)
                t.touchscreen.tap(*pos);ticks(4)
                text=t.locator('#measured').inner_text()
                cohort['taps'].append(dict(target=list(pos),reading=text))
                assert '#'+str(j)in text
            assert ('104.5°','106.7°')[index] in text
            cohort['buttons']=t.evaluate(LAYOUT)['buttons']
            for act in ('front','side','back'):
                n=t.evaluate('activations.length')
                tap('angleLook:'+act)
                t.wait_for_function("n=>activations[n]?.observed.length>=2",arg=n)
                ticks(2 if i%3 else 6)
            assert t.locator('#measured').inner_text()==text
            cohort['lastAction']=t.evaluate('activations.at(-1)')
            if i in (0,2):cohort['previous']=shot('before-'+str(i))
            if press('clearPick',cohort):
                if i in (0,2):cohort['cleared']=shot('after-'+str(i))
                if press('mv:reset',cohort):count+=1
            if count<i+1:
                t.wait_for_timeout(1500)
                cohort['late']=t.evaluate("()=>({after:stateNow(),events:pressLog.slice(-15)})")
                cohort['failure']=shot('failure-'+str(i))
                break
            print(kind,i+1,'immediate',','.join(str(v['immediate'])for v in cohort['presses']),flush=True)
            save()
        data['rounds']=count
        data['delayed']=sum(not p['immediate']for q in data['samples']for p in q.get('presses',[]))
        data['complete']=count==opt.rounds and not data['errors']
    except Exception as exc:
        data['abort']=str(exc)[:420]
        data['failure']=shot('abort')
        raise
    finally:
        save()
        t.close()
    assert data['complete']
    print(kind,'rounds',count,'delayed observations',data['delayed'])
if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--page',type=Path,default=Path('output/ChemistryVision-3D.html'))
    cli.add_argument('--out',type=Path,default=Path('work/measure-clear'))
    cli.add_argument('--rounds',type=int,default=12)
    cli.add_argument('--engines',nargs='+',choices=['firefox','chromium'],default=['firefox','chromium'])
    opt=cli.parse_args()
    with sync_playwright() as pc:
        for kind in opt.engines:
            b=pc.firefox.launch()if kind=='firefox'else launch(pc,False)
            try:run(b,opt,kind)
            finally:b.close()
