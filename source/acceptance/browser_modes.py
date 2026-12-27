"""Cold desktop Chromium with its own rendering defaults and with --disable-gpu only.
Separate from SwiftShader forcing, WebGL blocking and stored UI preferences."""
import os,shutil,time,re
from urllib.parse import unquote,urlsplit
from playwright.sync_api import sync_playwright
from evidence import DIST,SRC,Evidence,cmdline,sha
from checks import require
from screen import CANVAS
from renderer import CAPABILITY

DRIVER=re.compile(r'SwiftShader|llvmpipe|softpipe|Basic Render Driver|Software Rasterizer|Windows Advanced Rasterization Platform|\bWARP\b',re.I)
def sample(p):
    p.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))')
    v=p.evaluate(CANVAS,'.viewport canvas:first-child')
    require(v and v['pixels']>500,'没有足够的画面内容')
    return v
def run(o):
    e=Evidence('browser-modes',o.out,[DIST/'app.js',DIST/'index.html',DIST/'app.css',SRC/'render3d.js',DIST/'data/models.json'])
    folder=e.out/e.name;folder.mkdir(exist_ok=True)
    url='http://127.0.0.1:3547/'
    e.data['scope']='Linux Chromium 新进程分别保留浏览器默认设置和传入 --disable-gpu。两个配置都不修改本地偏好，不显式指定 ANGLE 后端。使用真实返回的能力信息，无法据此证明 Windows 触控设备的行为。'
    chrome=os.getenv('CHROMIUM') or shutil.which('chromium')or shutil.which('google-chrome')
    with sync_playwright()as pw:
        for name,extra in [('default',[]),('disabled',['--disable-gpu'])]:
            flags=['--no-sandbox','--disable-dev-shm-usage','--disable-background-networking',*extra]
            record=dict(requestedFlags=flags,inputs={},loadsFailed=[],network=[],errors=[])
            begin=time.perf_counter();b=pw.chromium.launch(executable_path=chrome,headless=True,args=flags)
            e.data['browser']=b.version
            image=None
            try:
                ctx=b.new_context(viewport=dict(width=1366,height=768),has_touch=True,locale='zh-CN',offline=True,service_workers='block')
                def route(r):
                    file=(DIST/unquote(urlsplit(r.request.url).path).lstrip('/')).resolve()
                    if not file.is_relative_to(DIST) or not file.is_file():r.abort();return
                    record['inputs'][str(file.relative_to(DIST))]=sha(file)
                    r.fulfill(path=file)
                ctx.route(url+'**',route)
                p=ctx.new_page()
                p.on('pageerror',lambda err:record['errors'].append(str(err)[:220]))
                p.on('request',lambda r:record['network'].append(r.url[:160])if r.url.startswith(('http:','https:'))and not r.url.startswith(url)else None)
                p.on('requestfailed',lambda r:record['loadsFailed'].append([r.url[:120],r.failure]) if r.failure!='net::ERR_ABORTED'else None)
                c=ctx.new_cdp_session(p)
                c.send('Network.enable')
                c.send('Network.emulateNetworkConditions',dict(offline=True,latency=0,downloadThroughput=-1,uploadThroughput=-1))
                p.goto(url+'index.html#lab/mol/H2O',wait_until='domcontentloaded',timeout=60000)
                p.wait_for_selector('main[data-visual="lab/mol/H2O"] .viewport canvas:first-child')
                first=record['initial']=sample(p)
                bnd=p.locator('.viewport canvas:first-child').first.bounding_box()
                x,y=bnd['x']+bnd['width']*.5,bnd['y']+bnd['height']*.5
                for kind,dx in [('touchStart',0),('touchMove',32),('touchMove',61),('touchEnd',0)]:
                    c.send('Input.dispatchTouchEvent',{'type':kind,'touchPoints':[dict(x=x+dx,y=y+dx*.6,id=1)]if kind!='touchEnd'else[]})
                new=record['dragged']=sample(p)
                record['launchThroughRotationMs']=round(1000*(time.perf_counter()-begin),2)
                require(first['hash']!=new['hash'],'没有旋转')
                record['environment']=p.evaluate("()=>({online:navigator.onLine,savedMode:localStorage.getItem('chem1:renderer3D'),dpr:devicePixelRatio,fonts:document.fonts.status,viewport:[innerWidth,innerHeight]})")
                require(not record['environment']['online']and record['environment']['savedMode']is None and first['preference']=='auto','启动时不是离线自动状态')
                caps=record['capability']=p.evaluate(CAPABILITY)
                software=bool(DRIVER.search(caps.get('driver')or''))
                record['recognizedSoftware']=software
                if not caps['available'] or software or name=='disabled':
                    require(first['engine']=='Canvas'and first['pipeline']=='raycast-zbuffer','应由软件三维绘制')
                else:
                    # The browser may reject a low-performance context even
                    # when a diagnostic context can be created.
                    approved=record['fastContext']=p.evaluate("()=>!!document.createElement('canvas').getContext('webgl2',{failIfMajorPerformanceCaveat:true})")
                    require(first['engine']==('WebGL'if approved else'Canvas'),'浏览器报告与后端不同')
                p.locator('[data-act="mv:reset"]').first.tap()
                restored=record['reset']=sample(p)
                require(first['hash']==restored['hash'],'复位与初始画面不同')
                p.locator('[data-act="sources"]').first.tap()
                record['popup']=p.locator('#modal[open]').inner_text()
                require('自动'in record['popup'] and ('三维光线求交' if first['engine']=='Canvas' else '三维网格')in record['popup'],'设置中未说明实际路径')
                img=folder/(name+'.png');p.screenshot(path=img);image=str(img.relative_to(e.out))
                require(not any(record[k]for k in ('errors','loadsFailed','network')),'加载或联网异常')
                ok=True
            except Exception as err:ok=False;record['error']=str(err)[:430]
            finally:b.close()
            e.record('browser/'+name,'新配置离线打开水模型，自动选择合适的三维后端，能触拖、复位和查阅说明。',record,ok,'P0',
                     '启动带 '+str(extra)+' 的独立 Chromium，保持初始默认设置，触拖 #lab/mol/H2O，再复位并点模型来源。',image)
    e.save()
if __name__=='__main__':run(cmdline().parse_args())
