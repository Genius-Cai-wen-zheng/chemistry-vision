"""Record actual indexed GLB objects in the offline inspection HTML.

    python tools/atlas_tour.py --quick
    python tools/atlas_tour.py --capture
    python tools/atlas_tour.py --encode --start=0.48
    python tools/classroom_tour_qa.py --raw-dir work/atlas-tour --movie output/GLB-Live.mp4 --out work/atlas-tour/replay.json

Only passive input markers and observation hooks are added to Chromium. This
drives real controls and actual drag gestures. Use the time of the first
'ready' event when choosing how much startup to omit (25 fps steps).
"""
from pathlib import Path
import base64,json,math,sys,time,struct
from tools.screens import launch,sync_playwright
from tools.classroom_tour import width,height,sha,encode
from tools.measure_atlas_qa import CHECK,WAIT,LAYOUT

quick='--quick' in sys.argv
webpage=Path('output/Measure-Review.html')
folder=Path('work/atlas-tour'+('-quick' if quick else ''))
movie=Path('output/GLB-Live.mp4')
uri='https://mesh-audit.invalid/'
PROBE=r"""(()=>{
 const marks=new Map()
 window.paintLog=[]
 window.contactLog=[]
 const track=()=>{
  const c=document.querySelector('#mesh canvas')
  if(c?.dataset.pose){
   const key=[c.dataset.id,c.dataset.mesh,c.dataset.pose,c.dataset.zoom,c.width,c.height,c.dataset.busy].join('|')
   if(paintLog.at(-1)?.key!==key)paintLog.push({key,t:performance.now()})
  }
  requestAnimationFrame(track)
 }
 requestAnimationFrame(track)
 for(const k of ['pointerdown','pointermove','pointerup','pointercancel','click']){
  addEventListener(k,e=>{
   if(e.pointerType!=='touch')return
   const b=e.target.closest?.('button')
   contactLog.push({t:performance.now(),kind:k,id:e.pointerId,x:e.clientX,y:e.clientY,
     trusted:e.isTrusted,target:b?.dataset.act||b?.dataset.key||b?.id||e.target.tagName})
   if(k==='click'||k==='pointermove'&&!marks.has(e.pointerId))return
   let el=marks.get(e.pointerId)
   if(!el){
    el=document.createElement('div')
    el.style.cssText='position:fixed;z-index:2147483644;pointer-events:none;box-sizing:border-box;width:31px;height:31px;transform:translate(-50%,-50%);border:2px solid #00796b;border-radius:50%;background:#baf3e576;box-shadow:0 0 0 2px #fff9;transition:opacity .22s'
    ;(document.querySelector('dialog[open]')||document.body).append(el)
    marks.set(e.pointerId,el)
   }
   el.style.left=e.clientX+'px'
   el.style.top=e.clientY+'px'
   if(k==='pointerup'||k==='pointercancel'){
    marks.delete(e.pointerId)
    setTimeout(()=>el.style.opacity='0',160)
    setTimeout(()=>el.remove(),450)
   }
  },{capture:true,passive:true})
 }
})()"""

def rotation(q,v=(0.,0.,1.)):
    length=math.hypot(*q)
    assert abs(length-1)<2e-6
    x,y,z,w=(x/length for x in q)
    X,Y,Z=v
    return [X*(1-2*y*y-2*z*z)+Y*2*(x*y-z*w)+Z*2*(x*z+y*w),
            X*2*(x*y+z*w)+Y*(1-2*x*x-2*z*z)+Z*2*(y*z-x*w),
            X*2*(x*z-y*w)+Y*2*(y*z+x*w)+Z*(1-2*x*x-2*y*y)]

