"""Measure real loopback rAF intervals and active animation in local browsers.

This is diagnostic browser instrumentation. It cannot measure panel refresh,
system touch latency, or replace a teacher's field trial. No scripts or assets
are supplied by this test. Use a fresh browser for every trial and record the
blank, static and playing distributions separately, including slow frames.
"""
import argparse
import hashlib
import json
import math
import os
import platform
import statistics
import time
from pathlib import Path
from urllib.parse import urlparse

from tools.screens import launch, page, sync_playwright, url

def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def usage():
    f=Path('/sys/fs/cgroup/cpu.stat')
    return dict(cgroup=dict(line.split() for line in f.read_text().splitlines()) if f.is_file() else None,
                load=os.getloadavg() if hasattr(os,'getloadavg') else None, unix=time.time())

def percentile(s,p):
    return sorted(s)[math.ceil(len(s)*p)-1]

def series(t,duration):
    info=t.evaluate("""ms=>new Promise(done=>{
      let prev, first
      const samples=[], stalls=[]
      const field=document.getElementById('trajAt')
      const canvas=document.querySelector('.viewport canvas')
      let live
      const perf=typeof PerformanceObserver==='function'?PerformanceObserver.supportedEntryTypes:[]
      if(perf.includes('long-animation-frame')){
        live=new PerformanceObserver(l=>{
          for(const event of l.getEntries()){
            stalls.push({
              at:event.startTime,total:event.duration,block:event.blockingDuration,
              rendering:event.renderStart?event.startTime+event.duration-event.renderStart:null,
              layout:event.styleAndLayoutStart?event.startTime+event.duration-event.styleAndLayoutStart:null,
              scripts:event.scripts.map(s=>({invoker:s.invoker,fn:s.sourceFunctionName,time:s.duration,layout:s.forcedStyleAndLayoutDuration}))
            })
          }
        })
        live.observe({type:'long-animation-frame',buffered:false})
      }
      function poll(now){
        if(first===undefined)first=now
        samples.push([now,performance.now(),field?+field.value:null,canvas?.width,canvas?.height])
        if(now-first<ms||samples.length<4){requestAnimationFrame(poll);return}
        live?.disconnect()
        done({samples,stalls,ceiling:field?Number(field.max):null})
      }
      requestAnimationFrame(poll)
    })""",duration)
    series=info['samples']
    spans=[round(b[0]-a[0],2) for a,b in zip(series,series[1:])]
    assert len(spans)>1 and min(spans)>0
    info['intervals']=dict(count=len(spans),p50=round(statistics.median(spans),2),p95=percentile(spans,.95),
        maximum=max(spans),elapsed=round(sum(spans),2),meanFPS=round(1000*len(spans)/sum(spans),2),
        above33ms=sum(dt>33.3 for dt in spans),atLeast50ms=sum(dt>=50 for dt in spans))
    if series[0][2]!=None:
        info['steps']=[series[0][2],series[-1][2]]
    return info

