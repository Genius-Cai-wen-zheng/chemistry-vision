"""Touch capture from the offline, single-file 3D library and the actual sample PPTX.

python tools/native_tour.py --quick     # rehearse without encoding
python tools/native_tour.py             # full take and captions
python tools/native_tour.py --encode --start=0.80  # omit initial browser startup
python tools/classroom_tour_qa.py --raw-dir work/native-tour --movie output/Native-Objects.mp4 --out work/native-tour/replay.json
This records Chromium and a passive finger marker. No scene or animation is injected.
"""
import json, math, sys, time
from tempfile import TemporaryDirectory
from pathlib import Path
from zipfile import ZipFile
from tools.classroom_tour import width,height,touches,sha,encode
from tools.screens import launch,sync_playwright

out=Path('work/native-tour')
movie=Path('output/Native-Objects.mp4')
source=Path('output/ChemistryVision-3D.html')
sample=Path('dist/examples/powerpoint.zip')
uri='http://127.0.0.1:49557/viewer.html'

def record(quick):
    rows=[];chapters=[];errors=[];requests=[]
    with TemporaryDirectory(dir='work') as tmp, sync_playwright() as pw:
        with ZipFile(sample) as z:
            name,=[n for n in z.namelist() if n.endswith('.pptx')]
            assert name==Path(name).name
            deck=Path(tmp)/name
            deck.write_bytes(z.read(name))
        deck_sha=sha(deck)
        web=launch(pw,False)
        context=web.new_context(viewport={'width':width,'height':height},has_touch=True,
            record_video_dir=out,record_video_size={'width':width,'height':height})
        context.set_offline(True)
        def fixture(route):
            r=route.request
            if r.url==uri and r.method=='GET':
                requests.append(r.url)
                return route.fulfill(body=source.read_bytes(),content_type='text/html;charset=UTF-8')
            errors.append('outside the offline file: '+r.url[:70])
            route.abort()
        context.route('**/*',fixture)
        context.add_init_script(touches)
        # Observe the time from successful "reset" click until the UI has
        # written the new pose. No production state or scheduling is changed.
        context.add_init_script("""(()=>{
            window.resetProbe=[]
            addEventListener('click',e=>{
                if(!e.target.closest('[data-act="meshView:home"]'))return
                const t0=performance.now(), canvas=document.querySelector('#meshArt canvas')
                const read=()=>({t:+(performance.now()-t0).toFixed(2),pose:canvas.dataset.pose,scale:canvas.dataset.zoom})
                const r={before:read()};window.resetProbe.push(r)
                const watch=new MutationObserver(()=>{
                    if(canvas.dataset.zoom==='1.0000'&&canvas.dataset.pose==='0.000000 0.000000 0.000000 1.000000'){
                        r.after=read()
                        watch.disconnect()
                    }
                })
                watch.observe(canvas,{attributes:true,attributeFilter:['data-zoom','data-pose']})
            },{capture:true,passive:true})
        })()""")
        t=context.new_page()
        t.set_default_timeout(25000)
        t.on('pageerror',lambda e:errors.append(str(e)[:100]))
        cdp=context.new_cdp_session(t)
        video=t.video
        start=time.monotonic()
        def at():return round(time.monotonic()-start,3)
        def event(k,v):rows.append([at(),k,v])
        def caption(title,line):
            chapters.append([at(),title,line])
            print(at(),title,line,flush=True)
        def pause(s):t.wait_for_timeout(1000*s*(.15 if quick else 1))
        def tap(act):
            t.locator('[data-act="'+act+'"]').first.tap()
            event('tap',act)
        def check(ident,mode='grid'):
            t.wait_for_function("""([id,mode])=>{
              const el=document.querySelector('#meshArt canvas')
              return el&&el.closest('#meshArt').dataset.id===id&&el.dataset.mesh===mode&&el.dataset.busy==='false'
            }""",arg=['lab/mol/'+ident,mode])
            state=t.locator('#meshArt canvas').evaluate("""c=>({
              pose:c.dataset.pose.split(' ').map(Number),zoom:+c.dataset.zoom,
              kind:c.dataset.mesh,triangles:+c.dataset.triangles,
              numbers:Array.from(document.querySelectorAll('.meshStats dd')).map(x=>Number(x.textContent.replaceAll(',','')))
            })""")
            assert state['triangles']==state['numbers'][2] and state['numbers'][0]==dict(H2O=3,NH3=4,CH4=5,CCl4=5)[ident]
            assert abs(math.hypot(*state['pose'])-1)<1e-5
            event(ident,state)
            return state
        def reset(ident,expected):
            previous=t.evaluate("resetProbe.length")
            tap('meshView:home')
            t.wait_for_function("n=>resetProbe.length===n+1 && resetProbe[n].after",arg=previous,timeout=5000)
            event('resetObserved',t.evaluate("resetProbe.at(-1)"))
            assert check(ident,expected['kind'])==expected
        def gesture(xshift,yshift,pinch=False,lab=False):
            el=t.locator('#scene0 canvas' if lab else '#meshArt canvas').first
            box=el.bounding_box()
            dim=min(box['width'],box['height'])
            x=box['x']+.5*box['width']-.5*xshift*dim
            y=box['y']+.5*box['height']-.5*yshift*dim
            def point(i,offset=0):return dict(id=i,x=x+offset,y=y)
            def move(event,points):
                cdp.send('Input.dispatchTouchEvent',dict(type='touch'+event,touchPoints=points))
            pts=[point(1,-dim*.16),point(2,dim*.16)] if pinch else [point(1)]
            move('Start',pts)
            n=12 if quick else 49
            for k in range(1,n+1):
                s=.5-.5*math.cos(math.pi*k/n)
                if pinch:
                    r=dim*(.16+.06*s)
                    pts=[point(1,-r),point(2,r)]
                else:
                    pts=[dict(id=1,x=x+s*xshift*dim,y=y+s*yshift*dim)]
                move('Move',pts)
                if not quick:t.wait_for_timeout(12)
            move('End',[])
            event('pinch' if pinch else 'drag',[xshift,yshift,n])
            t.wait_for_timeout(120)
        try:
            caption('三维模型库','从甲烷开始。拖动模型，观察四个氢原子的前后位置')
            t.goto(uri+'#lab/mol/CH4')
            t.wait_for_selector('#scene0 canvas')
            event('ready',t.locator('#scene0').get_attribute('data-pipeline'))
            pause(1.3)
            gesture(.39,-.18,lab=True)
            pause(.8)
            tap('fileInfo')
            pause(1.3)
            caption('查看网格','直接转动 GLB 文件中的三角面，切换到实体查看光照与遮挡')
            tap('meshShow:lab/mol/CH4')
            start_methane=check('CH4')
            pause(1.2)
            gesture(.42,.12)
            rotated=check('CH4')
            assert start_methane['pose']!=rotated['pose']
            pause(.6)
            tap('meshView:solid')
            assert check('CH4','solid')['pose']==rotated['pose']
            pause(1.2)
            caption('打开课件','选取本地 PPTX，按页核对已嵌入的三维对象')
            with t.expect_file_chooser()as selected:tap('meshPick')
            pause(.5)
            selected.value.set_files(deck)
            t.wait_for_function("document.querySelectorAll('.meshList button').length===7")
            initial=check('H2O')
            assert '7 个匹配' in t.locator('#meshNote').inner_text()
            pause(2.35)
            t.screenshot(path=out/'PPTX-GLB.png')
            caption('水分子','转向侧面，观察远处的氢原子被近处的氢原子遮住')
            pause(.7)
            gesture(math.pi/2/3.75,0)
            side=check('H2O')
            assert .685<abs(side['pose'][1])<.728,side
            pause(1)
            tap('meshView:solid')
            assert check('H2O','solid')['pose']==side['pose']
            pause(1.05)
            reset('H2O',{**initial,'kind':'solid'})
            pause(.65)
            caption('氨分子','选第 5 页的氨。转动三角锥，观察氮原子与三个氢原子的位置')
            tap('meshRow:3')
            check('NH3')
            pause(1.05)
            tap('meshView:solid')
            before=check('NH3','solid')
            gesture(-.24,-.39)
            assert check('NH3','solid')['pose']!=before['pose']
            pause(1.05)
            caption('四氯化碳','第 11 页的四氯化碳有四个氯原子。试试双指缩放和复位')
            tap('meshRow:6')
            original=check('CCl4')
            pause(.65)
            gesture(0,0,pinch=True)
            assert 1.3<check('CCl4')['zoom']<1.46
            pause(.6)
            gesture(.29,.19)
            pause(.55)
            reset('CCl4',original)
            pause(.7)
            caption('带回课堂','保存核对记录，打开对应模型。讲解内容和实际放映仍需复核')
            with t.expect_download()as dl:tap('meshReport')
            report=json.loads(dl.value.path().read_bytes())
            assert report['slides']==12 and report['identical']==len(report['rows'])==7
            (out/'objects.json').write_text(json.dumps(report,ensure_ascii=False,indent=1)+'\n',encoding='utf-8')
            event('downloaded',len(report['rows']))
            pause(.65)
            tap('meshStudy')
            t.wait_for_function("document.querySelector('main')?.dataset.visual==='lab/mol/CCl4'&&!document.querySelector('#modal').open")
            pause(.65)
            tap('mv:spin')
            pause(2.8)
            tap('mv:spin')
            pause(.4)
            assert sha(deck)==deck_sha and requests==[uri] and not errors
            event('end',len(chapters))
        except Exception as exc:
            errors.append(str(exc)[:240])
            t.screenshot(path=out/'error.png')
            raise
        finally:
            context.close()
            web.close()
            raw=Path(video.path())
            trace=dict(topic='native',quick=quick,engine='software',browser=web.version,events=rows,chapters=chapters,
                errors=errors,requests=requests,librarySHA=sha(source),packSHA=sha(sample),pptxSHA=deck_sha,
                videoSHA=sha(raw),raw=raw.name,scene=json.loads(Path('work/build/scene-version.json').read_bytes()))
            (out/'trace.json').write_text(json.dumps(trace,ensure_ascii=False,indent=1)+'\n',encoding='utf-8')

if __name__=='__main__':
    out.mkdir(exist_ok=True,parents=True)
    if '--encode' not in sys.argv:record('--quick' in sys.argv)
    if '--quick' not in sys.argv:encode(out,movie)
