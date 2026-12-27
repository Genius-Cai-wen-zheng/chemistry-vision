"""Real Chromium rendering decisions, including automatic, explicit and fallback paths.
Probe an unmodified browser context separately from the shipped view. Do not override
the reported renderer string, WebGL availability or application decisions."""
from evidence import SRC,DIST,Evidence,cmdline
from screen import Screen
from touch import case,same,WATER
from checks import require

CAPABILITY="""()=>{
 const c=document.createElement('canvas')
 const gl=c.getContext('webgl2',{failIfMajorPerformanceCaveat:false})
 if(!gl)return {available:false}
 const ext=gl.getExtension('WEBGL_debug_renderer_info')
 const result={available:true,version:gl.getParameter(gl.VERSION),vendor:gl.getParameter(gl.VENDOR),
   renderer:gl.getParameter(gl.RENDERER),driver:ext?gl.getParameter(ext.UNMASKED_RENDERER_WEBGL):null}
 gl.getExtension('WEBGL_lose_context')?.loseContext()
 return result
}"""
def state(s):
    v=s.view()
    v.update(s.p.evaluate("""()=>({preferenceSaved:JSON.parse(localStorage.getItem('chem1:renderer3D')??'null'),
            measurement:document.querySelector('#measured')?.innerText?.trim()||'',
            surfaces:document.querySelectorAll('.viewport canvas:not(.overlay)').length})"""))
    return v
def expected(v,mode,engine):
    require(v['surfaces']==1 and v['pixels']>500 and v['touchAction']=='none','画布未就绪，重复或为空')
    require(v['engine']==engine and v.get('preference')==mode,'渲染模式不符')
    require(v.get('pipeline')==('webgl-mesh'if engine=='WebGL'else'raycast-zbuffer'),'渲染管线异常')
    require(v['preferenceSaved']==mode or (mode=='auto'and v['preferenceSaved']is None),'本机偏好与实际读取不同')
def choose(s,mode):
    s.tap('sources');s.tap('choose3d:'+mode)
    s.p.wait_for_function("()=>!document.querySelector('#modal[open]')")
    return state(s)
def read_angle(s):
    s.tap('mv:measure');s.settle()
    x,y,w,h=s.area();b=s.view()
    for u,v in [(.14,.78),(.50,.33),(.86,.78)]:
        px=x-w/2+(b['x0']+u*(b['x1']-b['x0']))*w/320
        py=y-h/2+(b['y0']+v*(b['y1']-b['y0']))*h/200
        s.p.touchscreen.tap(px,py);s.settle()
    return s.p.locator('#measured').inner_text().strip()
def run(o):
    e=Evidence('renderer',o.out,[SRC/'render3d.js',SRC/'lab.js',DIST/'app.js',DIST/'app.css',DIST/'data/models.json'])
    e.data['scope']='实际 Chromium SwiftShader 后端与强制禁用 WebGL 两个新环境。单独创建画布读取后端名称，未篡改上下文或探测值。未使用物理显卡、Windows WARP 或希沃面板。'
    e.data['sessions']=[]
    for request in ('Auto','Canvas'):
        allowed=request=='Auto'
        key='swiftshader'if allowed else'no-webgl'
        with Screen(e,engine=request,size=(1366,768))as s:
            s.route(WATER)
            with case(s,key+'/auto','P0','用空白配置打开 #lab/mol/H2O，读图形设备字符串和首幅画面，触按模型来源。','自动模式使用三维光线求交。软件设备来源可复核，首次打开没有手动偏好。','auto'if allowed else'disabled')as d:
                v=d['initial']=state(s)
                caps=d['capability']=s.p.evaluate(CAPABILITY)
                require(caps['available']==allowed and (not allowed or 'SwiftShader'in (caps.get('driver')or'')),'当前浏览器后端不能证明指定的模拟条件')
                require(v['preferenceSaved']is None,'首次打开带入其他环境的偏好')
                expected(v,'auto','Canvas')
                s.tap('sources');s.settle()
                d['source']=s.p.locator('#modal[open]').inner_text()
                controls=d['controls']=[q for q in s.buttons('#modal [data-act]') if q['act'].startswith('choose3d:')]
                require(len(controls)==3 and all(b['hit']for b in controls),'渲染选择不可点击')
                require(all(x in d['source']for x in ('自动','软件三维','优先 WebGL 2','三维光线求交')),'缺模式标签或未报告实际选择')
            if s.p.locator('#modal[open]').count():s.tap('close')
            with case(s,key+'/change','P1','在水分子上依次选择 H、O、H，拖动旋转，换到优先 WebGL 2、软件三维、自动。','已测角度、旋转姿态和比例保持。禁用 WebGL 时优先 WebGL 回退到三维光线求交。','returned-'+key)as d:
                measured=d['angle']=read_angle(s)
                require('104.5°'in measured,'没有取得实际水分子角度')
                first=d['beforeDrag']=state(s)
                x,y,w,h=s.area()
                s.touch('Start',[(1,x,y)])
                for i in range(1,6):s.touch('Move',[(1,x+13*i,y+7*i)])
                s.touch('End')
                rotated=d['afterDrag']=state(s)
                require(not same(first,rotated),'切换前拖动未改变模型姿态')
                for mode in ('gpu','software','auto'):
                    v=d[mode]=choose(s,mode)
                    gl=allowed and mode=='gpu'
                    expected(v,mode,'WebGL' if gl else 'Canvas')
                    require(v['measurement']==measured,'切换渲染方式丢失测量结果')
                    require(v['projection']==rotated['projection'],'投影模式变化')
                    if gl:
                        require(max(abs(v[a]-rotated[a])for a in ('x0','x1','y0','y1'))<=3 and abs(v['pixels']/rotated['pixels']-1)<.07,'切换前后球体覆盖位置变化')
                    else:require(same(v,rotated),'回到相同引擎后像素变化')
            with case(s,key+'/reload','P1','选择优先 WebGL，重新加载，再选择软件三维并重载，最后恢复自动。','本机保留教师选择，实际能力不足时画面仍可操作。','persistence' if allowed else'fallback')as d:
                for mode in ('gpu','software','auto'):
                    pick=choose(s,mode)
                    s.p.reload(wait_until='domcontentloaded',timeout=60000);s.wait_route(WATER)
                    v=d[mode]=state(s)
                    expected(v,mode,'WebGL'if allowed and mode=='gpu'else'Canvas')
                    require(v['preferenceSaved']==mode,'重新加载后未保留偏好')
                    s.tap('mv:plus');large=state(s)
                    require(large['pixels']>v['pixels']*1.12,'重载后无法放大模型')
                    s.tap('mv:reset');require(same(v,state(s)),'重载后无法复位模型')
            e.record(key+'/network','没有脚本异常、加载失败或外部联网。',dict(failed=s.failed,errors=s.errors,external=s.external),not(s.failed or s.errors or s.external))
        e.data['sessions'].append({k:e.data[k]for k in ('requestedEngine','flags','network','viewport','preference')})
    e.save()
if __name__=='__main__':run(cmdline().parse_args())
