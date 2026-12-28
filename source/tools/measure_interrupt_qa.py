"""Interrupt real measurement transitions without relying on a fixed sleep.

Browser touches go through the normal event pipeline. Injected simultaneous
actions and graphics loss are separate stress probes, not hardware tests.
"""
from pathlib import Path
import argparse,base64,json,math
from tools.screens import launch,page,sync_playwright
from tools.measure_view_qa import OBSERVE,sha,degrees,LAYOUT
from tools.measurementqa import geometry,target

TRACE="""(()=>{
 window.qaEvents=[]
 const note=e=>{
   // A retired canvas loses capture at the document after a driver reset.
   if(!(e.target instanceof Element)){
     qaEvents.push({event:e.type,target:e.target.nodeName,t:performance.now(),trusted:e.isTrusted,id:e.pointerId})
     return
   }
   const viewport=e.target.closest('.viewport'),button=e.target.closest('[data-act]')
   if(viewport||button)qaEvents.push({event:e.type,scene:viewport?.id,action:button?.dataset.act,
     t:performance.now(),trusted:e.isTrusted,id:e.pointerId,pointer:e.pointerType})
 }
 for(const kind of ['click','pointerdown','pointerup','pointercancel','gotpointercapture',
                     'lostpointercapture','webglcontextlost'])
   document.addEventListener(kind,note,{capture:true,passive:true})
})()"""
SNAP="""()=>({
 route:document.querySelector('main')?.dataset.visual,
 angle:document.querySelector('#measured')?.innerText,
 busy:document.querySelectorAll('#angleTools [aria-busy=true]').length,
 buttons:Array.from(document.querySelectorAll('#angleTools button'),b=>[b.dataset.act,b.innerText]),
 views:Array.from(document.querySelectorAll('.viewport'),e=>({
   id:e.id,projection:e.dataset.projection,pipeline:e.dataset.pipeline,
   size:[e.clientWidth,e.clientHeight,e.querySelector('canvas').width,e.querySelector('canvas').height],
   layers:e.querySelectorAll('canvas').length,
   touch:getComputedStyle(e.querySelector('canvas')).touchAction,
   tail:readSegments('#'+e.id).at(-1)
 }))
})"""
TICK="""k=>new Promise(r=>{
 const step=()=>{if(--k<=0)r(true);else requestAnimationFrame(step)}
 requestAnimationFrame(step)
})"""
def test(b,engine,opt):
    out=opt.out/engine
    out.mkdir(parents=True,exist_ok=True)
    inputbytes=opt.page.read_bytes()
    url='https://interrupt.invalid/'
    start=opt.page.resolve().as_uri() if engine=='firefox' else url
    gpu=engine=='webgl'
    driver='webgl-mesh' if gpu else 'raycast-zbuffer'
    result=dict(engine=engine,version=b.version,librarySHA=sha(inputbytes),script=sha(Path(__file__).read_bytes()),
                states=[],captures=[],requests=[],errors=[],completed=False)
    t=page(b,1366,768,force_webgl=gpu)
    ctx=t.context
    ctx.set_offline(True)
    ctx.add_init_script(OBSERVE)
    ctx.add_init_script(TRACE)
    t.set_default_timeout(20000)
    def route(r):
        if r.request.url==url and engine!='firefox':
            result['requests'].append(url)
            return r.fulfill(body=inputbytes,content_type='text/html; charset=utf-8')
        result['errors'].append(r.request.url[:100]);r.abort()
    ctx.route('http**://**/*',route)
    t.on('pageerror',lambda e:result['errors'].append(str(e)[:180]))
    def tick(n=3):t.evaluate(TICK,n)
    def tap(action):t.locator('[data-act="'+action+'"]:visible').first.tap()
    def nav(key):
        t.goto(start+'#'+key,wait_until='domcontentloaded')
        t.wait_for_function("v=>document.querySelector('main')?.dataset.visual===v&&document.querySelector('#scene0[data-pipeline] canvas')",arg=key)
        tick()
        assert t.locator('#scene0').get_attribute('data-pipeline')==driver
    def idle():
        t.wait_for_function("()=>!document.querySelector('#angleTools [aria-busy=true]')")
        tick()
    def hashframe(i):
        data=t.locator(f'#scene{i} canvas').first.evaluate('c=>c.toDataURL().split(",")[1]')
        png=base64.b64decode(data)
        assert len(png)>1800
        return sha(png)
    def witness(key,photo=False):
        idle()
        d=t.evaluate(SNAP)
        d['id']=key
        result['states'].append(d)
        assert not d['busy'] and all(v['layers']==2 and v['touch']=='none' for v in d['views']),d
        for i,v in enumerate(d['views']):v['sha']=hashframe(i)
        if photo:
            f=out/(key+'.png')
            t.screenshot(path=f)
            result['captures'].append([f.name,sha(f.read_bytes())])
        return d
    def pick(pair=False):
        nav('lab/mol/H2O'+('/NH3' if pair else ''))
        witness('initial-pair' if pair else 'initial')
        if pair:tap('syncPair')
        tap('mv:measure');tick()
        p=geometry('lab/mol/H2O',3)
        for i in [2,1,3]:
            bounds=t.locator('#scene0 canvas').first.bounding_box()
            t.touchscreen.tap(*target(bounds,p,i))
            tick(2)
            assert '#'+str(i) in t.locator('#measured').inner_text()
        assert '104.5°' in t.locator('#measured').inner_text()
        return witness('pick'+('-pair' if pair else ''))
    def invariant(d,ref):
        assert d['route']==ref['route'] and d['angle']==ref['angle'] and d['buttons']==ref['buttons'],d
        assert len(d['views'])==len(ref['views'])
        assert d['views'][0]['tail']['v']==ref['angle']
    def restored(d,ref):
        invariant(d,ref)
        for a,b0 in zip(d['views'],ref['views'],strict=True):
            assert a['projection']==b0['projection']
            if a['pipeline']==b0['pipeline']:assert a['sha']==b0['sha'],d
        a,b0=(v['views'][0]['tail']['points'] for v in (d,ref))
        assert max(math.dist(x,y)for x,y in zip(a,b0))<.03
    def view(which,key,ref,photo=False):
        tap('angleLook:'+which)
        d=witness(key,photo)
        invariant(d,ref)
        pts=d['views'][0]['tail']['points']
        if which=='front':
            assert abs(degrees(pts)-104.47984)<.005
        elif which=='side':assert math.dist(pts[0],pts[2])<.03
        else:restored(d,ref)
        return d
    def save():
        (out/'checks.json').write_text(json.dumps(result,ensure_ascii=False,indent=1)+'\n')
    def burst(trigger,commands):
        # On a real touch click issue deterministic same-task application
        # commands from a one-shot observer. Log the exact recipient and the
        # interrupted busy state before each injected command.
        t.evaluate("""([trigger,commands])=>{
          window.qaBurst=[]
          const row=document.querySelector('#angleTools')
          const observe=new MutationObserver(()=>{
            const busy=row.querySelector('[aria-busy=true]')
            if(busy?.dataset.act!==trigger)return
            observe.disconnect()
            for(const act of commands){
              const target=document.querySelector('[data-act="'+act+'"]')
              qaBurst.push({act,inFlight:row.querySelector('[aria-busy=true]')?.dataset.act,shown:!!target?.getClientRects().length})
              target.click()
            }
          })
          observe.observe(row,{attributes:true,attributeFilter:['aria-busy'],subtree:true})
        }""",[trigger,commands])
        tap(trigger)
        t.wait_for_function('n=>qaBurst.length===n',arg=len(commands))
        probe=t.evaluate('qaBurst')
        result.setdefault('bursts',[]).append(probe)
        assert probe[0]['inFlight']==trigger and all(q['shown'] for q in probe),probe
    def fingers(ref):
        cdp=ctx.new_cdp_session(t)
        el=t.locator('#scene0 canvas').first
        box=el.bounding_box()
        def side(x,y,i=1):
            return dict(x=box['x']+box['width']*x,y=box['y']+box['height']*y,id=i)
        def send(kind,*pts):
            cdp.send('Input.dispatchTouchEvent',dict(type='touch'+kind,touchPoints=list(pts)))
        def release(key):
            idle()
            d=witness(key)
            invariant(d,ref)
            time1=len(t.evaluate('readSegments("#scene0")'))
            tick(5)
            assert len(t.evaluate('readSegments("#scene0")'))==time1,key
            return d
        from tools.verify_contacts import transition
        result['contacts']=[]
        def phase(phase):
            # The application recomputes these point projections from space
            # before drawing each measurement overlay.
            moment=t.evaluate(SNAP)
            invariant(moment,ref)
            return moment['views'][0]['tail']['points']
        def delta(a,b):
            return max(math.dist(x,y)for x,y in zip(a,b,strict=True))
        for lifted in (1,2):
            proof={}
            result['contacts'].append(proof)
            before=ref['views'][0]['tail']['points']
            sequence=transition(cdp,t,el,lifted,proof,phase)
            pinch=sequence['pinch']
            ratio=math.dist(pinch[0],pinch[2])/math.dist(before[0],before[2])
            proof['magnification']=ratio
            assert 1.30<ratio<1.48,proof
            assert delta(pinch,sequence['lift'])<.03
            assert .005<delta(pinch,sequence['first'])<17,proof
            assert delta(sequence['first'],sequence['continuation'])>1
            assert delta(sequence['continuation'],sequence['finish'])<.03
            d=release('pinch-lift-'+str(lifted)+'-continue-cancel')
            assert d['views'][0]['sha']!=ref['views'][0]['sha']
            assert d['views'][1]['sha']!=ref['views'][1]['sha']
            assert delta(d['views'][0]['tail']['points'],sequence['finish'])<.03
            view('back','pinch-restored-'+str(lifted),ref)
            save()
        send('Start',side(.38,.50))
        send('Move',side(.42,.47))
        send('Move',side(.63,.44))
        send('Move',side(1.04,.6))
        send('End')
        moved=release('drag-outside')
        assert moved['views'][0]['sha']!=ref['views'][0]['sha']
        view('back','outside-restored',ref)
        if gpu:
            send('Start',side(.45,.55))
            send('Move',side(.55,.5))
            tick()
            ok=el.evaluate("""c=>{
              const ext=c.getContext('webgl2')?.getExtension('WEBGL_lose_context')
              if(!ext)return false
              ext.loseContext()
              return true
            }""")
            assert ok,'Driver fault injection unavailable'
            t.wait_for_function("()=>document.querySelector('#scene0').dataset.pipeline==='raycast-zbuffer'")
            send('Cancel')
            after=release('driver-loss-during-touch')
            assert after['views'][1]['pipeline']=='webgl-mesh'
            view('front','mixed-front',ref,True)
            view('side','mixed-side',ref)
            view('back','mixed-restored',ref)
            tap('sources');tap('choose3d:gpu')
            t.wait_for_function("()=>[...document.querySelectorAll('.viewport')].every(v=>v.dataset.pipeline==='webgl-mesh')")
            both=witness('mesh-restored',True)
            restored(both,ref)
        cdp.detach()
    try:
        ref=pick()
        view('front','front',ref)
        burst('angleLook:side',['angleLook:front','angleLook:side','angleLook:back'])
        restored(witness('rapid-back'),ref)
        burst('angleLook:front',['angleLook:front','angleLook:side'])
        rapid=witness('rapid-side')
        invariant(rapid,ref)
        pts=rapid['views'][0]['tail']['points']
        assert math.dist(pts[0],pts[2])<.03
        burst('angleLook:back',['mv:reset'])
        cleared=witness('reset-during-motion')
        assert cleared['angle']=='' and cleared['buttons']==[] and cleared['views'][0]['projection']=='perspective'
        # Reset also closes the measurement strip. Compare the unmeasured
        # canvas with the unmeasured initial state, at its own sampling size.
        for field in ('size','sha'):
            assert cleared['views'][0][field]==result['states'][0]['views'][0][field]
        save()
        pair=pick(True)
        burst('angleLook:side',['angleLook:front','angleLook:back'])
        restored(witness('pair-rapid-back'),pair)
        view('side','pair-side',pair)
        t.set_viewport_size(dict(width=768,height=1024))
        tick()
        portrait=witness('portrait',True);invariant(portrait,pair)
        p=portrait['views'][0]['tail']['points']
        assert math.dist(p[0],p[2])<.03
        layout=t.evaluate(LAYOUT)
        result['portrait']=layout
        assert layout['overflow']<=1 and layout['horizontal']<=1 and all(q['hit'] for q in layout['buttons'])
        t.set_viewport_size(dict(width=1366,height=768))
        tick()
        view('back','resized-back',pair)
        if engine!='firefox':fingers(pair)
        else:result['cdp']='Chromium only'
        burst('angleLook:side',['clearPick'])
        d=witness('cleared-pair')
        assert not d['buttons'] and '两点测距' in d['angle']
        tap('mv:reset')
        nav('lab/mol/CH4')
        switched=witness('other-model')
        assert switched['angle']=='' and not switched['buttons']
        assert len(switched['views'])==1 and switched['views'][0]['projection']=='perspective'
        trace=t.evaluate('qaEvents')
        if engine!='firefox':
            assert any(e['event']=='pointercancel' and e['trusted'] for e in trace)
            assert any(e['event']=='gotpointercapture' for e in trace)
        assert any(e['event']=='click' and e.get('action')=='angleLook:front' and e['trusted'] for e in trace)
        assert not result['errors']
        result['completed']=True
    except Exception as error:
        result['failure']=str(error)[:600]
        t.screenshot(path=out/'failure.png')
        raise
    finally:
        result['events']=t.evaluate('qaEvents')
        result['actions']=t.evaluate('activations')
        save()
        ctx.close()
    print(engine,len(result['states']),'states',len(result['events']),'events',flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--page',type=Path,default=Path('output/ChemistryVision-3D.html'))
    p.add_argument('--out',type=Path,default=Path('work/measure-interrupt'))
    p.add_argument('--engines',nargs='+',choices=['software','webgl','firefox'],default=['software','webgl','firefox'])
    opt=p.parse_args()
    with sync_playwright() as pw:
        for engine in opt.engines:
            browser=pw.firefox.launch() if engine=='firefox' else launch(pw,engine=='webgl')
            try:test(browser,engine,opt)
            finally:browser.close()
