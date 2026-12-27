"""Only real CDP finger gestures after choosing PPTX. No element scrolling helpers for the list."""
from mesh_gui import Path,sys,run
from mesh_touch import TouchTrial,sha
class Reach(TouchTrial):
 def observe(self):
  return self.p.locator('.meshList').evaluate("""e=>{
   let r=e.getBoundingClientRect(),rows=[...e.querySelectorAll('[data-act]')],v=rows[rows.length-1],b=v.getBoundingClientRect();
   let x=b.left+b.width/2,y=b.top+b.height/2,h=document.elementFromPoint(x,y);
   let l=rows.map(o=>{
    const p=o.getBoundingClientRect(),walker=document.createTreeWalker(o,NodeFilter.SHOW_TEXT);let node,lines=[];
    while(node=walker.nextNode()){
     if(!node.data.trim()||node.parentElement.closest('svg'))continue;
     let a=document.createRange();a.selectNodeContents(node);
     for(let z of a.getClientRects()){
      let y=(z.top+z.bottom)/2;
      if(z.width>1&&z.height>1&&!lines.some(t=>Math.abs(t-y)<4))lines.push(y)
     }
    }return{text:o.innerText,lines:lines.length,centerY:lines,w:p.width,h:p.height}
   });
   return{count:rows.length,box:[r.x,r.y,r.width,r.height],scroll:[e.scrollLeft,e.scrollTop],more:[e.scrollWidth-e.clientWidth,e.scrollHeight-e.clientHeight],center:[x,y],hit:h===v||v.contains(h),labels:l};
  }""")
 def run(self,url,model,ppt,glb,withTouch):
  self.env['reachScript']=sha(Path(__file__));self.env['gestureScript']=sha(Path(__file__).with_name('mesh_touch.py'))
  p=self.p;p.goto(url);p.wait_for_selector('main[data-visual]');self.env['offline']=p.evaluate('!navigator.onLine')
  self.tap('fileInfo');self.tap('meshFile');self.choose(ppt);states=[self.observe()]
  self.record('initial-list','调出课件七个模型，观察列表可读性。','名称与化学式同一行时最佳，最多两行，避免逐字换行。',states[0],all(x['lines']<=2 for x in states[0]['labels']),'P2',True)
  for n in range(12):
   pre=states[-1]
   if pre['hit']:break
   x,y,w,h=pre['box'];dx,dy=pre['more'];horizontal=dx>dy
   a,b=(x+w-32,y+h/2)if horizontal else(x+w/2,y+h-32)
   d=min(475,(w if horizontal else h)-60)
   self.event('Start',[(1,a,b)])
   for i in range(1,7):
    self.event('Move',[(1,a-d*i/6 if horizontal else a,b if horizontal else b-d*i/6)])
   self.event('End');p.wait_for_timeout(320)
   states.append(self.observe())
   if states[-1]['scroll']==pre['scroll']:break
  pos=states[-1];s={}
  if pos['hit']:
   p.touchscreen.tap(*map(round,pos['center']));self.tick();self.tick();s=self.state()
  self.record('last-item','若未显示最后一项，在列表由下往上或从右往左逐次手指滑动，末项中心可见时按真实坐标点按。','第 11 页对应四氯化碳可选择，页面图像与对象均更新。',dict(count=len(states)-1,positions=states,selected=s),pos['hit'] and s.get('id')=='lab/mol/CCl4'and s.get('paintedSamples',0)>200,'P1',True)
if __name__=='__main__':
 for v in sys.argv[5:]:
  w,h=map(int,v.split('x'));run(*(Path(s)for s in sys.argv[1:5]),'reach-'+v,'chromium',[w,h],Reach)
