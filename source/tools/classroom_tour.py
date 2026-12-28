"""Record a school workflow against the released HTML, with local-only traffic.

Serve dist with npm run serve. Install Chromium, Playwright with its bundled
ffmpeg recorder, system FFmpeg with libass and Noto Sans CJK SC. The recording
shows browser interactions, not actual Seewo touch latency or a physical panel.
The only injected visual is a passive touch marker. The bottom subtitle strip
is added after capture, without retiming or replacing any animation frames.
Use --encode --start=1.60 to omit 1.60s of leading browser startup in a demo.
The uncut original and raw event clock are always kept separately.
"""
from tools.screens import launch, sync_playwright, url
from tools.measurementqa import geometry, target
from pathlib import Path
from urllib.parse import urlparse
import hashlib, json, math, subprocess, sys, time

width, height = 1440, 810
folder = Path('work/classroom-tour')
product = Path('output/Classroom-tour.mp4')
assets = Path('dist')
touches = r"""(()=>{
  let marker, last
  function show(e) {
    if(e.pointerType!=='touch')return
    if (!marker || !marker.isConnected) {
      marker=document.createElement('div')
      marker.style.cssText='position:fixed;z-index:2147483644;pointer-events:none;box-sizing:border-box;width:38px;height:38px;transform:translate(-50%,-50%);border:3px solid #f69425;border-radius:50%;background:rgba(255,190,64,.19);box-shadow:0 0 0 2px white;transition:opacity .18s'
      ;(document.querySelector('dialog[open]')||document.body).append(marker)
    }
    marker.style.left=e.clientX+'px'
    marker.style.top=e.clientY+'px'
    marker.style.opacity='1'
    clearTimeout(last)
    last=setTimeout(()=>{marker.style.opacity='0'},430)
  }
  addEventListener('pointerdown',show,{capture:true,passive:true})
  addEventListener('pointermove',e=>{if(e.buttons)show(e)},{capture:true,passive:true})
})()"""

def sha(f):
    with Path(f).open('rb') as stream:
        return hashlib.file_digest(stream,'sha256').hexdigest()

