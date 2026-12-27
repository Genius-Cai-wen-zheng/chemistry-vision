"""One browser, isolated loopback static server, public UI and canvas readback only."""
from probe import *
import argparse,contextlib,datetime,shutil,socket,sys,threading,time,traceback,platform
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from playwright.sync_api import sync_playwright
BUILD='228b2e9e54286732'
EXPECTED='f7d64d12756145ea4543f1f52b63a47034bda0f8b70b24596cc37440979ae123'
VIEW=(1032,710)
FILES={'':'index.html','app.css':'app.css','app.js':'app.js'}
PILOT=['C6H6','H2O','C2H2','C60','acrylonitrile','CH3CH2OH','halogenR','NaCl','blackP','CO2-dry']
EXAMPLES=set(PILOT+['C2H4','dichloroetheneZ','dichloroetheneE','lacticS','lacticR','quartz','ice-Ih','graphite'])
GLBS=sorted(k for k in MODELS if k.startswith(('lab/mol/','lab/solid/')))
assert len(GLBS)==438
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')
def save(p,content):
    temp=p.with_suffix(p.suffix+'.new')
    temp.write_text(json.dumps(content,ensure_ascii=False,indent=1))
    temp.replace(p)
def snapshot():
    app={k:(ROOT/'dist'/filename).read_bytes() for k,filename in FILES.items()}
    assert rhash(app['app.js'])==EXPECTED
    scene=json.loads((ROOT/'work/build/scene-version.json').read_text())
    assert scene['build']==BUILD
    old=OUT.parent/'glb-digests.json'
    dig={k:rhash(glb_path(k).read_bytes()) for k in GLBS}
    if old.exists():assert json.loads(old.read_text())==dig
    result=dict(scene=scene,files={FILES[k]:rhash(data) for k,data in app.items()},
      catalog={k:rhash((DATA/k).read_bytes()) for k in ('models.json','library.json')},
      geometry=dig,viewport=VIEW,dpr=1,thresholds={'alpha':128,'cpu_max_raw':0,'gl_max_raw_rate':.035,'max_outside_1px':0,
      'min_foreground':10,'min_occupied':100,'min_changed_mask':20,'min_changed_grid':3,'pick_min_alpha':128,'max_pick_errors':0},
      grid=[37,33],molecules=sum('/mol/' in k for k in GLBS),solids=sum('/solid/' in k for k in GLBS))
    if (OUT/'inputs.json').exists():assert json.loads((OUT/'inputs.json').read_text())==json.loads(json.dumps(result))
    save(OUT/'inputs.json',result)
    return app
@contextlib.contextmanager
def loopback(app):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*args):pass
        def do_GET(self):
            key=self.path.lstrip('/').split('?',1)[0]
            if key not in app:
                self.send_error(404);return
            data=app[key]
            self.send_response(200)
            self.send_header('Content-Type',{'':'text/html','app.css':'text/css','app.js':'text/javascript'}[key]+'; charset=utf-8')
            self.send_header('Cache-Control','no-store');self.send_header('Content-Length',str(len(data)));self.end_headers()
            self.wfile.write(data)
    server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
    thread=threading.Thread(target=server.serve_forever,daemon=True)
    thread.start()
    try:yield f'http://127.0.0.1:{server.server_port}/'
    finally:server.shutdown();server.server_close();thread.join()
BROWSER_ARGS=['--no-sandbox','--disable-dev-shm-usage','--disable-background-networking','--disable-component-update','--disable-sync',
              '--no-first-run','--no-default-browser-check','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader',
              '--renderer-process-limit=1']
PREP="""async ([path,proj])=>{
 const tick=()=>new Promise(resolve=>requestAnimationFrame(()=>resolve()));
 if(location.hash!=='#'+path) location.hash='#'+path;
 let i=0;
 while(document.querySelector('main')?.dataset.visual!==path||!document.querySelector('#scene0 canvas:not(.overlay)')){
   if(++i>180)throw Error('route');await tick()
 }
 const view=document.querySelector('#scene0');
 if(view.dataset.projection!==proj)document.querySelector('[data-act="mv:projection"]').click();
 if(document.querySelector('#measured').hidden)document.querySelector('[data-act="mv:measure"]').click();
 const clear=document.querySelector('[data-act="clearPick"]');if(clear)clear.click();
 await tick();await tick();
 return view.dataset.projection;
}"""
FRAME="""async (after)=>{
 if(after)await new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(()=>resolve())));
 const view=document.querySelector('#scene0'),c=view.querySelector('canvas:not(.overlay)'),r=c.getBoundingClientRect();
 return {png:c.toDataURL('image/png').split(',')[1],css:[view.clientWidth,view.clientHeight],pos:[r.x,r.y],
  pipeline:view.dataset.pipeline,proj:view.dataset.projection,path:document.querySelector('main').dataset.visual};
}"""
MEASURE="""()=>{let t=document.querySelector('#measured b')?.textContent||'';
 const m=t.match(/#([0-9]+)/),clear=document.querySelector('[data-act="clearPick"]');
 if(clear)clear.click();return m?Number(m[1]):null}"""
