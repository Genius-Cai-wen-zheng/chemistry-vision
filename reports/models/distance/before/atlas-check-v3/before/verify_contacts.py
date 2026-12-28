"""Follow real pointer IDs as either finger leaves a Chromium gesture.

CDP touchEnd takes the IDs to lift in this runner. Confirm the emitted DOM
events independently instead of treating an input command as an observation.
"""
from pathlib import Path
import hashlib, math

TRACE="""c=>{
 window.contactProbe?.stop()
 const ctrl=new AbortController(), events=[]
 window.contactProbe={events,stop:()=>ctrl.abort()}
 for(const k of ['pointerdown','gotpointercapture','pointerup','lostpointercapture','pointermove','pointercancel']){
  c.addEventListener(k,e=>events.push({type:k,id:e.pointerId,kind:e.pointerType,trusted:e.isTrusted,
    x:e.clientX,y:e.clientY,time:e.timeStamp,held:c.hasPointerCapture(e.pointerId)}),
   {capture:true,passive:true,signal:ctrl.signal})
 }
}"""

def sha():
    return hashlib.sha256(Path(__file__).read_bytes()).hexdigest()

def transition(cdp,t,el,lift,record,sample):
    assert lift in (1,2)
    keep=3-lift
    el.evaluate(TRACE)
    cx=el.bounding_box()
    cx,cy,dim=(cx['x']+cx['width']*.5,cx['y']+cx['height']*.5,min(cx['width'],cx['height']))
    def at(i,dx,dy=0):
        return dict(id=i,x=round(cx+(-1 if i==1 else 1)*dim*dx),y=round(cy+dim*dy))
    def dispatch(kind,phase,*points):
        params=dict(type='touch'+kind,touchPoints=list(points))
        cdp.send('Input.dispatchTouchEvent',params)
        t.evaluate("()=>new Promise(res=>requestAnimationFrame(()=>requestAnimationFrame(()=>res(1))))")
        state=dict(phase=phase,input=params,end=t.evaluate('contactProbe.events.length'))
        record['steps'].append(state)
        if phase in ('pinch','lift','first','continuation','finish'):
            state['observation']=sample(phase)
    record.update(lift=lift,keep=keep,steps=[],helper=sha())
    try:
        dispatch('Start','one',at(1,.13))
        dispatch('Start','two',at(1,.13),at(2,.13))
        dispatch('Move','pinch',at(1,.18),at(2,.18))
        dispatch('End','lift',at(lift,.18))
        dispatch('Move','first',at(keep,.196,.018))
        dispatch('Move','continuation',at(keep,.268,.126))
        dispatch('Cancel','finish')
    finally:
        record['events']=t.evaluate('()=>{contactProbe.stop();return contactProbe.events}')
    ev=record['events']
    assert ev and all(e['trusted'] and e['kind']=='touch' for e in ev),ev
    def ids(key):return [e['id'] for e in ev if e['type']==key]
    down=ids('pointerdown')
    assert len(down)==len(set(down))==2,ev
    gone,left=down[lift-1],down[keep-1]
    assert ids('pointerup')==[gone] and ids('pointercancel')==[left]
    assert sorted(ids('gotpointercapture'))==sorted(down)
    assert ids('lostpointercapture')==[gone,left],ev
    a=next(i for i,e in enumerate(ev)if e['type']=='pointerup')
    z=next(i for i,e in enumerate(ev)if e['type']=='pointercancel')
    pinches={e['id']for e in ev[:a]if e['type']=='pointermove' and e['held']}
    assert pinches==set(down),ev
    moved=[e for e in ev[a+1:z]if e['type']=='pointermove']
    assert len(moved)>=2 and all(e['id']==left and e['held'] for e in moved),ev
    assert all(e['type']not in ('pointerdown','pointerup')for e in ev[a+1:z]),ev
    for e,step in zip(moved[-2:],record['steps'][4:6]):
        pt=step['input']['touchPoints'][0]
        assert math.hypot(e['x']-pt['x'],e['y']-pt['y'])<=1.1
    record.update(releasedPointer=gone,continuedPointer=left,valid=True)
    return {s['phase']:s['observation']for s in record['steps'] if 'observation'in s}