def record(quick=False, gpu=False):
    assert urlparse(url).hostname in ('127.0.0.1','localhost','::1')
    rows, chapters, errors, traffic = [], [], [], set()
    k = .14 if quick else 1
    with sync_playwright() as pc:
        browser=launch(pc,gpu)
        ctx=browser.new_context(viewport=dict(width=width,height=height),
            has_touch=True, record_video_dir=folder, record_video_size=dict(width=width,height=height))
        def guard(route):
            dest=urlparse(route.request.url)
            if dest.scheme not in ('blob','data') and dest.netloc!=urlparse(url).netloc:
                errors.append('outside local site '+str(dest.hostname))
                return route.abort()
            if dest.scheme in ('http','https'): traffic.add(dest.path)
            route.continue_()
        ctx.route('**/*',guard)
        ctx.add_init_script(touches)
        if gpu:ctx.add_init_script("""localStorage.setItem('chem1:renderer3D','"gpu"')""")
        t=ctx.new_page()
        video=t.video
        t.on('pageerror',lambda e:errors.append(str(e)))
        t.set_default_timeout(40000)
        cdp=ctx.new_cdp_session(t)
        start=time.monotonic()
        def at():return round(time.monotonic()-start,3)
        def event(name,value):rows.append([at(),name,value])
        def pause(s):t.wait_for_timeout(1000*s*k)
        def sub(title,line):
            chapters.append([at(),title,line])
            print('%.1f'%at(),title,line,flush=True)
        def tap(name):
            elem=t.locator(f'[data-act="{name}"]').first
            elem.tap()
            event('tap',name)
        def route(key):
            t.goto(url+'#'+key)
            t.wait_for_function('r=>decodeURIComponent(location.hash)==="#"+r',arg=key)
            if key.startswith('lab/'):
                t.wait_for_function("id=>document.querySelector('main')?.dataset.visual===id&&document.querySelector('#scene0[data-engine] canvas')",arg=key)
                event('render',dict(id=key,engine=t.locator('#scene0').get_attribute('data-engine')))
            event('view',key)
        def swipe():
            box=t.locator('#scene0 canvas').first.bounding_box()
            cx=box['x']+.39*box['width']
            cy=box['y']+.6*box['height']
            def move(cmd,pts):
                cdp.send('Input.dispatchTouchEvent',{'type':'touch'+cmd,'touchPoints':pts})
            move('Start',[dict(x=cx,y=cy,id=9)])
            n=14 if quick else 62
            for i in range(1,n+1):
                d=(1-math.cos(math.pi*i/n))/2
                move('Move',[dict(x=cx+204*d,y=cy-118*math.sin(d*math.pi*.76),id=9)])
                if not quick:t.wait_for_timeout(13)
            move('End',[])
            event('drag',dict(start=[round(cx),round(cy)],dx=204))
        def reading():
            return t.locator('#measured').inner_text()
        try:
            sub('化学视界','拖动甲烷，观察四个氢原子在空间中的位置')
            route('lab/mol/CH4')
            pause(1.75)
            swipe()
            pause(.65)
            tap('mv:spin')
            pause(2.2)
            tap('mv:spin')
            pause(.55)
            sub('三维测量','对比水和氨。依次点选水中的 H、O、H，第二点是角顶')
            route('lab/mol/H2O/NH3')
            pause(1.2)
            tap('mv:measure')
            t.wait_for_timeout(300)
            canvas=t.locator('#scene0 canvas').first.bounding_box()
            pts=geometry('lab/mol/H2O',3)
            for n,value in [(2,'H·'),(1,'95.8 pm'),(3,'104.5°')]:
                t.touchscreen.tap(*target(canvas,pts,n))
                t.wait_for_function('v=>document.querySelector("#measured").innerText.includes(v)',arg=value)
                event('reading',reading())
                pause(.9)
            sub('三维测量','转动模型，水的 H–O–H 键角读数仍为 104.5°')
            tap('mv:spin')
            pause(3.45)
            assert '104.5°' in reading(),reading()
            event('rotated angle',reading())
            tap('mv:spin')
            pause(.55)
            sub('分子结构','苯的六个碳和六个氢共面，环内圆圈表示 π 电子离域')
            route('lab/mol/C6H6')
            pause(.85)
            tap('mv:spin')
            pause(4.8)
            sub('三维遮挡','转动 C₆₀，从不同方向观察五元环与六元环')
            route('lab/mol/C60')
            pause(.65)
            swipe()
            tap('mv:spin')
            pause(2.7)
            tap('mv:spin')
            sub('保存素材','在设置中保存可旋转的 GLB 模型，或选择 MP4 预设动画')
            tap('sources')
            t.locator('.labFiles a').first.wait_for()
            assert t.locator('.labFiles a').count()==2
            pause(3.35)
            tap('close')
            sub('离子晶体','氯化钠展示晶格中的离子排列，化学式给出离子数目比')
            route('lab/solid/NaCl')
            pause(.7)
            tap('mv:spin')
            pause(3.55)
            sub('微观示意','观察氯原子与氢分子碰撞时，核间距和能量怎样变化')
            route('demos/motion')
            t.locator('#trajAt').wait_for()
            pause(.95)
            tap('trajPlay')
            t.wait_for_function('()=>+document.querySelector("#trajAt").value>=53')
            event('moving',t.locator('#trajAt').input_value())
            tap('trajPivot')
            sub('碰撞区','暂停在碰撞区，逐帧查看。轨迹来自气相经典模型计算')
            pause(1.2)
            for _ in range(3):tap('trajStep:1');pause(.35)
            event('pivot',t.locator('#trajAt').input_value())
            tap('trajPlay')
            t.wait_for_function('()=>{const p=document.querySelector("#trajAt");return p.value===p.max}',timeout=50000)
            event('end',t.locator('#trajAt').input_value())
            pause(.8)
            sub('智能黑板','检查原式，找出氢原子数和总电荷不守恒的原因')
            route('board')
            t.fill('#eq','CaCO₃ + H⁺ → Ca²⁺ + CO₂↑ + H₂O')
            tap('bCheck')
            assert t.locator('.mismatch td:first-child').all_inner_texts()==['H','电荷']
            pause(2.55)
            tap('solve')
            tap('bstep:2')
            assert '2H⁺' in t.inner_text('.bigEq')
            sub('智能黑板','配平后再核对。反应能否发生还要结合条件判断')
            pause(3.1)
            sub('知识图谱','从分子的空间结构出发，沿课程关系找到原页和演示')
            route('graph/422')
            t.locator('[data-act="go:prep:422"]').first.wait_for()
            pause(3.45)
            tap('go:prep:422')
            sub('备课资料','从五册教材中检索原图，保留图号和页码')
            pause(1.15)
            tap('plateGallery')
            t.fill('#findPlate','带电橡胶棒')
            pause(1.45)
            tap('bankView:B4-P57#1')
            t.locator('.placedImage img').wait_for()
            pause(2.9)
            tap('selectPlate')
            pause(.3)
            tap('close')
            sub('课堂样课','试讲互动网页或下载演示包。备课和改稿直接在 Kimi 中沟通')
            tap('kimiHelp:422')
            assert t.locator('.sampleModel').get_attribute('href')=='examples/polarity.html#p4'
            assert not t.locator('.kimiInfo textarea').count()
            pause(4.2)
            event('end of tour',len(chapters))
            assert not errors,errors
        except Exception:
            t.screenshot(path=str(folder/'error.png'))
            print(t.url,at(),errors[-4:],flush=True)
            raise
        finally:
            ctx.close()
            browser.close()
            path=Path(video.path())
            trace=dict(quick=quick,engine='WebGL' if gpu else 'software',events=rows,chapters=chapters,
                errors=errors,assets=sorted(traffic),browser=browser.version,
                appSHA=sha(assets/'app.js'),videoSHA=sha(path),raw=path.name,
                scene=json.loads(Path('work/build/scene-version.json').read_text()))
            (folder/'trace.json').write_text(json.dumps(trace,ensure_ascii=False,indent=1)+'\n')

