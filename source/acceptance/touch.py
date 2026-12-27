"""Independent touch, recovery and switching tests against the shipped UI.
Only behavioral evidence. No substitution for classroom hardware measurements.
"""
import math,statistics,time
from collections import Counter
from contextlib import contextmanager
from evidence import BASE,DIST,Evidence,cmdline,dump,read
from screen import Screen,p95
from checks import require

WATER='lab/mol/H2O';PAIR=WATER+'/NH3';MOTION='demos/motion'
def two_frames(s):
    return s.p.evaluate('''()=>new Promise(resolve=>requestAnimationFrame(t=>requestAnimationFrame(u=>resolve(u-t))))''')
def capture(s,d,stage):
    v=s.view();d[stage]=v
    require(v and v['pixels']>25 and v['meanRGB']>15,'空白或黑屏 '+stage)
    return v
def start_clock(s):
    s.p.evaluate('()=>{window.frameTimes=[];window.frameOn=true}')
def stop_clock(s,d,tag):
    a=s.p.evaluate('()=>{window.frameOn=false;return window.frameTimes.splice(0)}')
    intervals=[round(y-x,2)for x,y in zip(a,a[1:]) if y>x]
    d[tag]=dict(n=len(intervals),p95Ms=p95(intervals),intervalsMs=intervals)
    return intervals

@contextmanager
def case(s,item,level,steps,expected,shot=None):
    d={};ok=True;image=None
    first=len(s.errors)
    try:
        yield d
        require(first==len(s.errors),'浏览器脚本错误 '+str(s.errors[first:]))
        if shot:image=s.snapshot(shot)
    except Exception as exc:
        d['exception']=str(exc)[:700];ok=False
        try:image=s.snapshot('failure-'+item.replace('/','-').replace(':','-'))
        except Exception:pass
        print('failed',item,d['exception'],flush=True)
    s.e.record(item,expected,d,ok,level,steps,image)

def same(a,b):
    return a['hash']==b['hash'] and a['pixels']==b['pixels']
def verify_events(s,d,cancel=False,pinch=False):
    a=s.events(True)
    d['events']=a
    events=Counter(t['type'] for t in a);d['types']=events
    require(events['pointerdown']>0 and events['pointermove']>0,'没有触摸事件')
    require(events['pointercancel' if cancel else 'pointerup']>0,'结束事件缺失')
    require(events['gotpointercapture']>0 and events['lostpointercapture']>0,'缺少指针捕获或释放')
    require(all(t['kind']=='touch' and t['trusted'] for t in a),'非触摸输入')
    require(s.p.url.endswith('#'+WATER),'误切换页面')
    if pinch:
        downs=[t['id'] for t in a if t['type']=='pointerdown']
        ups=[t['id'] for t in a if t['type']=='pointerup']
        require(len(set(downs))==2 and downs[::-1]==ups,'双指转单指事件序列不符')
    return [u['nextFrame']for u in a if 'nextFrame' in u]

