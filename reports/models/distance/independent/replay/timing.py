"""Trace the first setup and distinguish detached controls, synthetic DOM click timing and visible trusted taps."""
from bulk import *
from retake import save
paths=[('mol/Cl2','mol/HCl','氯化氢'),('mol/H3PO4','mol/HCN','氰化氢'),('mol/Br2','mol/I2','碘分子'),('mol/H2Se','mol/H2Te','碲化氢'),('mol/H2Te','mol/HgCl2','氯化汞')]
def brief(row):
 h=row['history'];first=h[0];last=h[-1]
 step=[(v['dt'],v['title'],v['event']['receiver'],v['canvas'],v['event']['receiverNode']) for v in h if v['phase']=='capture' and v['event']['name']=='click']
 print(row['mode'],row['target'],row['ok'],step,'stable',last['title'],last['canvas'],last['projection'],last['measure']['cls'],flush=True)
def setup(t,base,target):
 t.g.evaluate("""async k=>{
  bulk.fire('model:'+k)
  await bulk.settled()
  if(audit.by('clearPick'))bulk.fire('clearPick')
  if(document.querySelector('#scene0').dataset.projection!=='orthographic')bulk.fire('mv:projection')
  if(!audit.by('mv:measure').classList.contains('chosen'))bulk.fire('mv:measure')
  await bulk.settled()
 }""",base.split('/')[1])
 t.g.evaluate("""k=>audit.by('model:'+k).scrollIntoView({behavior:'instant',block:'nearest',inline:'center'})""",target.split('/')[1])
 t.pause(50)
def start(t,target):t.g.evaluate("a=>listener.start('model:'+a)",target.split('/')[1])
def done(t,target,mode):
 h=t.g.evaluate("()=>listener.stop()")
 last=h[-1];ok=last['projection']=='orthographic' and 'chosen' in last['measure']['cls']
 return dict(target=target,mode=mode,history=h,ok=ok,errors=t.err.copy())
def run(t,native):
 t.g.emulate_media(reduced_motion='reduce');t.g.evaluate((P/'one-frame.js').read_text());t.g.evaluate((P/'trace.js').read_text())
 tag='taps' if native else 'dom';rows=[]
 for i,(prev,target,title) in enumerate(paths):
  found=False
  for j in range(2 if native else 7):
   setup(t,prev,target);start(t,target)
   if native:
    pos=t.g.evaluate("a=>listener.control('model:'+a)",target.split('/')[1])
    assert pos['hitNode']==pos['node'],pos
    t.g.touchscreen.tap(*pos['at'])
    # Wait for the actual model name and both controls reached by elementFromPoint.
    ready=t.g.evaluate("""async a=>{
     for(let i=0;i<36;i++){
      await new Promise(r=>requestAnimationFrame(r))
      let model=listener.control('model:'+a)
      let p=listener.control('mv:projection'),m=listener.control('mv:measure')
      if(audit.by('lib').textContent.trim().startsWith(model.text)&&p.node===p.hitNode&&m.node===m.hitNode){
       listener.take('new title and hit targets visible')
       return p.at
      }
     }
     listener.take('visibility timeout');return null
    }""",target.split('/')[1])
    if not ready:
     row=done(t,target,'visibility-timeout');brief(row);rows.append(row);break
    if j:t.pause(160)
    t.g.touchscreen.tap(*ready)
    control=t.g.evaluate("()=>listener.control('mv:measure')")
    assert control['hitNode']==control['node'];t.g.touchscreen.tap(*control['at'])
    t.g.evaluate("()=>bulk.settled()");t.pause(140)
    row=done(t,target,'visible+160ms' if j else 'first visible')
   else:
    t.g.evaluate("key=>bulk.setup(key)",target)
    row=done(t,target,'DOM one RAF')
   brief(row);rows.append(row)
   if not native and not row['ok']:found=True;break
  save(rows,RUN/(tag+'-timing.jsonl.gz'),t.meta)
  if not native and i>=1 and len([x for x in rows if not x['ok']])>=2:break
if __name__=='__main__':
 input_sha()
 with sync_playwright() as p:
  for native in [False,True]:
   t=Device(p,1180,674,touch=native)
   try:run(t,native)
   finally:t.close()
