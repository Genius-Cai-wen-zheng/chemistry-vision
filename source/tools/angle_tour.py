"""Touch recording of real 3D measurement on the single-file classroom shelf.

python tools/angle_tour.py --quick
python tools/angle_tour.py
python tools/angle_tour.py --encode --start=0.40
python tools/classroom_tour_qa.py --raw-dir work/angle-tour --movie output/Measure-3D.mp4 --out work/angle-tour/replay.json

Add --webgl consistently to select the WebGL 2 drawing path. The default
uses exact 3D ray intersections with a depth buffer on a CPU. Both modes use
the same user interface, coordinates, projection, and pointer events.
"""
import json,math,sys,time
from pathlib import Path
from tools.screens import sync_playwright,launch
from tools.measure_view_qa import OBSERVE,degrees
from tools.measurementqa import geometry,target
from tools.classroom_tour import width,height,touches,sha,encode

gpu='--webgl' in sys.argv
quick='--quick' in sys.argv
engine='webgl-mesh' if gpu else 'raycast-zbuffer'
source=Path('output/ChemistryVision-3D.html')
out=Path('work/angle-tour'+('-webgl' if gpu else '')+('-quick' if quick else ''))
movie=Path('output/Measure-3D'+('-WebGL' if gpu else '')+'.mp4')
uri='https://measure.invalid/'
def record():
    rows=[];chapters=[];errors=[];requests=[];readings=[];moves=[]
    def at():return round(time.monotonic()-start,3)
    def event(k,v):rows.append([at(),k,v])
    def caption(title,line):
        chapters.append([at(),title,line])
        print(at(),title,line,flush=True)
    def wait(seconds):t.wait_for_timeout(seconds*(230 if quick else 1000))
    def tap(action):
        t.locator('[data-act="'+action+'"]:visible').first.tap()
        event('tap',action)
    def goto(key,first=False):
        if first:t.goto(uri+'#lab/mol/'+key,wait_until='domcontentloaded')
        else:tap('model:'+key)
        t.wait_for_function("""v=>document.querySelector('main')?.dataset.visual===v&&document.querySelector('#scene0 canvas')""",arg='lab/mol/'+key)
        assert t.locator('#scene0').get_attribute('data-pipeline')==engine
        event('model',key)
        wait(.7)
    def drag(right,down):
        d=t.locator('#scene0 canvas').first.bounding_box()
        size=min(d['width'],d['height'])
        def gesture(event,at=None):
            u=0 if at==None else at-.5
            p=dict(x=d['x']+d['width']*.5+u*right*size,y=d['y']+d['height']*.5+u*down*size,id=1)
            cdp.send('Input.dispatchTouchEvent',dict(type='touch'+event,touchPoints=[] if at==None else [p]))
        gesture('Start',0)
        steps=9 if quick else 39
        for k in range(1,steps+1):
            gesture('Move',.5-.5*math.cos(math.pi*k/steps))
            if not quick:t.wait_for_timeout(14)
        gesture('End')
        event('drag',[right,down,steps])
        wait(.65)
    def choose(key,n,ids):
        tap('mv:measure')
        t.wait_for_timeout(300)
        box=t.locator('#scene0 canvas').first.bounding_box()
        loc=geometry('lab/mol/'+key,n)
        theta=degrees([loc[i-1][:3] for i in ids])
        current=dict(id=key,taps=ids,glbAngle=theta,display=[])
        readings.append(current)
        for i in ids:
            x,y=target(box,loc,i)
            t.touchscreen.tap(x,y)
            event('pick',[i,round(x,2),round(y,2)])
            wait(.85)
            s=t.locator('#measured').inner_text()
            current['display'].append(s)
            assert '#'+str(i) in s,(i,s)
        assert '空间角' in s and ('%.1f°'%theta) in s
        assert t.locator('#angleTools').is_visible()
        wait(.55)
    def look(view):
        expected=readings[-1]
        tap('angleLook:'+view)
        t.wait_for_function("()=>!document.querySelector('#angleTools [aria-busy=true]')")
        t.wait_for_timeout(160)
        last=t.evaluate("()=>readSegments('#scene0').at(-1)")
        line=t.locator('#measured').inner_text()
        assert last['v']==line==expected['display'][-1]
        r={'id':expected['id'],'view':view,'last':last,'click':t.evaluate('()=>activations.at(-1)')}
        assert [v['busy']for v in r['click']['observed']]==['true',None]
        if view=='front':
            r['projectionDeg']=degrees(last['points'])
            assert abs(r['projectionDeg']-expected['glbAngle'])<.005
        if view=='side':
            r['firstToThirdPx']=math.dist(last['points'][0],last['points'][2])
            assert r['firstToThirdPx']<.03
            if expected['id']=='CO2':assert math.dist(last['points'][0],last['points'][1])<.03
        moves.append(r)
        event('settled',view)
        wait(1.32)
    def fixture(route):
        req=route.request
        if req.url==uri and req.method=='GET':
            requests.append(req.url)
            return route.fulfill(body=source.read_bytes(),content_type='text/html;charset=utf-8')
        errors.append('other request '+req.url[:120]);route.abort()
    with sync_playwright() as pw:
        web=launch(pw,gpu)
        ctx=web.new_context(viewport=dict(width=width,height=height),has_touch=True,record_video_dir=out,
            record_video_size=dict(width=width,height=height),reduced_motion='no-preference')
        ctx.set_offline(True)
        ctx.route('**/*',fixture)
        ctx.add_init_script(touches)
        ctx.add_init_script(OBSERVE)
        if gpu:ctx.add_init_script("""localStorage.setItem('chem1:renderer3D','"gpu"')""")
        t=ctx.new_page()
        t.set_default_timeout(30000)
        t.on('pageerror',lambda e:errors.append(str(e)[:180]))
        cdp=ctx.new_cdp_session(t)
        video=t.video
        start=time.monotonic()
        try:
            caption('转动水分子','单指拖动，看看两个氢原子怎样互相遮挡')
            goto('H2O',True);wait(.65)
            drag(.6,-.07);tap('mv:reset');wait(1)
            caption('选三个原子','点测量，依次选氢、氧、氢。第二个原子是角的顶点')
            wait(.6);choose('H2O',3,[2,1,3]);wait(.6)
            caption('正视','先拖动水分子，再让三个原子所在的平面平行于屏幕，读数约 104.5°')
            wait(.55);drag(.265,.18);look('front');wait(1)
            caption('侧视','沿两氢的连线看。它们的投影重合，空间角保持不变')
            wait(.55);look('side');wait(.95);look('back')
            caption('换成甲烷','依次选氢、碳、氢，测得四面体的 H—C—H 键角约 109.5°')
            wait(.5);goto('CH4');choose('CH4',5,[2,1,3])
            caption('同一组原子','自由拖动再正视。屏幕上的夹角会变，读数始终取自三维坐标')
            wait(.5);drag(-.44,.25);look('front');look('side');look('back')
            caption('二氧化碳','三个原子共线。横看是 180°，沿轴看时三个原子前后重合')
            wait(.6);goto('CO2');choose('CO2',3,[1,2,3])
            look('front');look('side');look('back');wait(.95)
            assert requests==[uri] and not errors
            assert len(moves)==9 and len(readings)==3
            event('end',len(chapters))
        except Exception as ex:
            errors.append(str(ex)[:270])
            t.screenshot(path=out/'error.png')
            raise
        finally:
            ctx.close()
            web.close()
            raw=Path(video.path())
            obj=dict(topic='angles',quick=quick,engine=engine,events=rows,chapters=chapters,
                errors=errors,requests=requests,librarySHA=sha(source),browser=web.version,
                selections=readings,measurements=moves,videoSHA=sha(raw),raw=raw.name,
                scene=json.loads(Path('work/build/scene-version.json').read_bytes()))
            (out/'trace.json').write_text(json.dumps(obj,ensure_ascii=False,indent=1)+'\n')
if __name__=='__main__':
    out.mkdir(exist_ok=True,parents=True)
    if '--encode' not in sys.argv:record()
    if not quick:encode(out,movie)
