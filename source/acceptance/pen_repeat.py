"""Repeated direct touch audit of write / finish on the untouched release sample."""
from checks import require
from evidence import Evidence,cmdline
from lesson_touch import LessonScreen,URL,LESSON,INK,load,inner,nav,drag,VIEW
from touch import case

def run(o):
    e=Evidence('pen-repeat',o.out,[LESSON])
    e.data['scope']='每页 10 轮写入、收笔、恢复与清除。本组保留浏览器的 pointerdown、pointerup、click 序列及三个回调帧后的状态，不能据此推断真机手指反馈。'
    with LessonScreen(e,size=(1024,600),engine='Auto',url=URL)as s:
        for page,side in [(4,0),(5,1)]:
            load(s,page)
            f=inner(s)
            for n in range(1,11):
                key=f'examples/polarity.html/p{page}/cycle{n}'
                steps='1024×600，进入第 '+str(page)+' 页。手指转动三维模型，点批注，触屏划线，点收笔，观察批注门控和三维锁定。再进入批注，清空并收笔。'
                with case(s,key,'P1',steps,'写入和收笔每次均生效，隐藏入口出现，清除后可以恢复转动。',f'p{page}-cycle{n}'if n in (1,10)else None)as a:
                    begin=s.p.evaluate('window.__auditPen.length')
                    try:
                        r=f.locator(VIEW).nth(side).bounding_box()
                        drag(s,r,(-.08,-.01),(.13,.09))
                        nav(s,'pen');s.p.locator('#ink').wait_for(state='visible',timeout=7000)
                        drag(s,r,(-.08,-.21),(.22,-.09))
                        a['afterDrawing']=s.p.evaluate(INK)
                        nav(s,'pen');a['threeFramesAfterTap']=s.p.evaluate(INK)
                        s.p.wait_for_function('()=>document.querySelector("nav [data-action=pen]").ariaPressed==="false"',timeout=3500)
                        a['saved']=s.p.evaluate(INK)
                        require(a['saved']['gate']and a['saved']['inert']and a['saved']['opaque']>30,'收笔结果或门控异常')
                        nav(s,'pen');s.p.locator('#ink').wait_for(state='visible',timeout=7000)
                        nav(s,'clear');nav(s,'pen')
                        s.p.wait_for_function('()=>document.querySelector("#ink").hidden',timeout=3500)
                        a['done']=s.p.evaluate(INK)
                        require(a['done']['writing']=='false'and not a['done']['inert'],'清除后没有退出画笔')
                    finally:a['events']=s.p.evaluate('i=>window.__auditPen.slice(i)',begin)
                    # Chromium may legally omit a compatibility click after a drag.
                    # Require all trusted press/release pairs and the real state
                    # transitions above. Keep click count as evidence, not a gate.
                    a['compatibilityClicks']=sum(v['name']=='click'and v['target']=='pen'and v['trusted']for v in a['events'])
                    for name in ('pointerdown','pointerup'):
                        require(sum(v['name']==name and v['target']=='pen'and v['trusted']and v['kind']=='touch'for v in a['events'])==4,'触摸事件未按预期到达 '+name)
                if 'exception'in a:
                    # Keep the first failing state and screenshot, then reopen
                    # the same page to avoid cascading the failed previous state.
                    load(s,page);f=inner(s)
                print(page,n,a.get('exception','ok'),flush=True)
        e.record('examples/polarity.html/repeat','无联网和脚本异常。',dict(errors=s.errors,failed=s.failed,external=s.external,served=s.served),not (s.errors or s.failed or s.external))
    e.save()
if __name__=='__main__':run(cmdline().parse_args())
