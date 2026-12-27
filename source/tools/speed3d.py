"""Local browser timing diagnostics only. Do not treat as teacher hardware data."""
from tools.screens import *
from time import perf_counter
import json,statistics
cases=['H2O','C6H6','C60','palmitic/stearic','stearic/oleic','oleic/linoleic','H2O/NH3','stearic/oleic']
tag=os.getenv('TAG','current')
out=Path('work/latencies');out.mkdir(exist_ok=True)
def visit(b,gpu):
 t=page(b,1366,768,force_webgl=gpu)
 t.set_default_timeout(75000);errors=[]
 t.on('pageerror',lambda e:errors.append(str(e)))
 t.add_init_script("""(()=>{
 let gl=WebGL2RenderingContext.prototype
 if(!gl)return
 for(const k of ['drawElements','drawArrays']){
 const raw=gl[k]
 gl[k]=function(...args){window.draw=(window.draw||0)+1;window.verts=(window.verts||0)+args[k==='drawElements'?1:2];return raw.apply(this,args)}
 }
})()""")
 rows=[]
 for i,key in enumerate(cases):
  path='lab/mol/'+key
  if i:t.evaluate('window.draw=window.verts=0')
  start=perf_counter();t.goto(url+'#'+path)
  t.wait_for_function('(k)=>document.querySelector("main")?.dataset.visual===k&&[...document.querySelectorAll(".viewport")].every(el=>el.dataset.engine)&&document.querySelector(".viewport")!==null',arg=path)
  ms=round(1e3*(perf_counter()-start))
  perf=t.evaluate("""async()=>{
    let times=[],initial=performance.now()
    const v=document.querySelector('.viewport')
    const s=document.querySelector('[data-act="mv:spin"]')
    await new Promise(r=>requestAnimationFrame(r))
    window.draw=window.verts=0;s.click()
    for(let i=0;i<16;i++)times.push(await new Promise(r=>requestAnimationFrame(r)))
    s.click()
    return {times,initial,engine:v.dataset.engine,draw:window.draw,vertices:window.verts}
   }""")
  items=perf.pop('times');deltas=[round(b-a,2)for a,b in zip(items,items[1:])]
  p=dict(model=key,ready=ms,median=statistics.median(deltas),max=max(deltas),deltas=deltas,**perf)
  print(p['engine'],key,ms,p['median'],p['max'],p['vertices'],flush=True)
  rows.append(p)
  (out/(tag+str(int(gpu))+'.json')).write_text(json.dumps(dict(platform='Linux Chromium + SwiftShader or software',browser=b.version,rows=rows,errors=errors),indent=1))
 t.close();assert not errors,errors
if __name__=='__main__':
 with sync_playwright()as p:
  for gpu in [True,False]:
   b=launch(p,gpu)
   try:visit(b,gpu)
   finally:b.close()
