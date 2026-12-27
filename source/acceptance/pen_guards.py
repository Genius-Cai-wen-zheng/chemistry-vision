"""Use unmodified lesson bytes. Exercise quick and delayed taps and cancellation.
No code changes to the tested document. Event observers never consume input.
"""
from checks import require
from evidence import Evidence,cmdline
from lesson_touch import LessonScreen,URL,LESSON,INK,load,inner,drag,VIEW
from touch import case
PEN='nav [data-action="pen"]'
CHOICES=['cancel','outside','mouse','keyboard','fast','wait-500']
def run(o):
    e=Evidence('pen-guards',o.out,[LESSON])
    e.data['scope']='按下和抬起的实际间隔以事件时间为准。屏幕操作用 Chromium 触控模拟，记录 click 是否生成，以按钮是否恰好切换一次和画面实际状态判定。'
    with LessonScreen(e,size=(1024,600),engine='Auto',url=URL)as s:
        for mode in CHOICES:
            load(s,4);frame=inner(s)
            button=s.p.locator(PEN)
            area=button.bounding_box();x=area['x']+area['width']/2;y=area['y']+area['height']/2
            key='examples/polarity.html#p4/'+mode
            label=dict(cancel='触按后收到系统取消',outside='按住后移出按钮再松手',mouse='鼠标单击',keyboard='键盘空格和回车',
                       fast='手指写入后立即轻触收笔',**{'wait-500':'手指写入后约 500 毫秒再收笔'})[mode]
            trace="""()=>{
              window.__penStates=[]
              const b=document.querySelector('nav [data-action=pen]')
              new MutationObserver(events=>{for(const ev of events)
                 window.__penStates.push({at:performance.now(),old:ev.oldValue,current:b.ariaPressed})}).observe(b,{attributes:true,attributeOldValue:true,attributeFilter:['aria-pressed']})
            }"""
            s.p.evaluate(trace)
            with case(s,key,'P1','第 4 页甲烷。'+label+'，记录笔迹、按键状态与触摸事件。','移出或系统取消不应切换。有效操作切换一次，无双重触发。',mode)as a:
                a['method']=mode;a['area']=area
                try:
                    if mode in ('cancel','outside'):
                        s.touch('Start',[(3,x,y)])
                        if mode=='cancel':s.touch('Cancel')
                        else:s.touch('Move',[(3,x+12,y-112)]);s.touch('End')
                        s.settle(4)
                        a['afterCancelled']=s.p.evaluate(INK)
                        require(a['afterCancelled']['writing']=='false','取消或移出仍触发批注')
                    if mode=='mouse':button.click()
                    elif mode=='keyboard':button.focus();button.press('Space')
                    else:
                        s.touch('Start',[(3,x,y)]);s.p.wait_for_timeout(65);s.touch('End')
                    s.p.wait_for_function('()=>document.querySelector("nav [data-action=pen]").ariaPressed==="true"',timeout=3500)
                    s.settle(3)
                    a['armed']=s.p.evaluate(INK)
                    target=frame.locator(VIEW).first.bounding_box()
                    drag(s,target,(-.08,-.21),(.22,-.09))
                    a['drawing']=s.p.evaluate(INK)
                    if mode=='wait-500':s.p.wait_for_timeout(500)
                    if mode=='mouse':button.click()
                    elif mode=='keyboard':button.focus();button.press('Enter')
                    else:
                        s.touch('Start',[(3,x,y)]);s.p.wait_for_timeout(65);s.touch('End')
                    s.settle(4)
                    s.p.wait_for_function('()=>document.querySelector("nav [data-action=pen]").ariaPressed==="false"',timeout=3500)
                    s.p.wait_for_timeout(390)
                    a['saved']=s.p.evaluate(INK)
                    require(a['saved']['gate']and a['saved']['inert']and a['saved']['opaque']>30,'未正常保留笔迹并收笔')
                    require(s.p.evaluate('location.hash')=='#p4','误翻页')
                finally:
                    a['events']=s.p.evaluate('window.__auditPen')
                    a['switches']=s.p.evaluate('window.__penStates.filter(m=>m.old!==m.current)')
                    a['observed']=s.p.evaluate(INK)
                    strokes=[e for e in a['events']if e['name']=='pointerup'and e['target']=='ink']
                    presses=[e for e in a['events']if e['name']=='pointerdown'and e['target']=='pen']
                    if strokes and presses and presses[-1]['at']>strokes[-1]['at']:
                        a['msFromStrokeToFinishPress']=round(presses[-1]['at']-strokes[-1]['at'],1)
                if mode=='cancel':require(any(v['name']=='pointercancel'for v in a['events']),'没有触发真实取消事件')
                require([x['current']for x in a['switches']]==['true','false'],'同一按键触发多次或未响应')
            print('mode',mode,a.get('exception','ok'),flush=True)
        e.record('examples/polarity.html/guards','无联网和脚本异常。',dict(errors=s.errors,failed=s.failed,external=s.external),not(s.errors or s.failed or s.external))
    e.save()
if __name__=='__main__':run(cmdline().parse_args())
