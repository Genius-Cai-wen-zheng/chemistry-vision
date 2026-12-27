"""Exercise the local GLB/MP4 comparison in two offline browser contexts.

Chromium receives the exact bytes from an interception fixture. Firefox uses
a file URL. No other web requests are allowed. The timing instrumentation
observes drawImage sources, not a timeline label or a preset pose.
"""
from pathlib import Path
import argparse,base64,hashlib,json,os,subprocess,time,sys
import numpy as np
from tools.screens import launch,page,sync_playwright

EXAMPLES=['lab/'+('solid/'if k=='NaCl'else'mol/')+k for k in ['H2O','NH3','CH4','C6H6','CO2','C60','NaCl']]
STILL=[0,37,48,95,144,191]
INSTRUMENT=r"""
window.tracePairs=[]
const draw=CanvasRenderingContext2D.prototype.drawImage
CanvasRenderingContext2D.prototype.drawImage=function(...args) {
 const result=draw.apply(this,args)
 if(this.canvas.id==='pair'){
  let source=args[0],p=document.getElementById('object'),d=p.dataset
  let timestamp=source.timestamp??null
  const n=timestamp===null?null:Math.round(timestamp*24/1e6)
  const a=Number(d.frame)*Math.PI/192
  const err=Math.max(...d.pose.split(' ').map((v,k)=>Math.abs(Number(v)-[0,Math.sin(a),0,Math.cos(a)][k])))
  window.tracePairs.push({frame:Number(d.frame),id:d.id,pts:n,timestamp,source:source.constructor.name,
    orientationError:err,elapsedMs:Math.round(performance.now())})
 }
 return result
}
"""
READY="""([id,i,movie])=>{
 const c=document.querySelector('#object'),v=document.querySelector('video'),p=document.querySelector('#pair')
 return c?.dataset.id===id&&c.dataset.frame===String(i)&&(!movie||
    (v.readyState>=2&&!v.seeking&&v.paused&&Math.floor(v.currentTime*24)===i&&
     document.getElementById('sheet').hidden&&document.getElementById('locating').hidden&&p.hidden))
}"""
# The CPU raster maps a world-space triangle to the true backing-store pixels.
# Sample the central square of the rectangular GLB canvas at the same pixel
# centers as the 5x video subsample; do not infer a bond angle from this test.
PIXELS="""()=>{
 const c=document.getElementById('object'),w=c.width,h=c.height,s=Math.min(w,h),v=document.querySelector('video')
 const left=c.getContext('2d').getImageData(0,0,w,h).data
 const aux=document.createElement('canvas')
 aux.width=aux.height=960
 const t=aux.getContext('2d',{willReadFrequently:true})
 t.drawImage(v,0,0)
 const right=t.getImageData(0,0,960,960).data
 let alpha='',luma=''
 for(let iy=0;iy<192;++iy)for(let ix=0;ix<192;++ix){
   const x=Math.floor((w-s)/2+(ix+.5)*s/192),y=Math.floor((h-s)/2+(iy+.5)*s/192)
   alpha+=String.fromCharCode(left[(y*w+x)*4+3])
   const i=4*((5*iy+2)*960+5*ix+2)
   const value=16+(219/255)*(.2126*right[i]+.7152*right[i+1]+.0722*right[i+2])
   luma+=String.fromCharCode(Math.round(value))
 }
 return [btoa(alpha),btoa(luma),v.currentTime,document.getElementById('angle').innerText,
    document.getElementById('score').innerText,document.getElementById('time').innerText]
}"""
LAYOUT="""async()=>{
 await document.fonts.ready
 await new Promise(requestAnimationFrame)
 await new Promise(requestAnimationFrame)
 const rect=e=>e.getBoundingClientRect(),box=e=>[rect(e).x,rect(e).y,rect(e).width,rect(e).height].map(Math.round)
 const visible=el=>el.getClientRects().length>0
 const controls=[...document.querySelectorAll('button,summary,input:not([type=file])')].filter(visible)
 const failTap=controls.filter(el=>rect(el).width<43.95||rect(el).height<43.95).map(e=>e.id||e.textContent)
 const cut=controls.filter(el=>!el.closest('#samples')&&!el.closest('dialog')&&
    (rect(el).left<-.5||rect(el).right>innerWidth+.5)).map(el=>el.id)
 const offset=document.body.scrollWidth-innerWidth
 const end=rect(document.querySelector('.player')).bottom+scrollY
 return {viewport:[innerWidth,innerHeight],dpr:devicePixelRatio,controls:controls.length,failTap,cut,
  horizontal:offset,height:document.body.scrollHeight,playerBottom:Math.round(end),
  model:box(document.querySelector('#object')),video:box(document.querySelector('video'))}
}"""
STATE="""()=>{const v=document.querySelector('video')
 return {...document.getElementById('object').dataset,mode:document.getElementById('pair').dataset.mode,
  notice:document.getElementById('notice').innerText,sheet:!document.getElementById('sheet').hidden,
  error:v.error?.message,status:document.getElementById('status').innerText,
  paused:v.paused,ready:v.readyState,time:v.currentTime,seeking:v.seeking}}
"""
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def limited(movie):
    indices='+'.join('eq(n,'+str(i)+')'for i in STILL)
    cmd=['ffmpeg','-nostdin','-v','error','-threads','1','-filter_threads','1','-i',movie,
         '-vf',"select='"+indices+"',extractplanes=y,scale=192:192:flags=neighbor",
         '-pix_fmt','gray','-fps_mode','passthrough','-an','-f','rawvideo','pipe:1']
    return np.frombuffer(subprocess.check_output(cmd),np.uint8).reshape(len(STILL),-1).astype(np.int16)
