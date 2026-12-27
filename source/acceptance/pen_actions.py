"""The lesson's browser file mode, keyboard alternatives and interrupted touches."""
from playwright.sync_api import sync_playwright
from evidence import Evidence,cmdline
from checks import require
from lesson_touch import LessonScreen,URL,LESSON,INK,load,VIEW,inner
from touch import case

PEN='nav [data-action="pen"]'
def run(o):
    e=Evidence('pen-actions',o.out,[LESSON])
    e.data['scope']='用多点触摸按键、滑出、返回，检查是否误操作或翻页。另用 Firefox 断网原文件，触摸画笔按钮并实际写入，核查鼠标和键盘的替代输入。'
    with LessonScreen(e,size=(1024,600),engine='Auto',url=URL)as s:
        load(s,4);f=inner(s);button=s.p.locator(PEN)
        box=button.bounding_box();x=box['x']+box['width']/2;y=box['y']+box['height']/2
        for name in ['two','leave-return','twice']:
            desc={'two':'一指按住批注，第二指触到页面空白处，双指抬起','leave-return':'按住批注移出，返回按钮再抬起','twice':'连续触按同一按钮两次'}[name]
            with case(s,'examples/polarity.html#p4/pen-'+name,'P1',desc+'，再点一次批注，检查能否继续。','双指和滑出不误开。两次单指按键恰好切换两次，留在第 4 页。',name)as d:
                mark=s.p.evaluate('window.__auditPen.length')
                try:
                    s.touch('Start',[(1,x,y)])
                    if name=='two':
                        s.touch('Start',[(1,x,y),(2,705,471)])
                    if name=='leave-return':
                        s.touch('Move',[(1,x,y-122)]);s.touch('Move',[(1,x,y)])
                    s.touch('End')
                    if name=='twice':
                        s.settle(2);d['first']=s.p.evaluate(INK)
                        require(d['first']['writing']=='true','第一次触按没有进入书写')
                        s.touch('Start',[(1,x,y)]);s.touch('End')
                    s.settle(4);s.p.wait_for_timeout(400);d['after']=s.p.evaluate(INK)
                    require(d['after']['writing']=='false'and s.p.evaluate('location.hash')=='#p4','误开批注或误翻页')
                    button.tap();s.settle(3);d['resumed']=s.p.evaluate(INK)
                    require(d['resumed']['writing']=='true','不能再次进入批注')
                    s.p.keyboard.press('Escape');s.settle(3)
                    require(s.p.evaluate(INK)['writing']=='false','无法退出')
                finally:
                    d['events']=s.p.evaluate('m=>window.__auditPen.slice(m)',mark)
                    if s.p.evaluate(INK)['writing']=='true':s.p.keyboard.press('Escape')
            print('Chromium',name,d.get('exception','ok'),flush=True)
        e.record('pen-actions/chromium','浏览器没有联网、资源缺失或运行异常。',dict(errors=s.errors,failed=s.failed,external=s.external),not(s.errors or s.failed or s.external))
    with sync_playwright()as pw:
        b=pw.firefox.launch(headless=True);e.data['fileBrowser']='Firefox '+b.version
        ctx=b.new_context(viewport=dict(width=1024,height=600),offline=True,has_touch=True,locale='zh-CN')
        p=ctx.new_page();p.set_default_timeout(18000)
        errors=[];external=[];failed=[]
        p.on('pageerror',lambda err:errors.append(str(err)[:210]))
        p.on('request',lambda r:external.append(r.url[:160])if r.url.startswith(('http:','https:'))else None)
        p.on('requestfailed',lambda r:failed.append([r.url.split('/')[-1][:80],r.failure])if r.failure!='NS_BINDING_ABORTED'else None)
        for n in (4,5):
            d=dict(page=n);ok=True
            try:
                p.goto('about:blank')
                p.goto(LESSON.as_uri()+'#p'+str(n),wait_until='domcontentloaded',timeout=90000)
                p.locator('#counter').wait_for()
                p.wait_for_function('()=>!document.querySelector("#page").classList.contains("pageTurn")')
                f=p.locator('#page iframe').element_handle().content_frame()
                area=f.locator(VIEW).last.bounding_box(timeout=40000)
                require(not p.evaluate('navigator.onLine'),'浏览器未断网')
                p.evaluate("""()=>{
                   window.__press=[]
                   for(const name of ['pointerdown','pointerup','pointercancel','click','keydown'])document.addEventListener(name,e=>{
                     const el=e.target.closest('[data-action=pen]')
                     if(el)window.__press.push({name,kind:e.pointerType,at:performance.now(),trusted:e.isTrusted,key:e.key})},true)
                }""")
                pen=p.locator(PEN);pen.tap()
                p.locator('#ink').wait_for(state='visible')
                x=area['x']+area['width']*.42;y=area['y']+area['height']*.34
                p.mouse.move(x,y);p.mouse.down();p.mouse.move(x+72,y+40,steps=6);p.mouse.up()
                d['drawn']=p.evaluate(INK);pen.tap()
                p.wait_for_function('()=>document.querySelector("nav [data-action=pen]").ariaPressed==="false"',timeout=3500)
                d['saved']=p.evaluate(INK)
                require(d['saved']['inert']and d['saved']['gate']and d['saved']['opaque']>30,'收笔后未保存笔迹和三维锁定')
                path=e.out/e.name/('firefox-p'+str(n)+'.png');p.screenshot(path=path)
                pen.focus();pen.press('Space')
                require(p.evaluate(INK)['writing']=='true','空格没有进入书写')
                pen.focus();pen.press('Enter');p.wait_for_timeout(350);d['keys']=p.evaluate(INK)
                require(d['keys']['writing']=='false'and d['keys']['gate'],'回车没有结束书写')
                p.locator('.inkGate').first.click()
                d['hidden']=p.evaluate(INK);require(not d['hidden']['inert'],'隐藏批注后模型没有解锁')
                d['events']=p.evaluate('window.__press')
            except Exception as err:
                d['error']=str(err)[:275];ok=False;path=e.out/e.name/('failure-firefox-p'+str(n)+'.png');p.screenshot(path=path)
            e.record('examples/polarity.html#p'+str(n)+'/firefox','断网直接开课件，双次触摸能进入和结束书写，鼠标可写入，键盘切换正常，隐藏后模型解锁。',d,ok,'P1',
                     'Firefox 直接打开文件，切到第 '+str(n)+' 页。触屏点批注，鼠标拖动写一笔，轻触收笔，按空格和回车再试，点隐藏。',path.relative_to(e.out).as_posix())
            print('Firefox',n,d.get('error','ok'),flush=True)
        e.record('pen-actions/firefox','浏览器没有联网、资源缺失或运行异常。',dict(errors=errors,failed=failed,external=external),not(errors or failed or external))
        b.close()
    e.save()
if __name__=='__main__':run(cmdline().parse_args())
