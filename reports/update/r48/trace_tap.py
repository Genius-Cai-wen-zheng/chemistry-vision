"""Capture only. The original uninstrumented presentation run is retained separately."""
from mesh_gui import Trial,run,Path,sys,sha,local_text,read
from export import save,need
class Trace(Trial):
 def run(self,url,model,ppt,glb,withTouch):
  p=self.p
  self.env['traceScript']=sha(Path(__file__))
  p.add_init_script("""(()=>{
    let log=[];window.__readObserved=()=>log.slice();
    for(let k of ['pointerdown','pointerup','pointercancel','touchstart','touchend','touchcancel','click','focusin','close']){
     addEventListener(k,e=>{
      let t=e.target,b=t?.closest?.('[data-act]'),f=e.changedTouches?.[0]||e;
      log.push({event:k,ms:performance.now(),trusted:e.isTrusted,target:t?.tagName,act:b?.dataset.act||'',x:f.clientX,y:f.clientY,modal:!!document.querySelector('#modal[open]'),visual:document.querySelector('main')?.dataset.visual});
     },{capture:true,passive:true})
    }
  })()""")
  p.goto(url,wait_until='load');p.wait_for_selector('main[data-visual]')
  self.env['offline']=p.evaluate('!navigator.onLine')
  def observe(x):
   return x.evaluate("""e=>{let target=e.closest("[data-act]")||e,r=target.getBoundingClientRect(),t=document.elementFromPoint(r.x+r.width/2,r.y+r.height/2);return {ms:performance.now(),text:e.innerText,act:target.dataset.act,rect:[r.x,r.y,r.width,r.height],actual:t.closest('[data-act]')?.dataset.act,hit:t===target||target.contains(t),touch:getComputedStyle(target).touchAction,visible:document.visibilityState,modal:!!document.querySelector('#modal[open]')}}""")
  menu=self.act('fileInfo');pre=observe(menu);self.tap('fileInfo')
  name=p.get_by_text('查看网格',exact=True).first
  try:name.wait_for(state='visible',timeout=18000)
  except Exception as exc:self.env['waitError']=local_text(exc)
  more=observe(name)if name.count() and name.is_visible()else None
  ev=p.evaluate('()=>window.__readObserved()')
  a=dict(before=pre,after=more,events=ev);self.record('fileInfo','加载后单次触屏点保存与取材。','目标中心命中、收到真实触点和 click，显示查看网格按钮。',a,pre['hit']and more and more['hit'] and all(any(e['trusted']and e['act']=='fileInfo' and e['event']==x for e in ev)for x in ('pointerdown','pointerup','click')),'P1',True)
  if not more:return
  name.tap();self.c.wait_for(state='visible')
  a=self.state();a['events']=p.evaluate('()=>window.__readObserved()')[len(ev):]
  self.record('meshShow','在窗口点按查看网格。','确认单次有效点击，画布处于甲烷 100% 网格模式。',a,a['id']=='lab/mol/CH4'and a['mesh']=='grid'and a['scale']=='100%'and a['paintedSamples']>200 and any(e['trusted']and e['act']==more['act']and e['event']=='click'for e in a['events']),'P1',True)
if __name__=='__main__':
 for v in sys.argv[5:]:
  w,h=map(int,v.split('x'));run(*(Path(s)for s in sys.argv[1:5]),'trace-'+v,'firefox',[w,h],Trace)
