"""Touch the actual self-contained #model export in a disconnected Chromium context."""
from collections import Counter
from urllib.parse import urlsplit
from evidence import DIST,SRC,Evidence,read,cmdline,sha
from checks import require
from screen import Screen
from touch import case,same

ORIGIN='http://127.0.0.1:3547/compact/'
CH4='V02.html#model?theme=dark&labels=1'
PAIR='V04.html#model?pairs=1'
C1='.inlineScenes .viewport:nth-child(1) canvas:first-child'
C2='.inlineScenes .viewport:nth-child(2) canvas:first-child'

def operate(s,page):
    s.p.goto(ORIGIN+page,wait_until='domcontentloaded',timeout=60000)
    s.p.wait_for_selector(C1)
    s.p.evaluate('()=>document.fonts.ready.then(()=>true)');s.settle(4)
    s.events(True)

def log_events(s,d,href,cancel=False,pinch=False):
    trace=s.events(True)
    d['events']=trace;d['location']=s.p.url
    d['types']=kinds=Counter(q['type']for q in trace)
    require(all(t['trusted']and t['kind']=='touch'for t in trace),'输入源并非可信触控')
    n=2 if pinch else 1
    require(kinds['gotpointercapture']==kinds['lostpointercapture']==kinds['pointerdown']==n,'捕获或释放不符')
    require(kinds['pointercancel'if cancel else'pointerup']==n and kinds['pointermove']>0,'手势未结束')
    require(s.p.url==ORIGIN+href,'出现非预期翻页')
    if pinch:
        down=[v['id']for v in trace if v['type']=='pointerdown']
        up=[v['id']for v in trace if v['type']=='pointerup']
        require(down[::-1]==up and len(set(down))==2,'双指抬起顺序不符')