def begin(browser,url,path,mode,log):
    page=browser.new_page(viewport={'width':VIEW[0],'height':VIEW[1]},device_scale_factor=1)
    page.set_default_timeout(50000)
    page.add_init_script(f"localStorage.setItem('chem1:renderer3D',JSON.stringify('{mode}'))")
    responses=[]
    def allow(r):
        if r.request.url.startswith(url) and r.request.url[len(url):] in FILES:
            log['requests'].append(FILES[r.request.url[len(url):]])
            r.continue_()
        else:
            log['external']+=1;r.abort()
    page.route('**/*',allow)
    page.on('response',lambda r:responses.append(r) if r.url==url+'app.js' else None)
    page.on('pageerror',lambda e:log['pageErrors'].append(rhash(str(e).encode())))
    page.goto(url+'#'+path,wait_until='load',timeout=60000)
    log['app_sha256']=rhash(responses[-1].body());assert log['app_sha256']==EXPECTED
    page.wait_for_selector('#scene0 canvas:not(.overlay)')
    log['renderer']=page.evaluate("""()=>{const c=document.querySelector('#scene0 canvas:not(.overlay)');
        const gl=c.getContext('webgl2');if(!gl)return 'CPU ray';
        const e=gl.getExtension('WEBGL_debug_renderer_info');return gl.getParameter(e?e.UNMASKED_RENDERER_WEBGL:gl.RENDERER)}""")
    if mode=='gpu':
        log['glSamples']=page.evaluate('''()=>{
            const gl=document.querySelector('#scene0 canvas:not(.overlay)').getContext('webgl2');
            return {samples:gl.getParameter(gl.SAMPLES),subpixelBits:gl.getParameter(gl.SUBPIXEL_BITS),sampleBuffers:gl.getParameter(gl.SAMPLE_BUFFERS)}
        }''')
    page.context.set_offline(True)
    return page
def case(page,mode,path,session):
    start=time.monotonic()
    spec=dict(base=geometry(path),cfg=config(path),path=path)
    dx,dy,persp=spec['cfg'];proj='perspective' if persp else 'orthographic'
    assert page.evaluate(PREP,[path,proj])==proj
    data=[]
    for step in range(2):
        if step:
            x0,y0=fr['pos'];W,H=fr['css']
            x=round(x0+W/2);y=round(y0+H/2)
            page.mouse.move(x,y);page.mouse.down();page.mouse.move(x+dx,y+dy);page.mouse.up()
        fr=page.evaluate(FRAME,step)
        assert fr['proj']==proj and fr['path']==path
        obs=score(spec,mode,step,fr)
        pick=obs[0]['pick']
        page.mouse.click(*pick['point'])
        pick['actual']=page.evaluate(MEASURE)
        from sweep import sample_pairs
        obs[0]['rodTap']=sample_pairs(page,spec,step,obs[0],obs[1])
        data.append(obs)
    changes=compare(data)
    frames=[row[0] for row in data]
    issues=verdict(mode,frames,changes)
    A,B,_,nr=spec['base']
    result=dict(id=path,mode=mode,batch=session,drag=[dx,dy],degrees=round(math.degrees(math.hypot(dx,dy)*4/max(300,min(W,H))),6),
                atoms=len(A),rods=nr,guides=len(B)-nr,frames=frames,delta=changes,issues=issues,seconds=round(time.monotonic()-start,3))
    return result,[row[1] for row in data]