def record(pc,engine,width,height,duration,index,dpr=1):
    errors=[];external=[];requests=[]
    info=dict(requested=engine,viewport=[width,height],run=index,utc=time.strftime('%F %T UTC',time.gmtime()),
              start=usage(),external=external,errors=errors,requests=requests,metrics={})
    def mark():
        return int((time.monotonic()-started)*1000)
    started=time.monotonic()
    b=pc.firefox.launch()if engine=='firefox'else launch(pc,engine!='software')
    info['browser']=b.version
    try:
        t=page(b,width,height,force_webgl=engine=='webgl',dpr=dpr)
        t.set_default_timeout(45000)
        t.on('pageerror',lambda e:errors.append(str(e)))
        def local(r):
            if not r.request.url.startswith(url):
                external.append(urlparse(r.request.url).netloc)
                return r.abort()
            requests.append(urlparse(r.request.url).path)
            r.continue_()
        t.context.route('**/*',local)
        info['contextMs']=mark()
        t.goto(url+'#lab/mol/H2O',wait_until='domcontentloaded')
        info['domMs']=mark()
        t.wait_for_function("()=>document.querySelector('#scene0 canvas')?.width>100")
        info['bufferMs']=mark()
        info['engine']=t.locator('#scene0').get_attribute('data-engine')
        info['pipeline']=t.locator('#scene0').get_attribute('data-pipeline')
        info['dpr']=t.evaluate('devicePixelRatio')
        assert abs(info['dpr']-dpr)<.01,info['dpr']
        info['backingScalePx']=[round(v*info['dpr'])for v in (width,height)]
        info['screenCalibration']='Browser viewport and DPR only'
        if engine=='webgl': assert info['engine']=='WebGL'
        if engine=='software': assert info['pipeline']=='raycast-zbuffer'
        info['softwareWebGL']=t.evaluate("""()=>{const g=document.querySelector('#scene0 canvas').getContext('webgl2')
          if(!g)return null
          const e=g.getExtension('WEBGL_debug_renderer_info')
          if(!e)return null
          return /SwiftShader|llvmpipe|softpipe|Software Rasterizer|WARP|Basic Render Driver/i.test(g.getParameter(e.UNMASKED_RENDERER_WEBGL))}""")
        info['assets']=t.evaluate('''()=>performance.getEntriesByType('resource').map(r=>[new URL(r.name).pathname,r.transferSize,r.duration])''')
        assert not errors and not external
        tap=lambda m:t.locator('[data-act="'+m+'"]:visible').first.tap()
        stats=info['metrics']
        def capture(key,ms):
            s=stats[key]=series(t,ms)
            print(engine,width,index,key,s['intervals'],s.get('steps',''),flush=True)
            return s
        capture('model-static',1200)
        def read():
            return hashlib.sha256(t.locator('#scene0 canvas').first.evaluate("e=>e.toDataURL()").encode()).digest()
        first=read()
        tap('mv:spin')
        capture('model-spin',duration)
        tap('mv:spin')
        t.wait_for_timeout(230)
        assert read()!=first
        tap('mv:reset')
        t.wait_for_timeout(400)
        assert read()==first
        t.goto(url+'#demos/motion')
        t.wait_for_selector('.trajectory[data-engine] canvas')
        tap('trajectory:0')
        t.wait_for_timeout(300)
        hold=capture('collision-static',1200)
        assert hold['steps']==[0,0]
        tap('trajPlay')
        live=capture('collision-active',duration)
        assert live['steps'][0]<live['steps'][1]<live['ceiling'],live['steps']
        tap('trajPlay')
        hold=capture('collision-paused',1200)
        assert hold['steps'][0]==hold['steps'][1]>0,hold['steps']
        tap('trajPlay')
        resumed=capture('collision-resumed',duration)
        assert resumed['steps'][1]>hold['steps'][1],resumed['steps']
        tap('trajReset')
        assert t.locator('#trajAt').input_value()=='0'
        t.goto('about:blank')
        capture('empty',1200)
        assert not external and not errors
        info['stop']=usage()
        info['performanceTarget33_3']={k:v['intervals']['p95']<=33.3 for k,v in stats.items()}
    finally:
        b.close()
    return info

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--trials',type=int,default=1)
    p.add_argument('--duration',type=int,default=2200)
    p.add_argument('--dpr',type=float,default=1,help='Emulated CSS to device pixel scale, independent of actual hardware')
    p.add_argument('--sizes',nargs='+',default=['1366x768'])
    p.add_argument('--engines',nargs='+',choices=['firefox','auto','webgl','software'],default=['auto'])
    p.add_argument('--out',type=Path,default=Path('work/playback.json'))
    opt=p.parse_args()
    assert .75<=opt.dpr<=3
    assert 1<=opt.trials<=12 and 1200<=opt.duration<=3200
    assert urlparse(url).hostname in ['localhost','127.0.0.1','::1'] and url.endswith('/')
    data=dict(app=sha('dist/app.js'),style=sha('dist/app.css'),
              cpuAffinity=sorted(os.sched_getaffinity(0)) if hasattr(os,'sched_getaffinity') else None,
              system=platform.system(),kernel=platform.release(),trials=[])
    opt.out.parent.mkdir(exist_ok=True,parents=True)
    with sync_playwright()as pc:
        for n in range(opt.trials):
            for size in opt.sizes:
                w,h=map(int,size.split('x'))
                for engine in opt.engines:
                    data['trials'].append(record(pc,engine,w,h,opt.duration,n+1,opt.dpr))
                    opt.out.write_text(json.dumps(data,indent=1)+'\n')
if __name__=='__main__':
    main()
