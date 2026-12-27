"""A single CCl4 gesture and reset. Preserve event ordering without interpreting it as system lag."""
from mesh_gui import run,Path,sys,read,sha
from mesh_touch import TouchTrial
class Reset(TouchTrial):
 def run(self,url,model,ppt,glb,withTouch):
  p=self.p;self.env['resetScript']=sha(Path(__file__));self.env['gestureScript']=sha(Path(__file__).with_name('mesh_touch.py'))
  p.goto(url);p.wait_for_selector('main[data-visual]');self.env['offline']=p.evaluate('!navigator.onLine')
  self.tap('fileInfo');self.tap('meshFile');self.choose(ppt);self.tap('meshRow:6')
  a=self.state();c=self.c.bounding_box();x=c['x']+c['width']/2;y=c['y']+c['height']/2
  self.event('Start',[(1,x-48,y)]);self.event('Start',[(1,x-48,y),(2,x+48,y)])
  for step in (53,60,66):self.event('Move',[(1,x-step,y),(2,x+step,y)])
  self.event('End',[(2,x+66,y)]);self.event('Move',[(1,x-40,y-14)]);self.event('End')
  before=self.state();self.record('enlarge','课件第 11 页四氯化碳。双指距离 96 → 132 CSS px，转单指拖动后抬手。','保持 137.5% 缩放并改变姿态。',before,a['id']==before['id']=='lab/mol/CCl4'and before['zoom']==1.375 and before['pose']!=a['pose'],'P1',True)
  self.c.evaluate("""el=>{
   let records=[];window.__readReset=()=>records.slice();
   let log=(tag,e)=>records.push({when:performance.now(),event:tag,act:e?.target.closest('[data-act]')?.dataset.act, trusted:e?.isTrusted,
     scale:document.querySelector('.meshScale')?.innerText,zoom:el.dataset.zoom,pose:el.dataset.pose,busy:el.dataset.busy});
   for(let k of ['pointerdown','pointerup','click'])addEventListener(k,e=>{
    log(k,e);if(e.type==='click'){
     setTimeout(()=>log('timer210'),210);requestAnimationFrame(()=>{log('raf1');requestAnimationFrame(()=>log('raf2'))})
    }
   },{capture:true,passive:true});
   new MutationObserver(()=>log('data-zoom')).observe(el,{attributes:true,attributeFilter:['data-zoom']})
  }""")
  button=self.act('meshView:home');box=button.bounding_box()
  p.touchscreen.tap(round(box['x']+box['width']/2),round(box['y']+box['height']/2))
  p.wait_for_function("()=>window.__readReset().some(e=>e.event==='timer210')",timeout=15000)
  self.tick();post=self.state();events=p.evaluate('()=>window.__readReset()')
  self.record('tap-reset','点一次复位，记录点击、帧和状态变化的先后顺序。','四氯化碳显示 100% 与原始姿态，画布像素采样恢复。',dict(initial=a,after=post,events=events),post['zoom']==1 and post['pose']==a['pose']and post['pixelHash']==a['pixelHash']and sum(e['event']=='click'and e['trusted'] and e['act']=='meshView:home'for e in events)==1,'P1',True)
if __name__=='__main__':
 out,kit=map(Path,sys.argv[1:3]);d=read(kit/'课堂索引.json')
 run(out,kit/'三维/ChemistryVision-3D.html',kit/d['pptx'],kit/'三维/01-分子/006_苯 · C6H6.glb','reset-1920x1080','chromium',[1920,1080],Reset)
