"""Run the packaged Linux helper plus Chromium over real loopback, with no file fulfillment."""
import os,shutil,tempfile,time
from pathlib import Path
from playwright.sync_api import sync_playwright
from launchers import serve
from screen import CANVAS
from renderer import CAPABILITY
from evidence import DIST,HOST,Evidence,cmdline
from checks import require

FRAMES="()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))"
def execute(pw,e,d,entry,folder,trial):
    flags=['--no-sandbox','--disable-dev-shm-usage','--disable-background-networking','--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1']
    exe=os.getenv('CHROMIUM')or shutil.which('chromium')
    start=time.perf_counter()
    elapsed=lambda:round((time.perf_counter()-start)*1000,2)
    with serve(folder,'lab',d)as base:
        require(d['route']=='/#lab','实发授课地址不同')
        b=pw.chromium.launch(executable_path=exe,headless=True,args=flags)
        try:
            e.data.update(browser=b.version,flags=flags)
            c=b.new_context(has_touch=True,viewport=dict(width=1366,height=768),locale='zh-CN',service_workers='block')
            def permit(r):
                u=r.request.url
                if u.startswith(base+'/'):
                    d['requests'].append(u[len(base):].split('?')[0]);r.continue_()
                else:d['issues'].append('外网请求 '+u[:100]);r.abort()
            c.route('**/*',permit)
            p=c.new_page();p.on('pageerror',lambda err:d['issues'].append(str(err)[:260]))
            p.on('requestfailed',lambda r:d['issues'].append(r.failure)if r.failure!='net::ERR_ABORTED'else None)
            cdp=c.new_cdp_session(p)
            d['toContextMs']=elapsed()
            p.goto(base+entry,wait_until='domcontentloaded',timeout=60000)
            p.wait_for_selector('main[data-visual] .viewport canvas:first-child')
            d['toSelectorMs']=elapsed()
            p.evaluate(FRAMES)
            d['environment']=p.evaluate("""()=>({id:document.querySelector('main').dataset.visual,local:document.body.dataset.local,online:navigator.onLine,
                fonts:document.fonts.status,viewport:[innerWidth,innerHeight],dpr:devicePixelRatio})""")
            d['initial']=p.evaluate(CANVAS,'.viewport canvas:first-child')
            d['toModelMs']=elapsed()
            v=p.locator('.viewport canvas:first-child').first.bounding_box();x=v['x']+v['width']/2;y=v['y']+v['height']/2
            for act,pts in [('touchStart',[dict(x=x,y=y,id=1)]),('touchMove',[dict(x=x+35,y=y+25,id=1)]),('touchEnd',[])]:
                cdp.send('Input.dispatchTouchEvent',dict(type=act,touchPoints=pts))
            p.evaluate(FRAMES)
            d['rotated']=p.evaluate(CANVAS,'.viewport canvas:first-child');d['toRotationMs']=elapsed()
            d['performance']=p.evaluate("""()=>[...performance.getEntriesByType('navigation'),...performance.getEntriesByType('resource')].map(e=>({
                 path:new URL(e.name).pathname,start:e.startTime,transfer:e.transferSize,responseEnd:e.responseEnd,duration:e.duration,
                 loaded:e.domContentLoadedEventEnd,onload:e.loadEventEnd}))""")
            d['capability']=p.evaluate(CAPABILITY)
            require(d['initial']['hash']!=d['rotated']['hash']and min(d[v]['pixels']for v in ['initial','rotated'])>25,'画布未转动')
            require(d['environment']['local']=='chemview','未通过正式服务打开')
            require(d['environment']['id']==('lab/mol/CH3CH2OH'if entry=='/#lab'else'lab/mol/H2O'),'实际初始模型错误')
            p.locator('[data-act="mv:reset"]').first.tap();p.evaluate(FRAMES)
            d['reset']=p.evaluate(CANVAS,'.viewport canvas:first-child')
            require(d['reset']['hash']==d['initial']['hash'],'未复位')
            shot=e.out/e.name/f'{trial}.png';p.screenshot(path=shot)
            return e.name+'/'+shot.name
        finally:b.close()
def run(o):
    e=Evidence('service-speed',o.out,[HOST,DIST/'app.js',DIST/'app.css',DIST/'index.html'])
    e.data['scope']='Linux 正式程序 serve --lab 与新 Chromium 进程，允许真实回环访问，拒绝页面其他请求。系统没有断开网络，浏览器可显示在线。第 1 次用实际启动地址，第 2 次指定水，可与合成断网传输对照。计时从启动服务前至画布首次真实拖旋。并发宿主，未使用学校设备。'
    (e.out/e.name).mkdir(exist_ok=True)
    with sync_playwright()as pw:
        for i,entry in enumerate(['/#lab','/#lab/mol/H2O'],1):
            d=dict(url=entry,loadAvg=os.getloadavg(),issues=[],requests=[]);shot=None
            with tempfile.TemporaryDirectory(dir=e.out)as tmp:
                folder=Path(tmp)
                for k in ('data','examples','books','pages','previews'):(folder/k).symlink_to(DIST/k,target_is_directory=True)
                for k in ('app.css','app.js','index.html'):shutil.copyfile(DIST/k,folder/k)
                for k in ('个人资料','教案','课件','题库'):(folder/k).mkdir()
                try:shot=execute(pw,e,d,entry,folder,i)
                except Exception as err:d['issues'].append(str(err)[:350])
            e.record('serve'+entry,'正式 Linux 服务初始模型可见、可拖旋和复位，无外部页面请求',d,not d['issues'],'P0',evidence=shot)
            if 'toRotationMs'in d:
                t=d['toRotationMs']
                e.record('serve'+entry+'/elapsed','从本机程序启动到第一次拖动生效参考目标 ≤ 5000 ms',dict(valueMs=t,targetMs=5000),t<=5000,'P2')
            print(entry,d.get('toRotationMs'),d['issues'],flush=True)
    failures=e.save(strict=False)
    if any(x['severity']!='P2'for x in failures):raise SystemExit(1)
if __name__=='__main__':run(cmdline().parse_args())
