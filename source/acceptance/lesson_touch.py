"""Replay the real 12-slide polarity HTML in a fresh disconnected Chromium context.
Touch inputs are CDP touchscreen events. Observe ink pixels and the public layout;
no product variable or camera pose is injected into the tested document.
"""
import shutil,os
from playwright.sync_api import sync_playwright
from math import dist

from checks import require
from evidence import DIST,cmdline,Evidence,sha
from screen import Screen,CANVAS
from touch import case,same

LESSON=DIST/'examples/polarity.html'
URL='http://127.0.0.1:3547/examples/polarity.html'
SHELL='nav [data-action="{}"]'
VIEW='.viewport canvas:first-child'
GEOMETRY=r"""()=>{
 const info=el=>{const r=el.getBoundingClientRect(),x=r.x+r.width/2,y=r.y+r.height/2
 const h=document.elementFromPoint(x,y)
 return {name:el.dataset.action||el.dataset.act||el.getAttribute('aria-label')||el.innerText,
    x:r.x,y:r.y,width:r.width,height:r.height,hit:el.contains(h),font:getComputedStyle(el).fontSize,
    onscreen:r.x>=-0.5&&r.y>=-0.5&&r.right<=innerWidth+.5&&r.bottom<=innerHeight+.5}}
 const items=s=>Array.from(document.querySelectorAll(s)).filter(el=>el.getClientRects().length&&getComputedStyle(el).visibility==='visible')
 const scope=document.querySelector('#page')||document.querySelector('.inline3D')
 const bad=items('#sheet,#page,.row,#title,.copy,#tools,nav,.inlineLabel,.inlineTools,.inline3D').filter(x=>x.scrollWidth-x.clientWidth>3)
 return {viewport:[innerWidth,innerHeight,devicePixelRatio],scrollWidth:document.documentElement.scrollWidth,overflow:bad.map(e=>[e.id||e.className,e.scrollWidth,e.clientWidth]),
   controls:items('nav button,#page button,.inlineTools button').filter(b=>!b.disabled).map(info),
   panes:items('#page iframe,.viewport').map(info),height:[scope.clientHeight,scope.scrollHeight],
   heading:document.querySelector('#title')?.innerText,body:scope.innerText,fonts:document.fonts.status}
}"""
INK=r"""()=>{
 const cv=document.querySelector('#ink'),gate=document.querySelector('.inkGate'),el=document.querySelector('#page iframe')
 const base={hidden:cv.hidden,gate:gate?!gate.hidden:false,inert:el?.inert,writing:document.querySelector('nav [data-action="pen"]').getAttribute('aria-pressed')}
 if(cv.hidden)return base
 const r=cv.getBoundingClientRect(),w=cv.width,h=cv.height,d=cv.getContext('2d').getImageData(0,0,w,h).data
 let x0=w,x1=-1,y0=h,y1=-1,n=0
 for(let i=3;i<d.length;i+=4)if(d[i]>127){n++;let k=(i-3)/4,x=k%w,y=Math.floor(k/w)
 x0=Math.min(x,x0);x1=Math.max(x,x1);y0=Math.min(y,y0);y1=Math.max(y,y1)}
 return {...base,opaque:n,centre:[r.x+r.width*(x0+x1+1)/(2*w),r.y+r.height*(y0+y1+1)/(2*h)],size:[(x1-x0+1)*r.width/w,(y1-y0+1)*r.height/h]}
}"""

class LessonScreen(Screen):
    """Normal service-worker policy and offline transport. Playwright's
    service_workers=block injects a navigator.serviceWorker read into every
    frame, including opaque sandboxed frames where that read itself throws.
    Do not weaken the lesson's own sandbox, or suppress page errors.
    """
    def __enter__(self):
        self.pw=sync_playwright().start()
        flags=['--no-sandbox','--disable-dev-shm-usage','--disable-background-networking','--enable-webgl','--enable-unsafe-swiftshader','--use-angle=swiftshader']
        self.browser=self.pw.chromium.launch(executable_path=os.getenv('CHROMIUM')or shutil.which('chromium'),headless=True,args=flags)
        self.ctx=self.browser.new_context(has_touch=True,viewport={'width':self.size[0],'height':self.size[1]},device_scale_factor=self.dpr,locale='zh-CN',offline=True)
        def local(route):
            self.served['examples/polarity.html']=sha(LESSON)
            route.fulfill(path=LESSON)
        self.ctx.route(URL,local)
        self.p=self.ctx.new_page()
        self.p.on('pageerror',lambda ex:self.errors.append(str(ex)[:380]))
        self.p.on('request',lambda r:self.external.append(r.url[:180]) if r.url.startswith(('http:','https:'))and r.url.rstrip('/')!=URL else None)
        self.p.on('requestfailed',lambda r:self.failed.append([r.url[:130],r.failure])if r.failure!='net::ERR_ABORTED'else None)
        self.cdp=self.ctx.new_cdp_session(self.p)
        self.cdp.send('Emulation.setTouchEmulationEnabled',{'enabled':True,'maxTouchPoints':5})
        self.cdp.send('Network.enable')
        self.cdp.send('Network.emulateNetworkConditions',dict(offline=True,latency=0,downloadThroughput=-1,uploadThroughput=-1))
        self.e.data.update(browser=self.browser.version,flags=flags,offline=True,initialViewport=self.size,dpr=self.dpr)
        return self