def gestures(s):
    with case(s,'OFFLINE/'+WATER,'P0','断网浏览器新进程打开水，测到可见画布且单指改变姿态的时间。','离线，字体、画布和旋转可用，不请求其他网络。','cold') as d:
        s.route(WATER); d.update(s.measure_offline());print('cold',d,flush=True)
        x,y,w,h=s.area()
        s.touch('Start',[(1,x,y)]);s.touch('Move',[(1,x+35,y+25)]);s.touch('End')
        changed=capture(s,d,'firstRotation')
        d['launchToFirstRotationMs']=round((time.perf_counter()-s.start)*1000,2)
        require(not same(d['canvas'],changed),'首次手势未响应')
        require(d['environment']['online'] is False and d['environment']['fonts']=='loaded' and
                not (s.external or s.failed),'离线或字体状态错误')
        require(d['canvas']['engine']==s.engine,'实际图形引擎与测试指定不同')
        require(d['canvas'].get('preference')==s.preference,'渲染偏好与课堂选择不符')
        require(d['canvas']['pipeline']==('webgl-mesh'if s.engine=='WebGL'else'raycast-zbuffer'),'实际三维绘制管线与期望不同')
    s.tap('mv:reset');base=s.view();x,y,w,h=s.area()
    s.events(True);frames=[];delays=[]
    with case(s,'TOUCH/drag-release-retouch','P1','水模型向右下拖动、抬起、等待三帧、再次触摸。','可信触控捕获、释放，抬手停止，第二次触屏仍可继续。','drag') as d:
        d['base']=base;d['canvasRect']=(x,y,w,h);start_clock(s)
        s.touch('Start',[(1,x,y)])
        for i in range(1,18):s.touch('Move',[(1,x+5*i,y+2*i)])
        s.touch('End')
        frames.extend(stop_clock(s,d,'drag'))
        a=capture(s,d,'afterDrag');s.settle(3);b=capture(s,d,'afterRelease')
        s.touch('Start',[(1,x-30,y-20)]);c=capture(s,d,'beforeRetouchMove')
        s.touch('Move',[(1,x-30,y+45)]);s.touch('End')
        v=capture(s,d,'retouched')
        delays.extend(verify_events(s,d))
        require(base['touchAction']=='none','画布未隔离页面默认手势')
        require(not same(base,a) and same(a,b) and same(a,c) and not same(c,v),'触控无响应、抬手有残留或再次触控跳变')
    with case(s,'TOUCH/pinch-to-drag','P1','复位，两个触点间距从 100 增至 116 CSS px。抬起右指，左指继续移动，再抬起。','临时放大，离开一指时不跳变，单指继续，复位恢复。','pinch') as d:
        s.tap('mv:reset');s.view();s.events(True)
        a,b=(1,x-50,y),(2,x+50,y)
        s.touch('Start',[a]);s.touch('Start',[a,b])
        s.touch('Move',[(1,x-58,y),(2,x+58,y)])
        v=capture(s,d,'zoom');s.touch('End',[(2,x+58,y)])
        c=capture(s,d,'oneFingerLeft')
        s.touch('Move',[(1,x-54,y)]);m=capture(s,d,'nudge4')
        s.touch('Move',[(1,x-25,y+22)]);s.touch('End');end=capture(s,d,'singleFingerDrag')
        delays.extend(verify_events(s,d,pinch=True))
        require(v['pixels']>1.22*base['pixels'] and same(v,c),'放大不足或抬起一指姿态跳变')
        require(max(abs(m[k]-v[k]) for k in ('x0','x1','y0','y1'))<=10,'单指接续有大幅突跳')
        require(not same(end,m),'双指后单指拖动失效')
        s.tap('mv:reset');require(same(base,capture(s,d,'reset')),'未回初始姿态')
    for cancel in [False,True]:
        with case(s,'TOUCH/'+('cancel' if cancel else 'out-of-canvas'),'P1',
             '将手指移出画布，'+('模拟系统触摸取消。'if cancel else '在外部释放。')+'再次拖动、复位。',
             '抬起或取消后无漂移，重新触屏可拖动并精确复位。') as d:
            s.tap('mv:reset');s.settle();s.events(True)
            s.touch('Start',[(1,x+w*.4,y)])
            s.touch('Move',[(1,x+w*.45,y-38)])
            s.touch('Move',[(1,x+w*.5+73,y-27)])
            s.touch('Cancel'if cancel else 'End')
            moved=capture(s,d,'moved');s.settle(4);still=capture(s,d,'still')
            delays.extend(verify_events(s,d,cancel))
            require(not same(base,moved) and same(moved,still),'出画布手势无效或释放后仍动')
            require(max(t['x']for t in d['events'] if t['type']=='pointermove')>x+w/2,'画布外事件未交付')
            s.touch('Start',[(1,x,y)]);s.touch('Move',[(1,x+45,y+60)]);s.touch('End')
            require(not same(moved,capture(s,d,'retouch')),'拖动锁死')
            s.tap('mv:reset');require(same(base,capture(s,d,'reset')),'画面未复位')
    s.e.data['simulatorTiming']={'dragIntervalP95Ms':p95(frames),'eventToRafP95Ms':p95(delays),'eventSamples':len(delays),
        'scope':'浏览器事件捕获至下一次回调的等待，不能代表物理触控反馈'}
    with case(s,'TOUCH/pick-water','P0','水复位后按测量，依次点左氢、氧、右氢。','界面先报 95.8 pm，再报 104.5°。验收依据为独立世界坐标测量。','angle') as d:
        s.tap('mv:measure');s.settle()
        x,y,w,h=s.area()
        box=capture(s,d,'selectionArea')
        # Screen coordinates are only used to locate touch targets. Geometry
        # and reference angles are independently computed in models.py.
        for i,(u,v) in enumerate([(.14,.78),(.50,.33),(.86,.78)]):
            px=x-w/2+(box['x0']+u*(box['x1']-box['x0']))*w/320
            py=y-h/2+(box['y0']+v*(box['y1']-box['y0']))*h/200
            s.p.touchscreen.tap(px,py);s.settle()
            d[str(i+1)]=s.p.locator('#measured').inner_text()
        require('95.8 pm'in d['2'] and '104.5°'in d['3'],'屏幕测量与独立坐标不符')
    s.tap('mv:reset')
    with case(s,'TOUCH/side-scroll','P1','打开水与氨，在画布之外向上滑资料栏。','资料栏可以自然滚动，模型保持静止。','scroll') as d:
        s.route(PAIR);base=capture(s,d,'base')
        x,y,w,h=s.area('.sideBody')
        d['before']=s.p.locator('.sideBody').evaluate('el=>el.scrollTop')
        s.touch('Start',[(1,x,y+h*.29)])
        for i in range(1,8):s.touch('Move',[(1,x,y+h*(.29-.066*i))])
        s.touch('End');s.settle(6)
        d['after']=s.p.locator('.sideBody').evaluate('el=>el.scrollTop')
        require(d['after']>d['before']+30 and same(base,capture(s,d,'afterScroll')),'资料栏滑动或画面异常')

