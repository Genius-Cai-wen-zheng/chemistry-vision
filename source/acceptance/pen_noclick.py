"""A deliberately injected missing compatibility click, isolated from ordinary touch tests.
This test does not edit the HTML. It listens at the top window in capture phase
and blocks only the click corresponding to the final touch of the pen button.
"""
from evidence import Evidence,cmdline
from checks import require
from lesson_touch import LessonScreen,URL,LESSON,INK,load,inner,nav,drag,VIEW
from touch import case

LIMIT=r"""()=>{
 const pen=document.querySelector('nav [data-action=pen]')
 window.__missingTap={blocked:[],delivered:[]}
 const record=e=>({name:e.type,x:e.clientX,y:e.clientY,kind:e.pointerType,at:performance.now(),trusted:e.isTrusted,pressed:pen.ariaPressed})
 window.addEventListener('click',e=>{
   if(!pen.contains(e.target)||e.pointerType!=='touch')return
   window.__missingTap.blocked.push(record(e))
   e.preventDefault()
   e.stopImmediatePropagation()
 },true)
 for(const name of ['pointerdown','pointerup','click'])document.addEventListener(name,e=>{
   if(pen.contains(e.target))window.__missingTap.delivered.push(record(e))
 })
}"""
def run(o):
    e=Evidence('pen-noclick',o.out,[LESSON])
    e.data['scope']='人为故障注入，单列于自然触屏测试之外。触按收笔前，测试监听器在 window 捕获阶段仅屏蔽画笔按钮上的兼容 click。保留浏览器原生触控序列及课件文件。'
    with LessonScreen(e,size=(1024,600),engine='Auto',url=URL)as s:
        for no in (4,5):
            with case(s,'guard/pen/no-click/p'+str(no),'P1',
                '分子极性第 '+str(no)+' 页。触屏打开画笔并写一笔，只拦截画笔按钮的兼容 click，再触屏收笔。',
                '不依赖兼容 click 就能在抬手后结束书写。笔迹保留，三维保护状态正确。','p'+str(no))as d:
                load(s,no);f=inner(s)
                nav(s,'pen');s.p.locator('#ink').wait_for(state='visible',timeout=7000)
                target=f.locator(VIEW).last.bounding_box()
                drag(s,target,(-.08,-.21),(.22,-.09));d['before']=s.p.evaluate(INK)
                require(d['before']['writing']=='true' and d['before']['opaque']>30,'未进入书写或笔迹缺失')
                s.p.evaluate(LIMIT)
                nav(s,'pen')
                s.p.wait_for_timeout(500)
                d['after']=s.p.evaluate(INK)
                d['trace']=s.p.evaluate('window.__missingTap')
                d['injected']=bool(d['trace']['blocked'])
                delivered=d['trace']['delivered']
                require([x['name']for x in delivered]==['pointerdown','pointerup'] and all(x['trusted']and x['kind']=='touch'for x in delivered),'输入条件不符')
                require(d['after']['writing']=='false'and d['after']['gate']and d['after']['inert']and d['after']['opaque']==d['before']['opaque'],'抬手后画笔状态、写入像素或门控不符')
            print(no,d.get('trace'),d.get('exception','ok'),flush=True)
    e.save()
if __name__=='__main__':run(cmdline().parse_args())
