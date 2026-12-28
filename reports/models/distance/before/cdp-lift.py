from tools.screens import *
import sys, json
records=[]
with sync_playwright()as pw:
    b=launch(pw,False);t=page(b,1366,768)
    t.context.set_offline(True)
    t.set_content("""<style>canvas{width:720px;height:450px;touch-action:none}</style><canvas></canvas>
<script>
 const canvas=document.querySelector('canvas');window.track=[]
 canvas.onpointerdown=e=>canvas.setPointerCapture(e.pointerId)
 for(const n of ['pointerdown','pointermove','pointerup','pointercancel','gotpointercapture','lostpointercapture','touchstart','touchmove','touchend','touchcancel'])
  document.addEventListener(n,e=>{
   if(n==='touchmove')e.preventDefault()
   track.push([n,e.pointerId,e.clientX,e.clientY,e.touches?[...e.touches].map(p=>[p.identifier,p.clientX,p.clientY]):undefined])
 },{capture:true,passive:false})
</script>""")
    dev=t.context.new_cdp_session(t)
    def send(kind,*points):
        dev.send('Input.dispatchTouchEvent',dict(type='touch'+kind,touchPoints=[dict(x=a,y=b,id=j)for a,b,j in points]))
        t.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r(1))))')
        records.append([kind,points,t.evaluate('track.splice(0)')])
    x,y=210,155
    for end,moved in [(2,2),(1,2),(1,1),(2,1)]:
        records.append(['test',end,moved])
        pts=[(x-75,y,1),(x+75,y,2)]
        send('Start',(x-52,y,1))
        send('Start',(x-52,y,1),(x+52,y,2))
        send('Move',*pts)
        send('End',pts[end-1])
        dx=1 if moved==2 else -1
        send('Move',(x+dx*101,y+30,moved))
        send('Move',(x+dx*124,y+35,moved))
        send('Cancel')
    b.close()
Path(sys.argv[1]).write_text(json.dumps(records,indent=1)+'\n')
for ent,params,seen in records:
    if ent=='test':print(ent,params,seen);continue
    print(ent,''.join(z[0][7:]+str(z[1])+' ' for z in seen if z[0].startswith('pointer')),[i[-1]for i in seen if i[0].startswith('touch')])