def nav(s,name):
    s.p.locator(SHELL.format(name)).tap(timeout=17000);s.settle(3)
def load(s,no):
    # Explicit reload for #pN, as hash changes alone are not slide navigation.
    s.p.goto('about:blank')
    s.p.goto(URL+'#p'+str(no),wait_until='domcontentloaded',timeout=90000)
    s.p.locator('#counter').wait_for(timeout=30000)
    s.p.wait_for_function('()=>!document.querySelector("#page").classList.contains("pageTurn")')
    s.p.evaluate('()=>document.fonts.ready.then(()=>true)');s.settle(3)
    require(s.p.evaluate('!navigator.onLine'),'浏览器断网状态未生效')
    s.p.evaluate("""()=>{
        window.__auditPen=[]
        for(let name of ['pointerdown','pointerup','pointercancel','lostpointercapture','click']){
            document.addEventListener(name,e=>{
                const t=e.target.closest?.('button[data-action],#ink')
                if(!t)return
                const q={name,target:t.dataset.action||t.id,at:performance.now(),x:e.clientX,y:e.clientY,trusted:e.isTrusted,kind:e.pointerType}
                window.__auditPen.push(q)
                requestAnimationFrame(()=>{q.next=performance.now();q.writing=document.querySelector('nav [data-action=pen]').ariaPressed})
            },true)
        }
    }""")
def settle(s,n):
    s.p.wait_for_function('n=>location.hash==="#p"+n&&!document.querySelector("#page").classList.contains("pageTurn")',arg=n)
    s.settle(3)
def inner(s):
    f=s.p.locator('#page iframe').element_handle(timeout=12000).content_frame()
    f.wait_for_selector(VIEW,timeout=40000)
    f.wait_for_function('()=>Array.from(document.querySelectorAll(".inline3D .viewport canvas:first-child")).every(c=>c.width>10&&c.parentElement.dataset.pipeline)')
    s.settle(5);return f
def fingerprint(f,index):
    return f.evaluate(CANVAS,'.inlineScenes .viewport:nth-child('+str(index+1)+') canvas:first-child')
def drag(s,rect,a,b):
    x=rect['x']+rect['width']/2;y=rect['y']+rect['height']/2
    r=min(rect['width'],rect['height'])
    x1,y1=x+a[0]*r,y+a[1]*r;x2,y2=x+b[0]*r,y+b[1]*r
    s.touch('Start',[(1,x1,y1)])
    for j in range(1,7):s.touch('Move',[(1,x1+(x2-x1)*j/6,y1+(y2-y1)*j/6)])
    s.touch('End');s.settle(4)
def measure(s,f,index):
    area=f.locator(VIEW).nth(index).bounding_box();result=s.p.evaluate(INK)
    result.update(area=area,model=fingerprint(f,index))
    if not result['hidden'] and result.get('opaque',0)>0:
        r=min(area['width'],area['height']);x,y=result['centre']
        result['offset']=[(x-area['x']-area['width']/2)/r,(y-area['y']-area['height']/2)/r]
        result['extent']=[t/r for t in result['size']]
    return result

