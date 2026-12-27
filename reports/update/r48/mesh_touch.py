"""Chromium touch through the input surface. Local HTTP only. Inspect events without changing the application."""
from mesh_gui import Trial,run,Path,sys,math
from export import sha,save
class TouchTrial(Trial):
 def event(self,name,points=()):
  payload=[dict(x=round(x),y=round(y),id=i,radiusX=5,radiusY=5,force=.6) for i,x,y in points]
  self.cdp.send('Input.dispatchTouchEvent',{'type':'touch'+name,'touchPoints':payload})
  self.env.setdefault('touchSequence',[]).append([name,[[p['id'],p['x'],p['y']]for p in payload]])
  self.tick()
 def tapxy(self,el):
  x,y,w,h=el.evaluate('e=>{let r=e.getBoundingClientRect();return[r.x,r.y,r.width,r.height]}')
  self.event('Start',[(1,x+w/2,y+h/2)]);self.event('End')
 def journal(self):
  return self.p.evaluate('()=>window.__observedPointers.splice(0)')
 def scroll(self,element,x,y):
  old=element.bounding_box();self.event('Start',[(1,x,y)])
  for n in (20,45,90,145,183):self.event('Move',[(1,x,y-n)])
  self.event('End');self.p.wait_for_timeout(350)
  return dict(before=old,after=element.bounding_box(),hit=element.evaluate("e=>{let r=e.getBoundingClientRect(),v=document.elementFromPoint(r.x+r.width/2,r.y+r.height/2);return e===v||e.contains(v)}"))
 def touch(self,prefix):
  self.env['gestureScript']=sha(Path(__file__))
  p=self.p;self.c.scroll_into_view_if_needed();self.tick()
  p.evaluate("""()=>{if(window.__observedPointers)return;window.__observedPointers=[];
   for(let name of ['pointerdown','gotpointercapture','pointermove','pointercancel','lostpointercapture','pointerup'])addEventListener(name,e=>{
    if(!e.target.closest('.meshStage'))return;
    window.__observedPointers.push([name,e.pointerId,e.pointerType,Math.round(e.clientX),Math.round(e.clientY),e.isTrusted,e.target.hasPointerCapture(e.pointerId)])
   },{capture:true,passive:true})}""")
  original=self.state();box=self.c.bounding_box();x=box['x']+box['width']/2;y=box['y']+box['height']/2
  self.journal()
  self.event('Start',[(1,x,y)])
  for dx in (14,34,68,95):self.event('Move',[(1,x+dx,y+dx*.45)])
  moving=self.state();self.event('End');end=self.state();self.p.wait_for_timeout(180);still=self.state()
  ev=self.journal();self.record(prefix+'-drag','单指从画布中央向右下拖动，抬起并观察。','只改变旋转姿态，实际像素变化，抬起后没有残留运动。',dict(initial=original,moving=moving,after=end,still=still,events=ev),
   original['pose']!=end['pose']and end==still and end['busy']=='false' and end['zoom']==1 and original['pixelHash']!=end['pixelHash'] and any(e[0]=='gotpointercapture'for e in ev)and any(e[0]=='pointerup'for e in ev)and all(e[5]for e in ev),'P1',True)
  self.event('Start',[(1,x,y)]);hold=self.state();self.event('Move',[(1,x-30,y+16)]);self.event('End');again=self.state()
  self.record(prefix+'-retouch','抬手后重新触屏，保持后再拖动。','重新按下无突跳，拖动仍有效。',dict(first=hold,second=again,events=self.journal()),hold['pose']==end['pose']and again['pose']!=end['pose']and again['busy']=='false')
  self.tap('meshView:home')
  self.event('Start',[(1,x-45,y)]);self.event('Start',[(1,x-45,y),(2,x+45,y)])
  for g in (52,60,72):self.event('Move',[(1,x-g,y),(2,x+g,y)])
  both=self.state();self.event('End',[(2,x+72,y)]);one=self.state()
  self.event('Move',[(1,x-69,y)]);small=self.state()
  self.event('Move',[(1,x-31,y-17)]);self.event('End');single=self.state();ev=self.journal()
  step=2*math.acos(min(1,abs(sum(u*v for u,v in zip(one['pose'],small['pose'])))))*180/math.pi
  self.record(prefix+'-pinch','两指间距 90 增至 144 CSS px，抬起第二指，第一指移动 3 px 后继续拖动。','双指放大至约 160%，两指变一指无突跳，回到旋转且保持缩放。',dict(pinched=both,one=one,small=small,angleAt3px=round(step,3),after=single,events=ev),
   abs(both['zoom']-1.6)<.04 and sx_equal(both,one)and step<8 and single['zoom']==one['zoom']and single['pose']!=one['pose']and single['busy']=='false'and len([e for e in ev if e[0]=='pointerup'])==2,'P1',True)
  self.tap('meshView:home')
  stop=box['x']-8
  self.event('Start',[(1,x,y)]);self.event('Move',[(1,x-54,y+20)]);self.event('Move',[(1,stop,y)]);drag=self.state();self.event('End');release=self.state();ev=self.journal()
  self.record(prefix+'-leave','从画布拖到左边界外并抬手。','捕获画布外的触控并释放，不会切换对象或残留拖动。',dict(canvas=box,drag=drag,released=release,events=ev),
   any(e[0]=='pointermove'and e[3]<box['x']and e[6]for e in ev) and any(e[0]=='lostpointercapture'for e in ev)and release['busy']=='false'and release['id']==original['id'])
  self.event('Start',[(1,x,y)]);self.event('Move',[(1,x+36,y-12)]);self.event('Cancel')
  cancelled=self.state();self.event('Start',[(1,x,y)]);resumed=self.state();self.event('Move',[(1,x-29,y+11)]);self.event('End');done=self.state();ev=self.journal()
  self.record(prefix+'-cancel','拖动时发送系统触控取消，再次触屏拖旋。','取消后无残留，重按保持姿态，移动后正常响应。',dict(cancelled=cancelled,resumed=resumed,done=done,events=ev),
    cancelled['pose']==resumed['pose']and done['pose']!=cancelled['pose']and cancelled['busy']==done['busy']=='false' and any(e[0]=='pointercancel'for e in ev))
  self.tap('meshView:home');reset=self.state()
  self.record(prefix+'-gesture-reset','旋转、缩放和取消后点复位。','回到初始画面和 100% 比例。',dict(initial=original,after=reset),original==reset)
  if self.env['viewport'][0]==1024:
   if prefix=='ppt':
    target=self.act('meshRow:6');box=self.p.locator('.meshList').bounding_box()
    a=self.scroll(target,box['x']+box['width']/2,box['y']+box['height']-40)
    self.record('ppt-finger-scroll','左侧模型列表从底部向上滑，查看最后一项。','可滑到课件末项，手指能点到最后一项。',a,a['hit'],'P1',True)
   else:
    target=self.act('meshReport');box=self.p.locator('.meshStats').bounding_box()
    was=target.evaluate('e=>{let r=e.getBoundingClientRect(),v=document.elementFromPoint(r.x+r.width/2,r.y+r.height/2);return(e===v||e.contains(v))&&r.bottom<=innerHeight}')
    a=self.scroll(target,box['x']+box['width']/2,box['y']+box['height']/2);a['firstHit']=was
    self.record('glb-finger-scroll','在网格之外的统计行上滑。','首屏已可使用或在手指上滑后可触及保存按钮。',a,a['hit']and (was or a['after']['y']<a['before']['y']),'P1',True)
def sx_equal(a,b):return a['pose']==b['pose']and a['zoom']==b['zoom']
if __name__=='__main__':
 for v in sys.argv[5:]:
  w,h=map(int,v.split('x'));run(*(Path(s)for s in sys.argv[1:5]),'touch-'+v,'chromium',[w,h],TouchTrial)
