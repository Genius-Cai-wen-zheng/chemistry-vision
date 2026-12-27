"""Repeat the first automatic-renderer process, keeping initial measurements separate."""
import os,time
from pathlib import Path
from screen import Screen,p95,CANVAS
from playwright.sync_api import sync_playwright
from renderer import CAPABILITY
from touch import WATER,MOTION,same,verify_events,start_clock,stop_clock
from evidence import DIST,Evidence,cmdline
from checks import require

def cgroup():
    out={}
    for rel in ['cpu.max','cpuset.cpus.effective','cpu.stat','cpu.pressure']:
        p=Path('/sys/fs/cgroup')/rel
        if p.is_file():out[rel]=p.read_text().strip()
    return out

def first_rotation(s,d):
    d['launchToContextMs']=round((time.perf_counter()-s.start)*1000,2)
    s.route(WATER);d.update(s.measure_offline())
    x,y,w,h=s.area()
    s.touch('Start',[(1,x,y)]);s.touch('Move',[(1,x+35,y+25)]);s.touch('End')
    v=s.view();d['launchToFirstRotationMs']=round((time.perf_counter()-s.start)*1000,2);d['firstRotation']=v
    require(v and v['pixels']>25 and v['meanRGB']>15 and not same(d['canvas'],v),'首次实际拖动未转动')
    require(d['environment']['online']is False and d['environment']['fonts']=='loaded','未离线或字体尚未就绪')
    require(d['canvas']['engine']==s.engine and d['canvas']['preference']=='auto','没有测试自动模式')
    s.tap('mv:reset');s.view();s.events(True);start_clock(s)
    s.touch('Start',[(1,x,y)])
    for i in range(1,18):s.touch('Move',[(1,x+5*i,y+2*i)])
    s.touch('End');stop_clock(s,d,'drag');s.settle(3)
    d['dragAction']='单指移动 17 次，每次右 5 下 2 CSS 像素'
    d['collisionAction']='demos/motion 第 1 种入射条件，timeline 的两列分别为浏览器帧回调时间戳 ms 和轨迹索引'
    d['eventToRafP95Ms']=p95(verify_events(s,d))
    s.tap('go:demos');s.wait_route('demos/balance');s.tap('demoNav:motion');s.wait_route(MOTION)
    s.tap('trajectory:0');s.settle(2)
    d['motionView']=s.view()
    s.tap('trajPlay');start_clock(s)
    d['timeline']=s.p.evaluate("""()=>new Promise(resolve=>{
      const start=performance.now(),samples=[];
      function read(t){const v=document.getElementById('trajAt');samples.push([t,Number(v.value)]);
        if(t-start>=1400||Number(v.value)===Number(v.max)){ resolve(samples);return }
        requestAnimationFrame(read)}
      requestAnimationFrame(read)
    })""")
    stop_clock(s,d,'playing')
    require(d['timeline'][-1][1]>d['timeline'][0][1] and d['playing']['n']>1,'播放头不前进')
    s.tap('trajReset');require(s.p.locator('#trajAt').input_value()=='0','复位失败')
    # The driver query must come after all timings. A WebGL context can itself add startup overhead.
    d['capability']=s.p.evaluate(CAPABILITY)
    d['gpuDeviceFiles']=sorted(f.name for f in Path('/dev/dri').glob('renderD*'))
    d['cpuAffinity']=sorted(os.sched_getaffinity(0))
    d['network']=dict(localFiles=s.served,failed=s.failed,external=s.external,errors=s.errors)
    require(not(s.errors or s.failed or s.external),'离线资源异常')
def firefox(e):
    d={'issues':[]}
    wait="()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))"
    with sync_playwright()as pw:
        begin=time.perf_counter();b=pw.firefox.launch(headless=True)
        d['browser']='Firefox '+b.version
        try:
            c=b.new_context(viewport=dict(width=1366,height=768),locale='zh-CN',offline=True)
            p=c.new_page();p.on('pageerror',lambda err:d['issues'].append(str(err)[:240]))
            p.on('request',lambda r:d['issues'].append('外网请求 '+r.url[:120])if r.url.startswith(('http:','https:'))else None)
            p.goto((DIST/'index.html').as_uri()+'#'+WATER,wait_until='domcontentloaded',timeout=55000)
            p.wait_for_selector('main[data-visual="lab/mol/H2O"]');p.evaluate(wait)
            d.update(p.evaluate("()=>({online:navigator.onLine,protocol:location.protocol,fonts:document.fonts.status})"))
            d['initial']=p.evaluate(CANVAS,'.viewport canvas:first-child');d['coldToModelMs']=round(1000*(time.perf_counter()-begin),2)
            require(not d['online'] and d['protocol']=='file:'and d['initial']['pixels']>200,'本地离线启动失败')
            p.locator('[data-act="mv:plus"]').first.click();p.evaluate(wait)
            d['zoom']=p.evaluate(CANVAS,'.viewport canvas:first-child');d['coldToZoomMs']=round(1000*(time.perf_counter()-begin),2)
            require(d['zoom']['pixels']>1.1*d['initial']['pixels'],'按钮放大未生效')
            d['capability']=p.evaluate(CAPABILITY)
        except Exception as err:d['issues'].append(str(err)[:440])
        finally:b.close()
    e.record('file/lab/mol/H2O','Firefox 直接断网打开文件并点按放大',d,not d['issues'])
    if 'coldToModelMs'in d:
        e.record('file/model-ready','Firefox 新进程开始至画布可见参考值 ≤ 5000 ms。未测物理触控。',dict(valueMs=d['coldToModelMs'],targetMs=5000),d['coldToModelMs']<=5000,'P2')
    print('Firefox',d.get('coldToModelMs'),d.get('coldToZoomMs'),d['issues'],flush=True)
def run(o):
    e=Evidence('cold-recheck',o.out,[DIST/f for f in ['app.js','app.css','index.html']])
    e.data['scope']='另开三个 Chromium 进程，默认自动选择，最后另以 Firefox 打开本地文件。每次到水第一次确实变姿态为止，随后按原拖动路径操作，连续观察第 1 条碰撞轨迹 1.4 秒。浏览器缓存隔离，允许系统文件缓存。不替代第一轮，亦不替代真实触控、外拍或教室硬件实测。'
    for i in range(1,4):
        d=dict(cgroupBegin=cgroup(),loadAvgBefore=os.getloadavg())
        code='repeat-'+str(i)
        try:
            with Screen(e,'Auto')as s:first_rotation(s,d)
        except Exception as err:d['error']=str(err)[:440]
        d['cgroupEnd']=cgroup()
        e.record(code+'/lab/mol/H2O','新进程离线首次旋转、拖动、播放与复位均可完成',d,'error'not in d)
        for k,x,lim in [('firstRotation',d.get('launchToFirstRotationMs'),5000),('dragP95',d.get('drag',{}).get('p95Ms'),33.3),('motionP95',d.get('playing',{}).get('p95Ms'),33.3)]:
            if x is None:continue
            e.record(code+'/'+k,'Linux 补测参考目标 ≤ '+str(lim)+' ms',dict(valueMs=x,targetMs=lim),x<=lim,'P2')
        print(code,d.get('launchToFirstRotationMs'),d.get('drag',{}).get('p95Ms'),d.get('playing',{}).get('p95Ms'),d.get('error'),flush=True)
    firefox(e)
    rows=e.save(strict=False)
    if any(c['severity']!='P2'for c in rows):raise SystemExit(1)
if __name__=='__main__':run(cmdline().parse_args())