def exercise(s):
    with case(s,'compact/lab/mol/CH4','P0','断网进入 '+CH4+'，检查图层，自转后复位。','化学式与标注可见，静止、旋转、复位三种状态符合预期。','methane')as d:
        operate(s,CH4)
        d['offline']=s.measure_offline()
        d['title']=s.p.locator('.inlineLabel').inner_text()
        base=d['start']=s.view()
        d['labels']=s.view('.viewport canvas.overlay')
        require('CH₄'in d['title']and'甲烷'in d['title']and d['labels']['pixels']>35,'甲烷标题或原子标签缺失')
        require(base['touchAction']=='none'and base['pixels']>350,'未加载三维视口或手势隔离缺失')
        require(base['engine']==s.engine and base['preference']==s.preference,'渲染模式异常')
        require(base['pipeline']==('webgl-mesh'if s.engine=='WebGL'else'raycast-zbuffer'),'实际绘制管线异常')
        s.tap('mini:toggle');s.settle(4);d['spin']=s.view()
        s.tap('mini:reset');s.settle(3);d['reset']=s.view()
        require(not same(base,d['spin'])and same(base,d['reset']),'自转按钮或复位异常')
    for cancel in (False,True):
        tag='cancel'if cancel else'release'
        with case(s,'compact/lab/mol/CH4/'+tag,'P1','从甲烷移入底部工具栏后'+('模拟系统取消'if cancel else'抬起')+'，再次触摸，然后点复位。','在画布外仍能收到移动和终止事件，不误按工具栏，抬手无残留，再次触摸有效。')as d:
            s.tap('mini:reset');x,y,w,h=s.area(C1)
            d['viewport']=[x,y,w,h]
            base=d['base']=s.view();s.events(True)
            s.touch('Start',[(1,x,y)]);s.touch('Move',[(1,x+35,y+25)])
            s.touch('Move',[(1,x+38,y+h/2+18)]);s.touch('Cancel'if cancel else'End')
            changed=d['drag']=s.view();s.settle(4);d['settled']=s.view()
            log_events(s,d,CH4,cancel)
            require(any(t['type']=='pointermove'and t['y']>y+h/2 for t in d['events']),'未离开画布')
            require(not any(t['type']=='click'and t['target'].startswith('mini:')for t in d['events']),'误按工具栏')
            require(not same(changed,base)and same(changed,d['settled']),'未响应或释放后残留')
            s.touch('Start',[(1,x,y)]);d['retouch']=s.view()
            s.touch('Move',[(1,x-47,y-35)]);s.touch('End');d['movedAgain']=s.view()
            require(same(d['retouch'],changed)and not same(d['movedAgain'],changed),'再次触碰时跳变或锁死')
            s.tap('mini:reset');d['reset']=s.view();require(same(base,d['reset']),'姿态复位失败')
    with case(s,'compact/lab/mol/H2O/NH3','P1','打开 '+PAIR+'。仅在右侧氨分子上双指放大、抬起右指、左指继续旋转，抬手再按复位。',
             '两侧同步放大与旋转，抬起一指不突跳，水和氨同时复位。','pair-reset')as d:
        operate(s,PAIR)
        def both(stage):
            d[stage]=[s.view(k)for k in (C1,C2)];return d[stage]
        base=both('base');x,y,w,h=s.area(C2)
        a,b=(1,x-40,y),(2,x+40,y)
        s.touch('Start',[a]);s.touch('Start',[a,b])
        s.touch('Move',[(1,x-47,y),(2,x+47,y)])
        zoom=both('zoom')
        s.touch('End',[(2,x+47,y)])
        left=both('oneLeft');s.touch('Move',[(1,x-43,y)])
        moved=both('nudge4')
        s.touch('Move',[(1,x-18,y+19)]);s.touch('End')
        end=both('dragged')
        log_events(s,d,PAIR,pinch=True)
        s.tap('mini:reset');reset=both('reset')
        for j in range(2):
            require(base[j]['pixels']>120 and zoom[j]['pixels']>1.19*base[j]['pixels'],'第%d 屏缩放异常'%(j+1))
            require(same(zoom[j],left[j])and max(abs(moved[j][k]-zoom[j][k])for k in ('x0','x1','y0','y1'))<=10,'放大后抬手跳变')
            require(not same(end[j],moved[j])and same(reset[j],base[j]),'单指联动或复位异常')
    with case(s,'compact/offline','P0','查浏览器离线与网络记录。','仅取本机原始文件，未联网，无脚本错误。')as d:
        d.update(online=s.p.evaluate('navigator.onLine'),files=s.served,external=s.external,failed=s.failed,errors=s.errors)
        require(not d['online']and set(s.served)=={'V02.html','V04.html'}and not(s.errors or s.external or s.failed),'网络或脚本错误')

def run(o):
    folder=(o.out/'inline-export').resolve()
    files={k:folder/k for k in ['V02.html','V04.html']}
    e=Evidence('inline-gestures-'+o.engine.lower(),o.out,[DIST/'data/stage.html',SRC/'inline3d.js',SRC/'render3d.js',*files.values()])
    prior=read(o.out/'inline-export.json')
    require(e.data['versionAtStart']==prior['versionAtStart']==prior['versionAtFinish'],'导出与实测版本不同')
    require(prior['input']['dist/data/stage.html']==sha(DIST/'data/stage.html'),'导出模板已变化')
    for name,k in [('V02.html','lab/mol/CH4'),('V04.html','lab/mol/H2O/NH3')]:
        ref=next(c['actual']for c in prior['cases']if c['id']==k)
        require(ref['file']==name and ref['sha256']==sha(files[name]),'文件与原始导出不一致')
    with Screen(e,o.engine,size=(640,360))as s:
        def serve(route):
            name=urlsplit(route.request.url).path.removeprefix('/compact/')
            if name not in files:route.abort();return
            s.served[name]=sha(files[name]);route.fulfill(path=files[name])
        s.ctx.route(ORIGIN+'**',serve)
        exercise(s)
    e.save()
if __name__=='__main__':
    parser=cmdline();parser.add_argument('--engine',choices=['Auto','Canvas','WebGL'],default='Auto')
    run(parser.parse_args())
