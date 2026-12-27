"""Playwright helpers for the unmodified local player. All visual estimates are 2D UI tests only."""
from pathlib import Path
from urllib.parse import unquote,urlsplit
import json, os, shutil, time, statistics
from playwright.sync_api import sync_playwright
from evidence import BASE,DIST,Evidence,sha,dump
from checks import require

TRACE=r"""
window.auditEvents=[];window.frameTimes=[];window.frameOn=false;
for (const type of ['pointerdown','gotpointercapture','lostpointercapture','pointermove','pointerup','pointercancel','click']) {
 document.addEventListener(type,e=>{
  if (!e.target.matches?.('.viewport canvas,button,button *')) return;
  let line={type,id:e.pointerId,kind:e.pointerType,x:e.clientX,y:e.clientY,at:performance.now(),trusted:e.isTrusted,
           target:e.target.closest('button')?.dataset.act||e.target.closest('.viewport')?.id||'viewport'};
  auditEvents.push(line);
  if(type==='pointerdown'||type==='pointermove')requestAnimationFrame(()=>{line.nextFrame=performance.now()-line.at})
 },{capture:true,passive:true});
}
function track(t){if(frameOn)frameTimes.push(t);requestAnimationFrame(track)}
requestAnimationFrame(track)
"""

# Capture the rendered alpha silhouette and an opaque pixel hash. Geometry comes only
# from world-space coordinates, never inferred from screenshots.
CANVAS=r"""selector=>{
 const source=document.querySelector(selector)
 if(!source)return null
 const c=document.createElement('canvas');c.width=320;c.height=200
 const ctx=c.getContext('2d',{willReadFrequently:true});ctx.drawImage(source,0,0,c.width,c.height)
 const data=ctx.getImageData(0,0,c.width,c.height).data
 let h=2166136261,a=0,x0=320,x1=0,y0=200,y1=0,bright=0
 for(let i=0;i<data.length;i+=4){
   if(data[i+3]<48)continue
   a++;let x=i/4%320,y=Math.floor(i/1280);
   x0=Math.min(x,x0);x1=Math.max(x,x1);y0=Math.min(y,y0);y1=Math.max(y,y1)
   bright+=data[i]+data[i+1]+data[i+2]
   h=Math.imul(h^((data[i]<<24)+(data[i+1]<<16)+(data[i+2]<<8)+data[i+3]),16777619)
 }
 return {pixels:a,x0,x1,y0,y1,hash:h>>>0,meanRGB:a?Math.round(bright/a/3):0,
         engine:source.parentElement.dataset.engine,pipeline:source.parentElement.dataset.pipeline,
         preference:source.parentElement.dataset.rendererMode,projection:source.parentElement.dataset.projection,touchAction:getComputedStyle(source).touchAction}
}"""
def p95(items):
    if not items:return None
    return sorted(items)[(95*len(items)+99)//100-1]

class Screen:
    def __init__(self,report,engine='Canvas',size=(1366,768),dpr=1,url=None):
        self.e=report; self.out=report.out/report.name
        self.out.mkdir(exist_ok=True)
        self.request=engine
        self.engine='WebGL' if engine=='WebGL' else 'Canvas'
        self.preference={'Canvas':'auto','Auto':'auto','Software':'software','WebGL':'gpu'}[engine]
        self.size=size;self.dpr=dpr
        self.url=url or 'http://127.0.0.1:3547/index.html';self.served={};self.errors=[];self.external=[];self.failed=[]
        self.runtimes=[]
    def __enter__(self):
        self.pw=sync_playwright().start()
        chrome=os.getenv('CHROMIUM') or shutil.which('chromium') or shutil.which('google-chrome')
        flags=['--no-sandbox','--disable-dev-shm-usage','--disable-background-networking']
        flags+=['--disable-webgl'] if self.request=='Canvas' else ['--enable-webgl','--enable-unsafe-swiftshader','--use-angle=swiftshader']
        self.start=time.perf_counter()
        self.browser=self.pw.chromium.launch(executable_path=chrome,headless=True,args=flags)
        self.ctx=self.browser.new_context(has_touch=True,viewport=dict(width=self.size[0],height=self.size[1]),
                device_scale_factor=self.dpr,screen=dict(width=self.size[0],height=self.size[1]),locale='zh-CN',
                offline=True,service_workers='block')
        if self.preference!='auto':
            # Equivalent to the teacher's persisted preference. The default
            # automatic tests deliberately use a new empty browser context.
            self.ctx.add_init_script("if(location.protocol==='http:')localStorage.setItem('chem1:renderer3D',JSON.stringify("+json.dumps(self.preference)+"));")
        self.ctx.add_init_script(TRACE)
        if self.url.startswith('http://127.0.0.1:3547/'):
            # Offline loopback transport. The desktop blocks file:// via policy.
            # Route fulfillment is limited to production files only. Other requests fail.
            def offline(route):
                url=route.request.url
                f=(DIST/unquote(urlsplit(url).path).lstrip('/')).resolve()
                if not f.is_relative_to(DIST) or not f.is_file():
                    route.abort();return
                self.served[f.relative_to(DIST).as_posix()]=sha(f)
                route.fulfill(path=f)
            self.ctx.route('http://127.0.0.1:3547/**',offline)
        self.p=self.ctx.new_page()
        self.p.set_default_timeout(18000)
        self.p.on('pageerror',lambda e:self.errors.append(str(e)[:600]))
        self.p.on('request',lambda r:self.external.append(r.url[:200]) if r.url.startswith(('https:','http:')) and not r.url.startswith('http://127.0.0.1:3547/') else None)
        self.p.on('requestfailed',lambda r:self.failed.append([r.url[:180],r.failure]) if r.failure!='net::ERR_ABORTED' else None)
        self.cdp=self.ctx.new_cdp_session(self.p)
        self.cdp.send('Performance.enable')
        self.cdp.send('Emulation.setTouchEmulationEnabled',{'enabled':True,'maxTouchPoints':5})
        self.cdp.send('Network.enable')
        self.cdp.send('Network.emulateNetworkConditions',dict(offline=True,latency=0,downloadThroughput=-1,uploadThroughput=-1))
        self.e.data.update(browser=self.browser.version,requestedEngine=self.request,expectedEngine=self.engine,preference=self.preference,flags=flags,viewport=self.size,dpr=self.dpr,
           description='Linux Chromium 触摸模拟。浏览器离线，按文件原样提供回环响应。冷启动为新建无痕进程，文件可能仍在系统缓存。无希沃硬件或物理触控。')
        return self
    def __exit__(self,exc_type,value,tb):
        self.e.data['network']={'localFiles':self.served,'external':self.external,'failed':self.failed,'pageErrors':self.errors}
        self.browser.close();self.pw.stop()
    def route(self,name,wait=True):
        if self.p.url=='about:blank':
            self.p.goto(self.url+'#'+name,wait_until='domcontentloaded',timeout=60000)
        else:self.p.evaluate('r=>location.hash=r',name)
        if wait:self.wait_route(name)
    def wait_route(self,name):
        self.p.wait_for_function('r=>document.querySelector("main")?.dataset.visual===r',arg=name,timeout=45000)
    def tap(self,action,scope='',n=0):
        self.p.locator(scope+'[data-act="'+action+'"]').nth(n).tap()
    def snapshot(self,name):
        path=self.out/(name+'.png')
        self.p.screenshot(path=str(path),timeout=30000)
        return str(path.relative_to(self.e.out))
    def settle(self,frames=2):
        self.p.evaluate('''n=>new Promise(resolve=>{function step(){if(--n===0)resolve();else requestAnimationFrame(step)}requestAnimationFrame(step)})''',frames)
    def view(self,selector='.viewport canvas:first-child'):
        self.settle()
        return self.p.evaluate(CANVAS,selector)
    def memory(self):
        info={x['name']:x['value'] for x in self.cdp.send('Performance.getMetrics')['metrics']}
        return {k:info.get(k)for k in ('JSHeapUsedSize','JSHeapTotalSize','Nodes','Documents','JSEventListeners','LayoutCount')}
    def touch(self,kind,coords=()):
        args={'type':'touch'+kind,'touchPoints':[dict(x=round(x),y=round(y),id=i,radiusX=4,radiusY=4,force=.55) for i,x,y in coords]}
        self.cdp.send('Input.dispatchTouchEvent',args)
    def area(self,css='.viewport canvas:first-child'):
        v=self.p.locator(css).first.bounding_box()
        return (v['x']+v['width']/2,v['y']+v['height']/2,v['width'],v['height'])
    def scrub(self,selector,value):
        self.p.locator(selector).evaluate('''(node,v)=>{node.value=String(v);node.dispatchEvent(new Event('input',{bubbles:true}))}''',value)
    def body(self):
        return self.p.locator('main').inner_text()
    def boxes(self):
        return self.p.evaluate('''()=>[...document.querySelectorAll(".anglePad,.viewport,.orgModelTools,.dFoot,#tools,.orgTitle,.controlD,.screenHead,.blackInner,.bigEq,.trajSlider")]
        .filter(x=>x.getClientRects().length).map(b=>({name:b.className||b.id,rect:b.getBoundingClientRect().toJSON(),client:[b.clientWidth,b.clientHeight],scroll:[b.scrollWidth,b.scrollHeight]}))''')
    def buttons(self,selector='main button'):
        return self.p.evaluate('''s=>Array.from(document.querySelectorAll(s)).filter(b=>b.getClientRects().length&&!b.disabled)
          .map(b=>{let r=b.getBoundingClientRect(),x=r.left+r.width/2,y=r.top+r.height/2
            return {act:b.dataset.act,text:b.innerText||b.title,w:r.width,h:r.height,x:r.left,y:r.top,hit:b.contains(document.elementFromPoint(x,y))}})''',selector)
    def events(self,reset=False):
        return self.p.evaluate('clear=>clear?auditEvents.splice(0):auditEvents',reset)
    def measure_offline(self):
        v=self.view()
        t=round(1000*(time.perf_counter()-self.start),2)
        info=self.p.evaluate('''()=>({userAgent:navigator.userAgent,touchPoints:navigator.maxTouchPoints,
          viewport:[innerWidth,innerHeight],dpr:devicePixelRatio,online:navigator.onLine,
          navigation:performance.getEntriesByType("navigation").map(n=>({domContentLoaded:n.domContentLoadedEventEnd,load:n.loadEventEnd})),
          fonts:document.fonts.status})''')
        self.e.data.update(environment=info)
        return dict(launchToSampleMs=t,canvas=v,environment=info)