def wait(t,js,params=None,timeout=25):
    start=time.monotonic()
    while not t.evaluate(js,params):
        if time.monotonic()-start>timeout:
            raise AssertionError(('timeout',js[:85],params,t.evaluate(STATE)))
        t.wait_for_timeout(60)
def digest_bytes(raw):return hashlib.sha256(raw).hexdigest()

def review(pw,kind,path,folder,observed,records,catalog,all_models=False,fallback=False,quick=False):
    chrome=kind=='chromium'
    browser=launch(pw,False)if chrome else pw.firefox.launch()
    entry='https://archive.invalid/rotation.html'
    t=page(browser,1366,768)
    t.set_default_timeout(45000)
    ctx=t.context
    ctx.set_offline(True)
    ctx.add_init_script(INSTRUMENT)
    if fallback:ctx.add_init_script("Object.defineProperty(window,'VideoDecoder',{value:undefined})")
    folder.mkdir(parents=True,exist_ok=True)
    errors=[];blocked=[]
    r=dict(engine=kind,version=browser.version,delivery='intercepted bytes'if chrome else'file',
        forcedNativeFallback=fallback,offline=True,document=sha(path),errors=errors,requests=blocked,
        script=sha(Path(__file__)),layouts=[],screens={},movies=[],downloads=[],motions=[],inventory=[])
    def handle(req):
        if chrome and req.request.url==entry:
            return req.fulfill(path=path,content_type='text/html; charset=utf-8')
        blocked.append(req.request.url[:120]);req.abort()
    t.on('pageerror',lambda e:errors.append(str(e)[:260]))
    ctx.route('http**://**/*',handle)
    ctx.on('request',lambda req: blocked.append(req.url[:120])if req.url.startswith(('http:','https:'))and req.url!=entry else None)
    def save():
        (folder/'replay.json').write_text(json.dumps(r,ensure_ascii=False,indent=1)+'\n')
    def snap(label):
        file=folder/(label+'.png')
        t.screenshot(path=file)
        r['screens'][file.name]=sha(file)
    def act(id):
        t.locator('#'+id).tap()
    def jump(i):
        t.evaluate("""n=>{let s=document.querySelector('#seek');s.value=n;s.dispatchEvent(new Event('input',{bubbles:true}))}""",i)
    def ready(k,i=0,movie=True):
        wait(t,READY,[k,i,movie])
    def get(id,digest=None):
        with t.expect_download(timeout=30000) as event:act(id)
        dl=event.value
        data=dl.path().read_bytes()
        seen=digest_bytes(data)
        r['downloads'].append(dict(button=id,file=dl.suggested_filename,bytes=len(data),sha256=seen))
        if digest:assert seen==digest
        dl.delete()
        return data
    def inspect_frames(k):
        info=records[k]
        movie=Path('dist/data/media')/(catalog[k]['key']+'.mp4')
        assert sha(movie)==info['mp4']
        original=limited(movie)
        for index,i in enumerate(STILL):
            if i:jump(i)
            ready(k,i)
            bg,raw,pos,angle,score,label=t.evaluate(PIXELS)
            sampled=np.frombuffer(base64.b64decode(raw),np.uint8).astype(np.int16)
            mask=np.frombuffer(base64.b64decode(bg),np.uint8)!=0
            measured=original[index]<228
            dice=2*int(np.sum(mask&measured))/int(mask.sum()+measured.sum())
            delta=np.abs(sampled-original).mean(axis=1)
            result=dict(id=k,frame=i,leftPixels=int(mask.sum()),dice=round(dice,6),recorded=info['frameScores'][i],
              videoMeanAbsY=round(float(delta[index]),6),nearestOfSix=STILL[int(np.argmin(delta))],time=pos,
              yaw=angle,score=score,label=label)
            r['movies'].append(result)
            assert dice>.84 and abs(dice-info['frameScores'][i])<.027,result
            assert delta[index]<2.3 and delta[index]<=delta.min()+.025,result
            assert float(angle[:-1])==i*360/192 and label==f'{i+1} / 192' and abs(float(score[:-1])-100*info['frameScores'][i])<.0051,result
            if (k.endswith('H2O')and i in [0,48])or(k.endswith('C6H6')and i==37)or(k.endswith('NaCl')and i==144):
                snap(k.split('/')[-1]+'-frame-'+str(i+1))
    def motion(k,live=False,finish=False):
        act('start')
        ready(k,0,not live)
        t.evaluate('()=>{window.tracePairs.length=0}')
        act('play')
        if live:
            wait(t,"()=>Number(document.getElementById('object').dataset.frame)>2")
        else:
            wait(t,'()=>window.tracePairs.length>=3')
        if finish:wait(t,"()=>document.getElementById('play').textContent==='重播'",timeout=38)
        elif t.locator('#play').inner_text()=='暂停':act('play')
        data=t.evaluate('window.tracePairs')
        state=t.evaluate(STATE)
        ready(k,int(state['frame']),not live)
        r['motions'].append(dict(id=k,liveOnly=live,count=len(data),frames=data,end=t.evaluate(STATE)))
        if live:
            assert not data
        else:
            assert len(data)>1 and all(v['id']==k and v['orientationError']<1e-6 for v in data)
            if not fallback:
                assert all(v['pts']==v['frame']and v['source']=='VideoFrame'for v in data),data[:4]
                assert all(l['frame']<q['frame']for l,q in zip(data,data[1:]))
            else:assert all(v['source']=='HTMLVideoElement'for v in data)
        if finish:assert state['frame']=='191'
        print(kind,k,'motion',len(data),'pairs',state['mode'] if not live else'GLB',flush=True)
    def buttons():
        def prop(key,value):wait(t,"([k,v])=>document.getElementById('object').dataset[k]===v",[key,value])
        act('start');ready(EXAMPLES[0])
        act('in');prop('zoom','1.22000');prop('free','true')
        act('out');prop('zoom','1.00000')
        act('grid');prop('grid','false')
        act('grid');prop('grid','true')
        for which in ['yaw','tilt']:
            before=t.evaluate(STATE)
            act(which)
            wait(t,"prev=>document.getElementById('object').dataset.pose!==prev",before['pose'])
        moved=t.evaluate(STATE)
        act('sync');prop('free','false')
        restored=t.evaluate(STATE)
        assert restored['pose']=='0.0000000 0.0000000 0.0000000 1.0000000'
        box=t.locator('#object').bounding_box()
        x=box['x']+box['width']/2;y=box['y']+box['height']/2
        if chrome:
            session=ctx.new_cdp_session(t)
            def touch(kind,coords):
                session.send('Input.dispatchTouchEvent',dict(type='touch'+kind,
                    touchPoints=[dict(x=x+dx,y=y+dy,id=k)for k,dx,dy in coords]))
            touch('Start',[(0,0,0)])
            touch('Move',[(0,-35,32)])
            prop('free','true')
            touch('Start',[(0,-35,32),(1,40,32)])
            touch('Move',[(0,-70,32),(1,75,32)])
            wait(t,"()=>Number(document.getElementById('object').dataset.zoom)>1.25")
            two=t.evaluate(STATE)
            touch('End',[(1,75,32)])
            touch('Move',[(0,-80,23)])
            prop('dragging','1')
            touch('Cancel',[])
            prop('dragging','0')
            touch('Start',[(0,0,0)])
            touch('Move',[(0,42,15)])
            touch('End',[])
            prop('dragging','0')
            r['twoFinger']=two
            session.detach()
        t.mouse.move(x,y)
        t.mouse.down();t.mouse.move(x+box['width']*.58,y,steps=4);t.mouse.up()
        prop('free','true');prop('dragging','0')
        r['gestures']=[moved,restored,t.evaluate(STATE)]
        act('sync');prop('free','false')
        act('next');ready(EXAMPLES[0],1)
        act('prev');ready(EXAMPLES[0])
        act('low');ready(EXAMPLES[0],records[EXAMPLES[0]]['worst'])
        act('report')
        snap('chart')
        saved=json.loads(get('json'))
        assert saved['model']['id']==EXAMPLES[0]
        expected=records[EXAMPLES[0]]
        assert saved['model']['mp4']==expected['mp4']and saved['model']['glb']==expected['glb']
        assert [a['dice']for a in saved['measurements']]==expected['frameScores']
        command=json.loads(t.locator('#instruction').inner_text().splitlines()[-1])
        assert command==dict(visuals=EXAMPLES[:1],visualFormats=['mp4'])
        t.locator('#geometry summary').tap()
        ref=json.loads(Path('dist/data/models.json').read_bytes())[EXAMPLES[0]]
        assert t.locator('#points tbody tr').count()==3
        assert t.locator('#bondTable tbody tr').count()==2
        assert t.locator('#angleTable tbody tr').count()==1
        assert '104.48' in t.locator('#angleTable').inner_text()
        assert json.loads(get('saveGeometry'))==ref
        t.locator('#angleTable').scroll_into_view_if_needed()
        snap('water-coordinates')
        act('worst')
        get('saveGLB',expected['glb']);get('saveFilm',expected['mp4'])
        act('start')
        act('metadata');assert 'NIST'in t.locator('#credit').inner_text()
        t.locator('#details .close').tap()
        act('about')
        assert '84,096'in t.locator('#help').inner_text()
        t.locator('#details .close').tap()
    def change(k):
        t.locator('#samples button[data-id="'+k+'"]').tap()
        ready(k)
    def custom():
        k='lab/mol/CH3CH2OH'
        act('catalog')
        q=t.locator('#query')
        assert t.locator('#options button').count()==438
        q.fill('H₂O')
        assert t.locator('#options button').first.get_attribute('data-id')=='lab/mol/H2O'
        q.fill('乙醇')
        snap('search')
        t.locator('#options button[data-id="'+k+'"]').tap()
        ready(k,0,False)
        assert t.locator('#sheet').is_visible()
        assert t.locator('#saveFilm').is_disabled()
        motion(k,True)
        act('start')
        act('showCmd')
        assert k in t.locator('#instruction').inner_text()
        t.locator('#details .close').tap()
        media=Path('dist/data/media')
        raw=(media/(catalog[k]['key']+'.mp4')).read_bytes()
        assert digest_bytes(raw)==records[k]['mp4']
        changed=bytearray(raw);changed[-1]^=1
        for case,b in [('bad-size',raw[:-11]),('bad-digest',bytes(changed)),('good',raw)]:
            with t.expect_file_chooser()as picker:act('pick')
            picker.value.set_files(dict(name='lecture.mp4',mimeType='video/mp4',buffer=b))
            if case=='good':
                ready(k)
                assert t.locator('video').get_attribute('data-digest')==records[k]['mp4']
                get('saveFilm',records[k]['mp4'])
            else:
                wait(t,"()=>!document.querySelector('#notice').hidden&&document.querySelector('#notice').innerText.includes('不符')")
                assert t.locator('#sheet').is_visible() and t.locator('#saveFilm').is_disabled()
                t.evaluate("()=>{document.querySelector('#notice').hidden=true}")
            r.setdefault('attachment',[]).append(case)
        motion(k)
    def inventory():
        # Real fragment navigation and GLB rasterization on the product page.
        # Pace navigation below Chromium's same-document history flood limit.
        last=0
        for n,(k,a)in enumerate(records.items()):
            if time.monotonic()-last<.38:t.wait_for_timeout(390)
            last=time.monotonic()
            t.evaluate('id=>location.replace("#"+id)',k)
            ready(k,0,k in EXAMPLES)
            d=t.evaluate("""()=>{
              const c=document.getElementById('object'),data=c.getContext('2d').getImageData(0,0,c.width,c.height).data
              let alpha=0;for(let j=3;j<data.length;j+=68)if(data[j]===255)alpha++
              return {id:c.dataset.id,glb:c.dataset.digest,triangles:+c.dataset.triangles,alpha,
                 name:document.getElementById('title').firstChild.textContent}
            }""")
            assert d['id']==k and d['glb']==a['glb'] and d['triangles']==a['triangles']and d['alpha']>40,(k,d)
            r['inventory'].append(d)
            if (n+1)%40==0:save();print(kind,n+1,'GLBs',flush=True)
        assert len(r['inventory'])==438
    try:
        t.goto(entry if chrome else path.resolve().as_uri(),wait_until='domcontentloaded',timeout=90000)
        ready(EXAMPLES[0])
        if not fallback:
            for w,h in ([(1366,768)]if quick else [(320,640),(390,844),(800,600),(1024,600),
                    (1280,720),(1920,1080),(3840,2160),(1366,768)]):
                t.set_viewport_size(dict(width=w,height=h))
                result=t.evaluate(LAYOUT)
                r['layouts'].append(result)
                if w in [320,1024,1366,1920,3840]:snap('screen-'+str(w))
                assert result['horizontal']<2 and not result['failTap']and not result['cut'],result
                if w>=800 and h>=600:assert result['playerBottom']<=h,result
                if w>=1024:assert result['height']<=h+2,result
            print(kind,'layout OK',flush=True)
            buttons()
            print(kind,'buttons OK',flush=True)
        for k in (EXAMPLES[:1]if fallback or quick else EXAMPLES):
            if k!=EXAMPLES[0]:change(k)
            ready(k)
            inspect_frames(k)
            if k=='lab/solid/NaCl':
                act('metadata')
                assert '晶格常数' in t.locator('#descriptor').inner_text()
                t.locator('#geometry summary').tap()
                solid=json.loads(Path('dist/data/models.json').read_bytes())[k]
                assert t.locator('#points tbody tr').count()==len(solid['positions'])
                assert json.loads(get('saveGeometry'))==solid
                t.locator('#points').scroll_into_view_if_needed()
                snap('salt-coordinates')
                t.locator('#details .close').tap()
            motion(k,finish=k==EXAMPLES[0])
            save()
        if not fallback:
            custom()
            if all_models:inventory()
        assert not errors and not blocked
        r['complete']=True
    except Exception as e:
        r.update(complete=False,failed=str(e)[:1200])
        try:snap('last')
        except Exception:pass
        raise
    finally:
        save()
        browser.close()
    print(kind,'OK',len(r['movies']),'measured pairs,',len(r['inventory']),'additional models')
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('trace',type=Path)
    p.add_argument('--page',type=Path,default=Path('output/Rotation-check.html'))
    p.add_argument('--out',type=Path,default=Path('work/rotation-review/qa'))
    p.add_argument('--browser',choices=['chromium','firefox','both'],default='both')
    p.add_argument('--inventory',action='store_true')
    p.add_argument('--fallback',action='store_true')
    p.add_argument('--quick',action='store_true')
    a=p.parse_args()
    observed=json.loads(a.trace.read_bytes())
    assert observed['complete']and len(observed['assets'])==438
    records={q['id']:q for q in observed['assets']}
    cat=Path('dist/data/library.json')
    assert sha(cat)==observed['environment']['catalog']
    catalog={q['id']:q for q in json.loads(cat.read_bytes())['assets']}
    with sync_playwright()as pw:
        for kind in (['chromium','firefox']if a.browser=='both'else [a.browser]):
            review(pw,kind,a.page,a.out/(kind+('-fallback'if a.fallback else'')),
                   observed,records,catalog,a.inventory,a.fallback,a.quick)
if __name__=='__main__':main()