def record():
    table=json.loads(Path('work/measure-atlas/measurements.json').read_bytes())
    meta=json.loads(Path('work/measure-atlas/metadata.json').read_bytes())
    assert sha(webpage)==meta['output'] and meta['source']==sha(Path('output/ChemistryVision-3D.html'))
    models={v['id']:v for v in table['rows']}
    def raw(key):return Path('dist/data/media')/models['lab/'+key]['file']
    def root_origin(key):
        data=raw(key).read_bytes()
        obj=json.loads(data[20:20+struct.unpack_from('<I',data,12)[0]])
        assert obj['scenes'][obj['scene']]['nodes']==[0]
        return obj['nodes'][0]['rotation']
    expected={'mol/H2O':(3,'95.8 pm','104.5°'),'mol/CH4':(5,'108.7 pm','109.5°'),
              'mol/C6H6':(12,'139.7 pm','120.0°'),'solid/NaCl':(27,'564.0 pm','90.0°')}
    rows=[];captions=[];errors=[];requests=[];objects=[];gestures=[]
    def at():return round(time.monotonic()-start,3)
    def event(name,value):rows.append([at(),name,value])
    def wait(seconds):t.wait_for_timeout(seconds*(155 if quick else 1000))
    def tick():t.evaluate("()=>new Promise(res=>requestAnimationFrame(()=>requestAnimationFrame(()=>res(1))))")
    def title(text,hint):
        captions.append([at(),text,hint])
        print(at(),text,hint,flush=True)
    def guard(r):
        if r.request.url==uri and r.request.method=='GET':
            requests.append(uri)
            return r.fulfill(path=webpage.resolve(),content_type='text/html;charset=utf-8')
        errors.append(r.request.url[:90])
        r.abort()
    def choose(key):
        t.locator('[data-key="lab/'+key+'"]').tap()
        t.wait_for_function(WAIT,arg='lab/'+key)
        tick()
        event('model',key)
        wait(.7)
    def inspect(key,label,grid=False):
        tick()
        g=t.evaluate(CHECK)
        g.update(label=label,at=at(),glb=sha(raw(key)))
        objects.append(g)
        assert 'lab/'+key==g['id']==g['active']
        assert g['glb']==models[g['id']]['raw']['源 SHA-256']
        assert [g['figures'][0],*g['readings']]==list(expected[key])
        assert not g['busy']and g['engine']=='glb-indexed-zbuffer'
        assert g['mode']==('grid' if grid else 'solid')and g['ink']>1500
        assert g['figures'][2]==g['triangles'] and g['checked']=='GLB 一致'
        g['geometry']=t.locator('canvas').bounding_box()
        assert not t.evaluate(LAYOUT)['errors']
        if key=='mol/C6H6':
            n=rotation(root_origin(key))
            g['normal']=rotation(list(map(float,g['orientation'].split())),n)
        picture=t.locator('#mesh canvas').evaluate('c=>c.toDataURL("image/png").split(",")[1]')
        transparent=folder/('canvas-'+label+'.png')
        transparent.write_bytes(base64.b64decode(picture,validate=True))
        actual=folder/(label+'.png')
        t.screenshot(path=actual)
        g.update(png=actual.name,pngSHA=sha(actual),canvas=transparent.name,canvasSHA=sha(transparent),fixed=at())
        event('view',label)
        return g
    def button(act):
        t.locator('[data-act="'+act+'"]').tap()
        tick()
        event('tap',act)
    def drag(dx,dy,count=45,pinch=False):
        c=t.locator('canvas')
        d=c.bounding_box()
        size=c.evaluate('e=>Math.min(e.clientWidth,e.clientHeight)')
        x=d['x']+d['width']/2
        y=d['y']+d['height']/2
        before=t.evaluate("()=>[paintLog.length,contactLog.length]")
        if quick:count=8
        def point(kind,s):
            if kind=='End':parts=[]
            elif pinch:
                span=(.15+.055*s)*size
                parts=[dict(id=1,x=x-span,y=y),dict(id=2,x=x+span,y=y)]
            else:parts=[dict(id=1,x=x+dx*size*(s-.5),y=y+dy*size*(s-.5))]
            for pt in parts:assert d['x']<pt['x']<d['x']+d['width'] and d['y']<pt['y']<d['y']+d['height']
            cdp.send('Input.dispatchTouchEvent',dict(type='touch'+kind,touchPoints=parts))
        gesture=dict(pinch=pinch,dx=dx,dy=dy,steps=count,cssSize=size,at=at(),start=before)
        gestures.append(gesture)
        point('Start',0)
        for i in range(count):
            point('Move',.5-.5*math.cos(math.pi*(i+1)/count))
            if not quick:t.wait_for_timeout(14)
        point('End',1)
        tick()
        after=t.evaluate("()=>[paintLog.length,contactLog.length]")
        gesture.update(end=after,finished=at())
        assert after[1]-before[1]>=count,gesture
        if not quick:assert after[0]-before[0]>=9,gesture
        event('pinch' if pinch else 'drag',[dx,dy,count])
        wait(.68)
    with sync_playwright() as pw:
        b=launch(pw,False)
        ctx=b.new_context(viewport={'width':width,'height':height},has_touch=True,record_video_dir=folder,
                          record_video_size={'width':width,'height':height})
        ctx.add_init_script(PROBE)
        ctx.set_offline(True)
        ctx.route('**/*',guard)
        t=ctx.new_page()
        t.set_default_timeout(30000)
        t.on('pageerror',lambda e:errors.append(str(e)[:230]))
        cdp=ctx.new_cdp_session(t)
        video=t.video
        frames=[];contacts=[]
        start=time.monotonic()
        try:
            title('从甲烷看起','拖动原生三维模型，观察四个氢原子的前后位置')
            t.goto(uri+'#lab/mol/CH4',wait_until='domcontentloaded')
            t.wait_for_function(WAIT,arg='lab/mol/CH4')
            event('ready','CH4')
            wait(1.25)
            first=inspect('mol/CH4','methane')
            drag(.59,-.23,58)
            turned=inspect('mol/CH4','turned')
            assert first['digest']!=turned['digest'] and turned['readings']==first['readings']
            wait(.9)
            title('切换网格','每个球面和杆段都由三角面组成。转动时，背面的网格会被遮住')
            wait(.65);button('grid');wait(1)
            wire=inspect('mol/CH4','mesh',True)
            assert wire['orientation']==turned['orientation'] and wire['digest']!=turned['digest']
            wait(.6)
            drag(-.38,.07,48);wait(.65)
            title('双指放大','放大网格，切回实体，再点复位。H—C—H 键角保持约 109.5°')
            wait(.45);drag(0,0,33,True)
            big=inspect('mol/CH4','pinched',True)
            assert 1.34<big['zoom']<1.40
            wait(.8);button('solid');wait(1.35)
            button('home');wait(.9)
            assert inspect('mol/CH4','home')['digest']==first['digest']
            title('苯环侧视','六个碳和六个氢在同一平面。将这个平面转到与视线平行')
            wait(.6);choose('mol/C6H6')
            v=inspect('mol/C6H6','benzene')
            wait(.83)
            a=math.atan2(v['normal'][2],-v['normal'][1])
            drag(0,a/3.75,42)
            edge=inspect('mol/C6H6','edge')
            assert abs(edge['normal'][2])<.006,edge['normal']
            wait(1.15)
            title('转到正面','圆圈表示离域。六条碳碳键等价，环内 C—C—C 键角约 120°')
            wait(.63);drag(0,-math.pi/(2*3.75),47)
            now=inspect('mol/C6H6','return')
            wait(.55)
            yaw=math.atan2(-now['normal'][0],now['normal'][2])
            drag(yaw/3.75,0,16)
            face=inspect('mol/C6H6','face')
            assert face['normal'][2]>.9999,face['normal']
            wait(1.7)
            title('氯化钠晶胞','所选的是三个氯离子。564.0 pm 是前两个氯离子中心的距离')
            wait(.75);choose('solid/NaCl')
            crystal=inspect('solid/NaCl','crystal')
            assert all(k.startswith('Cl⁻ ')for k in crystal['sites'])
            wait(1);drag(.51,-.16,55)
            turned=inspect('solid/NaCl','salt')
            assert crystal['digest']!=turned['digest'] and turned['readings']==crystal['readings']
            wait(1.55)
            title('回到水分子','读数取自三维坐标。打开核对记录，查看选点、单位和结构来源')
            wait(.56);choose('mol/H2O')
            drag(-.43,.18,50)
            inspect('mol/H2O','water')
            wait(.57)
            t.locator('#detail').tap()
            t.wait_for_selector('dialog[open]')
            event('open','H2O')
            detail=t.locator('#details').inner_text()
            assert '104.5°' in detail and 'NIST CCCBDB' in detail and 'Å' in detail
            wait(3.45);t.locator('#dismiss').tap();wait(.65)
            button('home');wait(1.65)
            frames=t.evaluate("paintLog")
            contacts=t.evaluate("contactLog")
            assert frames and contacts and all(c['trusted']for c in contacts)
            assert requests==[uri]and not errors
            assert len(captions)==7 and len(gestures)==8
            event('end',len(captions))
        except Exception as exc:
            errors.append(str(exc)[:350] or type(exc).__name__)
            t.screenshot(path=folder/'error.png')
            raise
        finally:
            ver=b.version
            ctx.close()
            b.close()
            rawfile=Path(video.path())
            trace=dict(topic='atlas',quick=quick,browser=ver,events=rows,chapters=captions,gestures=gestures,
               checks=objects,framesObserved=frames,touchEvents=contacts,requests=requests,errors=errors,
               input=sha(webpage),librarySHA=meta['source'],csvSHA=meta['table'],scene=meta['version'],
               videoSHA=sha(rawfile),raw=rawfile.name)
            (folder/'trace.json').write_text(json.dumps(trace,ensure_ascii=False,indent=1)+'\n')
if __name__=='__main__':
    folder.mkdir(parents=True,exist_ok=True)
    if '--encode'not in sys.argv:record()
    if not quick and '--capture'not in sys.argv:encode(folder,movie)