previous={}
watch=set()
extremes={}
def persist(mode,path,obs,imgs,folder):
    name=path.rsplit('/',1)[-1]
    if obs['issues'] and mode in previous:
        older,images=previous[mode]
        for i,buf in enumerate(images):
            (folder/'selected'/f'{mode}-{older}-{i}.png').write_bytes(buf)
    for i,buf in enumerate(imgs):
        fr=obs['frames'][i]
        watch_colours=any(not p['clear'] for p in fr['colour'])
        if mode in watch or name in EXAMPLES or obs['issues'] or fr['rodTap']['pairs'] or watch_colours:
            (folder/'selected'/f'{mode}-{name}-{i}.png').write_bytes(buf)
    if obs['issues']:watch.add(mode)
    else:watch.discard(mode)
    previous[mode]=name,imgs
    metrics=dict(boundary=max(f['raw']/f['n'] for f in obs['frames']),subtle=-obs['delta']['gridMovedVerified'],
                 layered=max(f['pick']['spheres'] for f in obs['frames']))
    for metric,score in metrics.items():
        key=(mode,metric)
        ptr=folder/f'{mode}-{metric}.json'
        if key not in extremes and ptr.exists():extremes[key]=json.loads(ptr.read_text())['value']
        if score>extremes.get(key,float('-inf')):
            extremes[key]=score
            for i,buf in enumerate(imgs):
                (folder/'selected'/f'{mode}-{metric}-{i}.png').write_bytes(buf)
            save(ptr,dict(id=path,value=score,statistic=metric))
    with (folder/f'{mode}.jsonl').open('a') as f:
        print(json.dumps(obs,ensure_ascii=False,separators=(',',':')),file=f,flush=True)
def readrows(folder,mode):
    file=folder/f'{mode}.jsonl'
    return [json.loads(s) for s in file.read_text().splitlines() if s] if file.exists() else []
def run(args):
    if os.getpriority(os.PRIO_PROCESS,0)<7:os.nice(7-os.getpriority(os.PRIO_PROCESS,0))
    if hasattr(os,'sched_getaffinity'):
        available=sorted(os.sched_getaffinity(0))
        os.sched_setaffinity(0,set(available[-2:]))
    app=snapshot()
    folder=OUT/args.series
    (folder/'selected').mkdir(parents=True,exist_ok=True)
    desired=([modelpath(x) for x in PILOT] if args.pilot else GLBS)
    if args.ids:desired=[modelpath(x) for x in args.ids.split(',')]
    if args.limit:desired=desired[:args.limit]
    start=time.monotonic()
    with loopback(app) as url,sync_playwright() as p:
        brow=p.chromium.launch(executable_path=shutil.which('chromium'),args=BROWSER_ARGS,headless=True,timeout=70000)
        for mode in ([args.mode] if args.mode else ['software','gpu']):
            done={r['id'] for r in readrows(folder,mode)}
            todo=[k for k in desired if k not in done]
            for offset in range(0,len(todo),64):
                if (OUT/'PAUSE').exists(): print('paused',flush=True);return
                paths=todo[offset:offset+64]
                batch=f'{mode}-{time.time_ns()}'
                state=dict(id=batch,mode=mode,nice=os.getpriority(os.PRIO_PROCESS,0),cpu_limit=len(os.sched_getaffinity(0)),
                       started=now(),requests=[],external=0,pageErrors=[],browser=brow.version,offlineAfterLoad=True)
                page=begin(brow,url,paths[0],mode,state)
                save(folder/f'{batch}.json',state)
                for i,path in enumerate(paths):
                    if (OUT/'PAUSE').exists():
                        state['stopped']=now();state['pause']=True;save(folder/f'{batch}.json',state)
                        page.context.close();brow.close();print('paused',flush=True);return
                    state['last']=path
                    try:obs,pngs=case(page,mode,path,batch)
                    except Exception as err:
                        state['exception']=type(err).__name__
                        state['location']=[[Path(x.filename).name,x.lineno] for x in traceback.extract_tb(err.__traceback__)[-5:]]
                        save(folder/f'{batch}.json',state)
                        print('failed',mode,path,state['exception'],state['location'],flush=True);raise
                    persist(mode,path,obs,pngs,folder)
                    state['n']=i+1
                    current=offset+i+1
                    if args.pilot or obs['issues'] or current%10==0 or current==len(todo):
                        print(mode,current,'of',len(todo),path,'case',obs['seconds'],'total',round(time.monotonic()-start,1),
                              obs['issues'] or 'ok','raw',[x['raw'] for x in obs['frames']],flush=True)
                        save(folder/f'{batch}.json',state)
                    if state['external'] or state['pageErrors']:raise RuntimeError('browser error')
                state['stopped']=now();save(folder/f'{batch}.json',state);page.context.close()
        brow.close()
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--mode',choices=['software','gpu'])
    parser.add_argument('--series',default='full')
    parser.add_argument('--pilot',action='store_true')
    parser.add_argument('--ids',default='')
    parser.add_argument('--limit',type=int,default=0)
    options=parser.parse_args()
    assert options.series.isalnum()
    run(options)