def encode(folder=folder, product=product):
    trace=json.loads((folder/'trace.json').read_text())
    raw=folder/trace['raw']
    assert not trace['quick'] and not trace['errors'] and sha(raw)==trace['videoSHA']
    start=float(next((v.split('=',1)[1] for v in sys.argv if v.startswith('--start=')),0))
    assert 0<=start<=trace['events'][0][0] and abs(start*25-round(start*25))<1e-6
    cues=trace['chapters'][:]
    if trace.get('topic','classroom')=='classroom':
        pivot=next(t for t,kind,value in trace['events'] if kind=='pivot')
        cues.append([pivot, '生成物','继续播放，观察这条轨迹中 HCl 与 H 逐渐分离'])
    cues.sort()
    trace['omittedStartupSeconds']=start
    trace['playbackChapters']=[[round(max(t-start,0),3),title,line] for t,title,line in cues]
    def clock(s):
        n=round(s*100)
        return f'{n//360000}:{n//6000%60:02}:{n//100%60:02}.{n%100:02}'
    cap=['[Script Info]','ScriptType: v4.00+',f'PlayResX: {width}',f'PlayResY: {height+90}',
        'WrapStyle: 2','','[V4+ Styles]',
        'Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding']
    for name,size,col,bold,left in [('Chapter',32,'&H00B1E76B',-1,41),('Bottom',31,'&H00FFFFFF',0,265),('Mark',23,'&H00CCB69D',0,1275)]:
        cap.append(f'Style: {name},Noto Sans CJK SC,{size},{col},{col},&H00000000,&H00000000,{bold},0,0,0,100,100,0,0,1,0,0,4,{left},0,0,1')
    cap.extend(['','[Events]','Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text'])
    for i,(at,title,text) in enumerate(cues):
        end=cues[i+1][0] if i+1<len(cues) else at+140
        for style,line in [('Chapter',title),('Bottom',text),('Mark',f'浏览器演示  {i+1:02}')]:
            assert len(line)<43,line
            cap.append(f'Dialogue: 0,{clock(at)},{clock(end)},{style},,0,0,0,,{{\\pos({dict(Chapter=41,Bottom=257,Mark=1250)[style]},{height+45})}}{line}')
    subs=folder/'captions.ass'
    subs.write_text('\n'.join(cap)+'\n',encoding='utf-8-sig')
    filters=(f'pad=iw:ih+90:0:0:color=#102933,drawbox=x=220:y={height+27}:w=2:h=36:color=#40606A:t=fill,'
             f"ass={subs.as_posix()},trim=start={start:.2f},setpts=PTS-STARTPTS,format=yuv420p")
    name=folder/'tour.mp4'
    subprocess.run(['ffmpeg','-nostdin','-y','-loglevel','error','-i',str(raw),'-an','-vf',filters,
        '-c:v','libx264','-profile:v','high','-r','25','-fps_mode','cfr','-crf','17','-preset','medium','-threads','2',
        '-movflags','+faststart','-metadata','comment=Annotated local Chromium touch simulation. No physical device measurement.',str(name)],check=True)
    meta=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(name)]))['streams']
    assert len(meta)==1 and meta[0]['width']==width and meta[0]['height']==height+90
    duration=float(meta[0]['duration'])
    assert abs(duration+start-trace['events'][-1][0])<3.5, (duration,trace['events'][-1])
    trace.update(annotatedSHA=sha(name),seconds=duration,frames=int(meta[0]['nb_frames']))
    (folder/'checks.json').write_text(json.dumps(trace,ensure_ascii=False,indent=1)+'\n')
    name.replace(product)
    print(product,str(duration)+'s',trace['annotatedSHA'])

if __name__=='__main__':
    folder.mkdir(exist_ok=True,parents=True)
    product.parent.mkdir(exist_ok=True,parents=True)
    if '--encode' not in sys.argv:record('--quick' in sys.argv,'--gpu' in sys.argv)
    if '--quick' not in sys.argv:encode()
