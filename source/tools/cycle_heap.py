"""Longer browser-only retention probe for the real classroom player.

Uses actual toolbar taps. Holds one detached water canvas as a negative control
in an isolated run, then drops it to check the weak-reference instrument.
Browser heap counters exclude GPU memory, most media buffers and OS usage.
"""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import statistics
import time
import traceback
from urllib.parse import urlparse
from tools.screens import launch, page, sync_playwright, url


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


INIT = """()=>{
  const tracked=[];
  // No action handler, event override, timer or change to scene rendering.
  window.retentionCheck={
    keep:null,
    remember(el, tag, intentional){
      if(intentional)this.keep=el
      tracked.push({tag,item:new WeakRef(el)})
    },
    reap(){
      const lingering=[],alive=[];
      for(const pair of tracked){
        const node=pair.item.deref()
        if(node){
          lingering.push([pair.tag,node.isConnected])
          alive.push(pair)
        }
      }
      const seen=tracked.length
      tracked.length=0
      tracked.push(...alive)
      return {seen,lingering,active:document.querySelectorAll('canvas').length}
    }
  }
}"""
FRAMES = """n=>new Promise(resolve=>{
  const next=()=>n--?requestAnimationFrame(next):resolve(performance.now())
  next()
})"""


def run(api, opt, mode):
    out = opt.out / mode
    out.mkdir(parents=True, exist_ok=False)
    control = mode == 'control'
    cycles = 1 if control else opt.cycles
    errors=[]
    outside=[]
    samples=[]
    attempts=[]
    result=dict(utc=time.strftime('%Y-%m-%d %H:%M:%S UTC',time.gmtime()),
                files={p:sha(p) for p in ['dist/app.css','dist/app.js','dist/index.html','tools/cycle_heap.py']},
                mode=mode,cycles=cycles,viewport=[1366,768],pauses=[],samples=samples,turns=attempts,
                errors=errors,external=outside,complete=False,scope='Chromium CDP, in-process JS only')
    result_file=out/'evidence.json'
    def save():
        result_file.write_text(json.dumps(result,ensure_ascii=False,indent=1)+'\n')
    def allowed(r):
        if r.request.url.startswith(url):
            return r.continue_()
        outside.append(urlparse(r.request.url).netloc)
        r.abort()
    browser=launch(api,mode!='software')
    result['browser']=browser.version
    try:
        t=page(browser,1366,768)
        t.set_default_timeout(45000)
        t.on('pageerror',lambda e:errors.append(str(e)))
        t.context.route('**/*',allowed)
        dev=t.context.new_cdp_session(t)
        dev.send('Performance.enable')
        t.goto(url+'#lab/mol/H2O',wait_until='domcontentloaded')
        t.evaluate(INIT)
        def wait(fn):
            h=t.wait_for_function(fn,timeout=30000)
            h.dispose()
        def button(name):
            return t.locator('[data-act="'+name+'"]:visible').first
        def tap(name):
            button(name).tap()
        def ticks(n=2):
            t.evaluate(FRAMES,n)
        def read(canvas='#scene0 canvas'):
            return hashlib.sha256(t.locator(canvas).first.evaluate("e=>e.toDataURL()").encode()).hexdigest()
        def water():
            wait("""()=>document.querySelector('main')?.dataset.visual==='lab/mol/H2O'&&document.querySelector('#scene0 canvas')?.width>100&&
              document.querySelectorAll('.viewport').length===1&&!document.querySelector('#trajAt')""")
            ticks(4)
            return read()
        def remember(selector,tag,hold=False):
            t.locator(selector).first.evaluate('(el,i)=>retentionCheck.remember(el,i.tag,i.hold)',dict(tag=tag,hold=hold))
        def metrics():
            fields={q['name']:q['value']for q in dev.send('Performance.getMetrics')['metrics']}
            info={k:fields[k]for k in ['JSHeapUsedSize','JSHeapTotalSize','Documents','Nodes','JSEventListeners']}
            info['renderer']=dev.send('Runtime.getHeapUsage')
            return info
        def sample(index):
            before=metrics()
            for _ in range(2):
                dev.send('HeapProfiler.collectGarbage')
                ticks(3)
            after=metrics()
            refs=t.evaluate('retentionCheck.reap()')
            row=dict(n=index,before=before,after=after,weak=refs)
            samples.append(row)
            print(mode,index,after['JSHeapUsedSize'],after['Nodes'],after['JSEventListeners'],len(refs['lingering']),flush=True)
            save()
            return row
        initial=water()
        result['water']=initial
        result['pipeline']=t.locator('#scene0').get_attribute('data-pipeline')
        if mode=='software':
            assert result['pipeline']=='raycast-zbuffer', result['pipeline']
        else:
            assert result['pipeline'] in ('webgl-mesh','raycast-zbuffer')
        sample(0)
        step=lambda:int(t.locator('#trajAt').input_value())
        for j in range(1,cycles+1):
            if opt.pause_file and opt.pause_file.exists():
                before=time.time()
                while opt.pause_file.exists():
                    t.wait_for_timeout(1500)
                result['pauses'].append([j,before,time.time()])
            row=dict(n=j,experiment=(j-1)%5)
            attempts.append(row)
            remember('#scene0 canvas',f'water-{j}',control)
            tap('mv:spin')
            ticks(4)
            tap('go:demos')
            tap('demoNav:motion')
            tap('trajectory:'+str(row['experiment']))
            wait("()=>!!document.querySelector('.trajectory[data-engine] canvas')")
            ticks(4)
            assert step()==0 and button('trajPlay').inner_text().strip()=='播放'
            row['scene']=read('.trajectory canvas')
            remember('.trajectory canvas',f'motion-{j}')
            tap('trajPlay')
            wait("()=>Number(document.querySelector('#trajAt').value)>0")
            ticks(4)
            tap('trajPlay')
            row['pause']=step()
            ticks(4)
            assert step()==row['pause']>0 and button('trajPlay').inner_text().strip()=='播放'
            tap('trajPlay')
            wait("()=>Number(document.querySelector('#trajAt').value)>"+str(row['pause']))
            row['resume']=step()
            tap('trajReset')
            ticks(3)
            assert step()==0 and read('.trajectory canvas')==row['scene']
            tap('trajPlay')
            ticks(2)
            tap('go:lab')
            wait("()=>document.querySelector('main')?.dataset.visual==='lab/mol/CH3CH2OH' && document.querySelector('#scene0 canvas')?.width>100")
            remember('#scene0 canvas',f'ethanol-{j}')
            tap('model:H2O')
            row['water']=water()
            assert row['water']==initial
            ticks(2)
            assert read()==initial and not outside and not errors
            if j%5==0 or j==cycles:
                final=sample(j)
        if control:
            held=final['weak']['lingering']
            assert ['water-1',False]in held,held
            t.evaluate('retentionCheck.keep=null')
            dropped=sample('released')
            assert ['water-1',False] not in dropped['weak']['lingering']
            result['controlDetected']=True
        else:
            points=[r['after']['JSHeapUsedSize']for r in samples]
            tail=points[len(points)//2:]
            n=len(tail)
            average=statistics.mean(tail)
            xbar=(n-1)/2
            slope=sum((i-xbar)*(v-average)for i,v in enumerate(tail))/sum((i-xbar)**2 for i in range(n))
            refs=[pair for r in samples for pair in r['weak']['lingering']]
            final=sample('final')
            result['observed']=dict(tailIncreasing=all(b>a for a,b in zip(tail,tail[1:])),
                probes=len(samples)-1,tracked=cycles*3,tailMin=min(tail),tailMax=max(tail),
                tailSlopeBytesPerCycle=round(slope/5,2),
                lingeringByScene=dict(Counter(entry[0].split('-')[0]for entry in refs)),
                finalDetached=len(final['weak']['lingering']))
        result['complete']=True
        save()
    except Exception:
        result['failure']=traceback.format_exc()
        save()
        t.screenshot(path=out/'failure.png')
        raise
    finally:
        browser.close()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--cycles',type=int,default=100)
    p.add_argument('--pause-file',type=Path)
    p.add_argument('--modes',nargs='+',default=['control','auto','software'],choices=['control','auto','software'])
    opt=p.parse_args()
    assert opt.cycles>=10 and opt.cycles%5==0 and __debug__
    assert urlparse(url).hostname in ('localhost','127.0.0.1','::1')and url.endswith('/')
    with sync_playwright()as api:
        for mode in opt.modes:
            run(api,opt,mode)


if __name__=='__main__':main()
