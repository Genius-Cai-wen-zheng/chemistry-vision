"""Physical gesture simulation on the application's own toolbar and an actual exported stage."""
from checks import require
from evidence import DIST,cmdline,read,sha,Evidence
from screen import Screen
from lesson_touch import drag
from touch import case
URL='http://127.0.0.1:3547/ink-control.html'
START='[data-act="ink"]'
END='[data-act="inkTool:end"]'
WATCH=r"""()=>{
 window.__inkLog=[]
 for(const name of ['pointerdown','pointerup','pointercancel','lostpointercapture','click'])document.addEventListener(name,e=>{
   const target=e.target.closest('[data-act="ink"],#ink canvas,#inkbar button')
   if(target)window.__inkLog.push({name,target:target.dataset.act||'canvas',at:performance.now(),kind:e.pointerType||'',
         x:e.clientX,y:e.clientY,trusted:e.isTrusted})
 },true)
}"""
READ=r"""()=>{
 const c=document.querySelector('#ink canvas');let pixels=0
 if(c)for (const a=c.getContext('2d').getImageData(0,0,c.width,c.height).data,i={n:3};i.n<a.length;i.n+=4)if(a[i.n]>90)pixels++
 return {open:!!c,pixels,locked:document.querySelector('main')?.inert,online:navigator.onLine,id:document.querySelector('main')?.dataset.visual}
}"""
def run(o):
    html=o.out/'inline-export'/'V02.html';prior=read(o.out/'inline-export.json')
    e=Evidence('app-pen',o.out,[DIST/'app.js',DIST/'app.css',DIST/'data/stage.html',html])
    require(prior['versionAtStart']==e.data['versionAtStart']==prior['versionAtFinish'],'独立 HTML 和授课版构建不同')
    require(next(c['actual']for c in prior['cases']if c['id']=='lab/mol/CH4')['sha256']==sha(html),'甲烷不是同一导出')
    e.data['scope']='与 12 页课件的外层画笔分开。检查主应用和独立 HTML 实验室内的批注，保留笔迹像素与真实浏览器触控事件。'
    with Screen(e,size=(1024,600),engine='Auto')as s:
        for kind in ('app','html'):
            if kind=='app':s.route('lab/mol/CH4')
            else:
                s.ctx.route(URL,lambda r:r.fulfill(path=html))
                s.p.goto(URL,wait_until='domcontentloaded',timeout=60000)
            s.p.locator(START).first.wait_for(state='visible');s.settle(4);s.p.evaluate(WATCH)
            for j in range(1,o.cycles+1):
                key=kind+'/ink/lab/mol/CH4/'+str(j)
                with case(s,key,'P1','主界面甲烷或实际导出 V02.html。触按批注，在分子画面划线后尽快触按“完成”。','单次触摸进入、单次触摸结束。画笔画布关闭，三维视图不再被锁定。',kind+'-returned'if j==1 else None)as d:
                    mark=s.p.evaluate('window.__inkLog.length')
                    try:
                        s.p.locator(START).first.tap(timeout=9000);s.p.locator('#ink canvas').wait_for(state='visible',timeout=4000)
                        area=s.p.locator('#ink canvas').bounding_box()
                        drag(s,area,(-.22,-.18),(.12,-.06))
                        d['drawn']=s.p.evaluate(READ)
                        require(d['drawn']['pixels']>100 and d['drawn']['locked']and not d['drawn']['online'],'批注未留下笔迹或底层三维仍可操作')
                        if j==1:d['before']=s.snapshot(kind+'-before')
                        d['button']=s.p.locator(END).bounding_box()
                        s.p.locator(END).tap(timeout=7000);s.settle(3)
                        d['threeFramesAfter']=s.p.evaluate(READ)
                        s.p.wait_for_function('()=>!document.querySelector("#ink canvas")',timeout=3500)
                        d['after']=s.p.evaluate(READ)
                        require(not d['after']['locked'],'结束后主画面未解锁')
                    finally:
                        d['events']=s.p.evaluate('m=>window.__inkLog.slice(m)',mark)
                        d['final']=s.p.evaluate(READ)
                        presses=[v['at']for v in d['events']if v['target']=='inkTool:end'and v['name']=='pointerdown']
                        releases=[v['at']for v in d['events']if v['target']=='canvas'and v['name']=='pointerup']
                        if presses and releases:d['strokeToButtonMs']=round(presses[-1]-releases[-1],1)
                        d['recap']=[v['name']for v in d['events']if v['target']=='inkTool:end']
                print(kind,j,d.get('strokeToButtonMs'),d.get('recap'),d.get('exception','ok'),flush=True)
                if d.get('exception'):
                    if s.p.locator('#ink canvas').count():
                        s.p.keyboard.press('Escape');s.settle(2)
                        d['escapeRecovery']=s.p.evaluate(READ)
        e.record('app-pen/network','无外部资源或脚本加载失败。',dict(errors=s.errors,failed=s.failed,external=s.external),not(s.errors or s.failed or s.external))
    e.save()
if __name__=='__main__':
    p=cmdline();p.add_argument('--cycles',type=int,default=10);run(p.parse_args())
