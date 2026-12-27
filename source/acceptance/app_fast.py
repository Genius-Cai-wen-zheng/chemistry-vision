"""Quick touch after ink without a synthetic click or a wait for screenshots."""
from checks import require
from evidence import DIST,cmdline,read,sha,Evidence
from screen import Screen
from app_pen import WATCH,READ,START,END,URL
from touch import case

def run(o):
    html=o.out/'inline-export'/'V02.html';prior=read(o.out/'inline-export.json')
    e=Evidence('app-fast',o.out,[DIST/'app.js',DIST/'app.css',DIST/'data/stage.html',html])
    require(prior['versionAtStart']==e.data['versionAtStart']==prior['versionAtFinish'],'独立 HTML 和授课版构建不同')
    require(next(c['actual']for c in prior['cases']if c['id']=='lab/mol/CH4')['sha256']==sha(html),'甲烷不是同一导出')
    e.data['scope']='从最后一个笔画抬手到触按“完成”之间，不主动等待重绘或拍照。仅发送真实浏览器触控协议，不直接触发 click 或修改课件。'
    with Screen(e,size=(1024,600),engine='Auto')as s:
        for kind in ('app','html'):
            if kind=='app':s.route('lab/mol/CH4')
            else:
                s.ctx.route(URL,lambda r:r.fulfill(path=html))
                s.p.goto(URL,wait_until='domcontentloaded',timeout=60000)
            s.p.locator(START).first.wait_for(state='visible');s.settle(3);s.p.evaluate(WATCH)
            for j in range(1,o.cycles+1):
                key=kind+'/rapid/lab/mol/CH4/'+str(j)
                with case(s,key,'P1','1024×600 的甲烷，批注后在屏幕中部画线，抬起即触按完成。','单次快触结束书写，三维重新可操作。',kind+'-returned'if j==1 else None)as d:
                    mark=s.p.evaluate('window.__inkLog.length')
                    try:
                        s.p.locator(START).first.tap(timeout=9000)
                        s.p.locator('#ink canvas').wait_for(state='visible',timeout=4000)
                        box=d['button']=s.p.locator(END).bounding_box()
                        x=box['x']+box['width']/2;y=box['y']+box['height']/2
                        s.touch('Start',[(1,308,205)])
                        for z in range(1,6):s.touch('Move',[(1,308+z*25,205+z*9)])
                        s.touch('End')
                        s.touch('Start',[(1,x,y)]);s.p.wait_for_timeout(50);s.touch('End')
                        s.settle(3)
                        d['threeFramesAfter']=s.p.evaluate(READ)
                        s.p.wait_for_function('()=>!document.querySelector("#ink canvas")',timeout=3500)
                    finally:
                        d['events']=s.p.evaluate('m=>window.__inkLog.slice(m)',mark)
                        d['final']=s.p.evaluate(READ)
                        presses=[v['at']for v in d['events']if v['target']=='inkTool:end'and v['name']=='pointerdown']
                        releases=[v['at']for v in d['events']if v['target']=='canvas'and v['name']=='pointerup']
                        if presses and releases:d['strokeToButtonMs']=round(presses[-1]-releases[-1],1)
                        d['recap']=[v['name']for v in d['events']if v['target']=='inkTool:end']
                    require(presses and releases and not d['final']['locked'] and not d['final']['online'],'触摸未命中或底层模型仍被锁定')
                print(kind,j,d.get('strokeToButtonMs'),d.get('recap'),d.get('exception','ok'),flush=True)
                if d.get('exception')and s.p.locator('#ink canvas').count():
                    s.p.keyboard.press('Escape');s.settle(2);d['escapeRecovery']=s.p.evaluate(READ)
        e.record('app-fast/network','无外部资源或脚本加载失败。',dict(errors=s.errors,failed=s.failed,external=s.external),not(s.errors or s.failed or s.external))
    e.save()
if __name__=='__main__':
    p=cmdline();p.add_argument('--cycles',type=int,default=6);run(p.parse_args())