def buttons(s):
    with case(s,'BUTTONS/dual','P1','打开水与氨对比。各用箭头转动两组模型，全程只点按按钮。按放大、缩小、复位。','两侧都可通过按钮调整并复位，模型和控件不重叠。','buttons-reset') as d:
        s.route(PAIR);s.tap('mv:reset')
        selectors=['#'+t+' canvas:first-child'for t in s.p.evaluate("()=>[...document.querySelectorAll('.viewport')].map(x=>x.id)")]
        def both(label):
            d[label]=[s.view(t)for t in selectors]
            return d[label]
        a=both('base');s.tap('mv:fine');b=both('pad')
        require(len(a)==len(b)==2,'缺少双画布')
        for i in range(2):
            s.tap('rotateStep:'+str(i)+':left');c=both('left'+str(i))
            require(not same(b[i],c[i]) and same(b[1-i],c[1-i]),'未能独立旋转')
            s.tap('rotateStep:'+str(i)+':right');f=both('right'+str(i))
            s.tap('rotateStep:'+str(i)+':up');g=both('up'+str(i))
            s.tap('rotateStep:'+str(i)+':down');b=both('down'+str(i))
            require(not same(c[i],f[i]) and not same(f[i],g[i]) and not same(g[i],b[i]),'微调按钮未响应')
        s.tap('mv:plus');c=both('zoomIn');s.tap('mv:minus');f=both('zoomOut')
        require(all(c[i]['pixels']>f[i]['pixels']*1.16 for i in range(2)),'缩放按钮失效')
        s.tap('mv:reset');require(all(same(x,y)for x,y in zip(a,both('reset'))),'复位未恢复初始姿态')
    with case(s,'BUTTONS/rotate-pause','P1','打开苯，点自动旋转，暂停，再旋转后复位。','能旋转、暂停，复位后保持初始姿态。','benzene-reset') as d:
        s.route('lab/mol/C6H6');a=capture(s,d,'base')
        s.tap('mv:spin');s.settle(9);s.tap('mv:spin');b=capture(s,d,'paused')
        s.settle(5);c=capture(s,d,'still')
        s.tap('mv:spin');s.settle(5);s.tap('mv:reset');f=capture(s,d,'reset')
        require(not same(a,b) and same(b,c) and same(a,f),'旋转、暂停或复位有误')
    with case(s,'FULLSCREEN','P1','苯，连续按四次右上角全屏按钮。','进、出、再进、再出，始终保留可交互画面。','fullscreen-return') as d:
        for i,expected in enumerate([True,False,True,False]):
            s.tap('full');s.p.wait_for_function('expected=>Boolean(document.fullscreenElement)===expected',arg=expected,timeout=4000)
            d[str(i)]={'active':s.p.evaluate('()=>!!document.fullscreenElement'),'canvas':s.view()}
            if expected and i==2:d['inside']=s.snapshot('full')
            require(d[str(i)]['canvas']['pixels']>100,'全屏切换后无模型')
    with case(s,'TEACH/error-recovery','P0','访问 lab/mol/unknown-id。查提示，从分子库改回水，再进入离子沉淀、返回、重新打开原页。','无效编号明确提示替代模型，重新选择有效模型及原页正常。','recover') as d:
        s.route('lab/mol/unknown-id',wait=False);s.wait_route('lab/mol/CH3CH2OH')
        d['error']=s.p.get_by_text('没有找到该模型编号',exact=False).first.inner_text(timeout=2000)
        d['proof']=s.snapshot('unknown-model');s.tap('model:H2O');s.wait_route(WATER);capture(s,d,'back')
        s.tap('go:demos');s.wait_route('demos/balance');s.tap('demoNav:ions');s.wait_route('demos/ions')
        d['original']=s.body();s.tap('mixPlay');s.settle(6);s.tap('mixPlay');s.tap('mixReset')
        s.tap('go:lab');s.wait_route('lab/mol/CH3CH2OH');s.tap('go:demos');s.wait_route('demos/balance');s.tap('demoNav:ions');s.wait_route('demos/ions')
        d['reopened']=s.body()
        require('Ag⁺' in d['original'] and 'Cl⁻'in d['original'] and d['original']==d['reopened'],'沉淀页面重开初态不同')
    with case(s,'TEACH/balance','P0','在智能黑板输入电荷错误的 Ag^+ + Cl^- = AgCl^+，检查拒绝。再输入 H^+ + OH^- = H2O 并核对。','无法配平的方程式明确提示错误，恢复后显示正确。','board') as d:
        s.route('board/6')
        for i,eq in enumerate(['Ag^+ + Cl^- = AgCl^+','H^+ + OH^- = H2O']):
            s.p.locator('#eq').fill(eq);s.tap('solve');s.settle()
            d[eq]=s.p.locator('.blackInner').inner_text()
            if not i:
                d['rejected']=s.snapshot('invalid-charge')
                require(not s.p.locator('.bigEq').count() and ('守恒'in d[eq] or '配平'in d[eq]),'未拒绝电荷不守恒')
            else:
                require('H₂O'in d[eq] and 'OH⁻'in d[eq],'正例未恢复')