def annotation(s,n,index):
    action='第 '+str(n)+' 页，'+('右侧氨'if index else '甲烷')+'。先拖旋，点批注，在模型右上方划线。收笔、全屏并返回，下一页后退回。隐藏批注、转动、恢复批注。'
    with case(s,'examples/polarity.html#p'+str(n)+'/annotation','P1',action,'批注随所选视口缩放。回页恢复相同模型姿态。隐藏后可继续转动，恢复时笔迹和原姿态一起回来。',str(n)+'-restored')as d:
        load(s,n)
        if n==5:
            s.p.locator('[data-action="pairs"]').tap()
            s.p.wait_for_function('()=>document.querySelector("[data-action=pairs]").ariaPressed==="true"')
        f=inner(s);target=f.locator(VIEW).nth(index)
        d['before']=fingerprint(f,index)
        drag(s,target.bounding_box(),(-.08,-.01),(.13,.09))
        d['rotated']=fingerprint(f,index)
        require(not same(d['before'],d['rotated']),'拖动未使对应分子转动')
        nav(s,'pen');s.p.locator('#ink').wait_for(state='visible',timeout=15000);s.settle(2)
        drag(s,target.bounding_box(),(-.08,-.21),(.22,-.09))
        d['afterStroke']=s.p.evaluate(INK)
        nav(s,'pen')
        d['threeFramesAfterTap']=s.p.evaluate(INK)
        try:
            s.p.wait_for_function('()=>document.querySelector("nav [data-action=pen]").ariaPressed==="false"',timeout=3500)
        finally:
            d['events']=s.p.evaluate('window.__auditPen')
        d['saved']=saved=measure(s,f,index);d['initialScreenshot']=s.snapshot(str(n)+'-saved')
        require(saved.get('opaque',0)>45 and saved['inert']and saved['gate'],'收笔后无有效笔迹或模型未锁定')
        require(dist(saved['offset'],[.07,-.15])<.025,'初始批注偏离手指')
        def retained(key,samepose):
            state=measure(s,f,index);d[key]=state
            require(state.get('opaque',0)>45 and state['inert'],'批注消失或模型误解锁')
            require(dist(saved['offset'],state['offset'])<.025 and dist(saved['extent'],state['extent'])<.045,'批注相对视口的中心或长度发生变化')
            if samepose:require(same(saved['model'],state['model']),'模型没有恢复到标记时的视角')
        nav(s,'full');d['fullscreen']=s.p.evaluate('Boolean(document.fullscreenElement)')
        if d['fullscreen']:
            retained('insideFull',False);nav(s,'full')
        elif s.p.locator('dialog[open]').count():s.p.locator('#done').tap()
        require(d['fullscreen']and not s.p.evaluate('Boolean(document.fullscreenElement)'),'全屏未能进入并返回')
        s.p.set_viewport_size(dict(width=1920,height=1080));s.settle(8)
        retained('expanded',False);d['largeScreenshot']=s.snapshot(str(n)+'-expanded')
        s.p.set_viewport_size(dict(width=1024,height=600));s.settle(8)
        retained('backToSmall',True)
        nav(s,'next');settle(s,n+1);d['next']=s.p.evaluate(INK)
        require(d['next']['hidden'],'下一页误显示旧批注')
        nav(s,'prev');settle(s,n);f=inner(s);s.p.locator('.inkGate').wait_for(state='visible',timeout=15000)
        retained('returned',True)
        s.p.locator('.inkGate').tap();s.settle(3)
        d['hidden']=measure(s,f,index);require(d['hidden']['hidden']and not d['hidden']['inert'],'隐藏批注后未恢复模型交互')
        drag(s,f.locator(VIEW).nth(index).bounding_box(),(.1,.1),(-.13,-.05))
        d['otherPose']=fingerprint(f,index);require(not same(saved['model'],d['otherPose']),'隐藏后分子无法继续转动')
        nav(s,'pen');s.p.locator('#ink').wait_for(state='visible',timeout=15000);s.settle(4)
        retained('reactivated',True)
        if n==5:require(s.p.locator('[data-action="pairs"]').get_attribute('aria-pressed')=='true','氨孤电子对状态未恢复')
    if 'reactivated'in d:
        with case(s,'examples/polarity.html#p'+str(n)+'/erase','P1','撤销最后一笔，再画一笔并清除，收笔。','撤销、清除可用，结束后无残影，画布解锁。')as r:
            nav(s,'undo');r['undo']=s.p.evaluate(INK)
            require(r['undo'].get('opaque')==0,'撤销后笔迹仍在')
            drag(s,f.locator(VIEW).nth(index).bounding_box(),(.03,.03),(.15,.09))
            r['again']=s.p.evaluate(INK)
            nav(s,'clear');nav(s,'pen');r['done']=s.p.evaluate(INK)
            require(r['again'].get('opaque',0)>45 and r['done']['hidden'] and not r['done']['inert'],'清除或退出批注有误')
    if s.p.evaluate('Boolean(document.fullscreenElement)'):s.p.evaluate('()=>document.exitFullscreen()')
    s.p.set_viewport_size(dict(width=1024,height=600))

def run(o):
    e=Evidence('lesson-touch',o.out,[LESSON])
    e.data['scope']='Linux Chromium，离线本机只读回环。手指模拟输入。比对主课件自身笔迹像素及模型视口画面，不以脚本直接设置姿态。'
    with LessonScreen(e,size=(1024,600),engine='Auto',url=URL)as s:
        for no,index in [(4,0),(5,1)]:annotation(s,no,index)
        e.record('examples/polarity.html/ink-session','无外部请求、脚本错误或丢失文件，离线打开整课样例。',dict(errors=s.errors,failed=s.failed,external=s.external,served=s.served),not(s.errors or s.failed or s.external)and 'examples/polarity.html'in s.served)
    e.save()
if __name__=='__main__':run(cmdline().parse_args())