def switching(s,cycles):
    if cycles<1:return
    def heap():
        raw=s.memory();s.cdp.send('HeapProfiler.collectGarbage');s.settle()
        return dict(raw=raw,afterGC=s.memory())
    s.route(WATER);s.settle();base=s.view();s.events(True)
    with case(s,'STABILITY/lab-motion-lab','P0',f'水→动态演示→分子碰撞，播放、暂停、继续、复原。回到实验室并重选水，重复 {cycles} 轮。','所有轮次恢复初态，无黑屏、停滞、脚本报错或残留动画。','cycles') as d:
        d['samples']={'0':heap()};d['base']=base;d['turns']=[];frames=[]
        for j in range(cycles):
            row={'n':j+1};d['turns'].append(row)
            s.tap('mv:spin');s.settle(2);s.tap('go:demos');s.wait_route('demos/balance')
            s.tap('demoNav:motion');s.wait_route(MOTION)
            label=lambda:s.p.locator('[data-act=trajPlay]').inner_text().strip()
            idx=lambda:int(s.p.locator('#trajAt').input_value())
            require(idx()==0 and label()=='播放','首次播放状态异常')
            s.tap('trajectory:'+str(j%5));scene=capture(s,row,'firstMotion')
            s.tap('trajPlay');start_clock(s);s.settle(8)
            s.tap('trajPlay');frames.extend(stop_clock(s,row,'playing'))
            row['pause']=idx();s.settle(4)
            require(row['pause']==idx()>0 and label()=='播放','暂停未停')
            s.tap('trajPlay');s.settle(7);row['continue']=idx()
            require(row['continue']>row['pause'],'播放未继续')
            s.tap('trajReset');row['reset']=idx()
            require(row['reset']==0 and label()=='播放' and same(scene,capture(s,row,'resetMotion')),'复原未回到起点')
            s.tap('trajPlay');s.settle(2)
            s.tap('go:lab');s.wait_route('lab/mol/CH3CH2OH');s.tap('model:H2O');s.wait_route(WATER)
            cv=capture(s,row,'water');s.settle(2);still=capture(s,row,'afterIdle')
            require(same(base,cv) and same(base,still) and s.p.locator('.viewport').count()==1 and not s.p.locator('#trajAt').count(),'旧动画干扰或模型初态改变')
            row['events']=dict(Counter(t['type'] for t in s.events(True)))
            if not (j+1)%5 or j==cycles-1:
                d['samples'][str(j+1)]=heap();print('cycles',j+1,d['samples'][str(j+1)],flush=True)
                dump(s.out/'switch-progress.json',d)
        d['activeFrameP95Ms']=p95(frames);d['activeFrames']=len(frames)
        d['heapDeltaAfterGCMiB']=round((d['samples'][str(cycles)]['afterGC']['JSHeapUsedSize']-d['samples']['0']['afterGC']['JSHeapUsedSize'])/1048576,3)
        d['scope']='独立 Chromium 进程，采样 JavaScript 堆，不含完整 GPU、播放器及进程内存。部分轮次强制回收仅用于定位滞留。'
def run(o):
    e=Evidence('touch-'+o.engine.lower(),o.out,[DIST/k for k in ['app.js','app.css','index.html']])
    with Screen(e,o.engine) as s:
        gestures(s)
        buttons(s)
        switching(s,o.cycles)
        e.record('OFFLINE/errors','没有离线加载错误、脚本异常或外部请求。',dict(external=s.external,failed=s.failed,errors=s.errors),not(s.external or s.failed or s.errors))
    e.save()
if __name__=='__main__':
    p=cmdline();p.add_argument('--engine',choices=['WebGL','Canvas','Auto','Software'],default='Canvas');p.add_argument('--cycles',type=int,default=20)
    run(p.parse_args())
