"""Operate the compact standalone HTML produced by inline_export.py with a disconnected Firefox."""
from pathlib import Path
import json
from playwright.sync_api import sync_playwright
from evidence import DIST,SRC,Evidence,read,cmdline,sha
from checks import require
from inline_export import TARGETS
from screen import CANVAS
from touch import same
from portable import difference

LAYOUT="""()=>{
 const boxes=[...document.querySelectorAll('.inline3D button')].map(e=>{
  const r=e.getBoundingClientRect(), x=r.x+r.width/2,y=r.y+r.height/2
  return {act:e.dataset.act,label:e.getAttribute('aria-label')||e.textContent.trim(),w:r.width,h:r.height,
    hit:e.contains(document.elementFromPoint(x,y)), visible:r.x>=-.01&&r.y>=-.01&&r.right<=innerWidth+.01&&r.bottom<=innerHeight+.01}
 })
 const main=document.querySelector('.inline3D'), views=[...main.querySelectorAll('.viewport')]
 return {viewport:[innerWidth,innerHeight],dark:main.classList.contains('inlineDark'),
    online:navigator.onLine,boxes,fonts:document.fonts.status,
    headers:[...main.querySelectorAll('.inlineLabel')].map(e=>[e.title,e.querySelector('b').textContent]),
    gap:Math.min(...views.map(v=>document.querySelector('.inlineTools').getBoundingClientRect().y-v.getBoundingClientRect().bottom)),
    n:views.length,aria:views.map(v=>v.getAttribute('aria-label')),
    size:views.map(v=>[v.clientWidth,v.clientHeight]),
    touch:views.map(v=>getComputedStyle(v.querySelector('canvas')).touchAction),
    hiddenBar:document.querySelector('#visual-controls').getClientRects().length===0,
    lostWidth:document.documentElement.scrollWidth-innerWidth}
}"""
WRAP="""<!doctype html><html lang="zh-CN"><meta charset="utf-8"><title>本机幻灯片 · 嵌入检查</title>
<style>body{margin:0;background:#ddd}nav{height:56px;display:flex;gap:10px}nav button{height:46px}iframe{width:640px;height:360px;border:0;display:block}</style>
<nav><button onclick="send('left')">向左转</button><button onclick="send('reset')">复位</button><button onclick="send('in')">放大</button><button onclick="send('play')">自转</button><button onclick="send('pause')">暂停</button></nav>
<script>let events=[];function send(command){player.contentWindow.postMessage({type:'chemistry-vision/v1',action:'modelControl',command},'*')}
addEventListener('message',e=>{if(e.source===player.contentWindow&&e.data?.type==='chemistry-vision/v1')events.push(e.data.event)})</script>
<iframe id="player" src="V02.html#model?theme=dark&labels=1" title="甲烷" allowfullscreen></iframe></html>"""
def run(o):
    folder=(o.out/'inline-export').resolve();manifest=read(folder/'materials.json')
    files=[folder/m['files']['html']for m in manifest['materials']]
    prior=read(o.out/'inline-export.json')
    e=Evidence('inline-view',o.out,[DIST/'data/stage.html',SRC/'inline3d.js',SRC/'inline3d.css',*files])
    require(prior['versionAtStart']==prior['versionAtFinish']==e.data['versionAtStart'],'必须使用同一版本真实导出')
    require(prior['input']['dist/data/stage.html']==sha(DIST/'data/stage.html'),'导出模板与当前版本不同')
    require([c['actual']['sha256']for c in prior['cases']]==list(map(sha,files)),'独立文件在导出后变化')
    e.data['scope']='Firefox 断网，用 file 协议直接打开交付的 HTML 片段标记与 iframe。嵌入页只从可见画面观测，不注入程序或读取跨域子页内容。'
    out=e.out/e.name;out.mkdir(exist_ok=True)
    wrapper=folder/'inline-iframe.html';wrapper.write_text(WRAP)
    with sync_playwright()as pw:
        b=pw.firefox.launch(headless=True)
        ctx=b.new_context(viewport=dict(width=640,height=360),locale='zh-CN',offline=True,has_touch=True)
        p=ctx.new_page();p.set_default_timeout(12000);e.data['browser']='Firefox '+b.version
        errors=[];external=[];failed=[]
        p.on('request',lambda r:external.append(r.url[:160]) if r.url.startswith(('http:','https:'))else None)
        p.on('pageerror',lambda err:errors.append(str(err)[:300]))
        p.on('requestfailed',lambda r:failed.append([r.url[:80],r.failure]) if r.failure!='NS_BINDING_ABORTED'else None)
        def shot(tag):
            path=out/(tag+'.png');p.screenshot(path=path,timeout=30000)
            return str(path.relative_to(e.out))
        def wait(n=3):
            p.evaluate('n=>new Promise(r=>requestAnimationFrame(function step(){--n?requestAnimationFrame(step):r()}))',n)
        def tap(action):p.locator('[data-act="'+action+'"]').first.tap();wait()
        def view():
            wait()
            return [p.evaluate(CANVAS,'.inlineScenes .viewport:nth-child('+str(i+1)+') canvas:first-child')for i in range(p.locator('.inlineScenes .viewport').count())]
        def goto(i,params):
            p.goto(files[i].as_uri()+'#model'+params,wait_until='domcontentloaded',timeout=60000)
            p.wait_for_selector('.inlineScenes .viewport canvas:first-child')
            p.evaluate('()=>document.fonts.ready.then(()=>true)');wait()
        def put(d,tag,aim,steps,fn,level='P1',pic=False):
            try:fn();ok=True
            except Exception as exc:ok=False;d['exception']=str(exc)[:440];print('failed',tag,d['exception'],flush=True)
            e.record(tag,aim,d,ok,level,steps,shot(tag.replace('/','-'))if pic or not ok else None)
        for i,params in enumerate(['?pairs=1','?theme=dark&labels=1','?style=stick','?pairs=1','?style=space','?theme=dark','',None,'','?theme=dark&labels=1','','']):
            if params is None:continue
            k=TARGETS[i];name=files[i].name+'#model'+params
            d=dict(id=k,url=name);pair=i in (3,10)
            def operate():
                goto(i,params)
                u=d['layout']=p.evaluate(LAYOUT)
                require(not u['online']and u['fonts']=='loaded'and u['hiddenBar'],'未离线或未进入精简模式')
                require(u['dark']==('dark'in params)and u['n']==(2 if pair else 1),'主题或视图数量不符')
                if i==1:require(u['headers']==[['甲烷','CH₄']],'V02 的甲烷化学式不符')
                if k=='lab/solid/SO3-ion':require(u['headers']==[['亚硫酸根','SO₃²⁻']],'亚硫酸根化学式或电荷不符')
                if k=='lab/solid/quartz':require(u['headers']==[['α-石英','SiO₂']],'石英名称或化学式不符')
                if 'pairs'in params:require('孤电子对'in p.locator('.inlineNote').inner_text(),'没有孤电子对提示')
                initial=d['initial']=view()
                require(len(initial)==u['n']and all(v and v['pixels']>45 and v['touchAction']=='none'for v in initial),'无可见模型或手势被浏览器截获')
                tap('mini:left');moved=d['turned']=view()
                require(all(not same(q,r) for q,r in zip(initial,moved)),'无法按钮旋转或双视图未联动')
                tap('mini:in');bigger=d['zoomed']=view()
                require(all(q['pixels']>r['pixels']for q,r in zip(bigger,moved)),'放大无效')
                tap('mini:out');tap('mini:reset')
                d['reset']=view()
                require(all(same(q,r)for q,r in zip(initial,d['reset'])),'复位不正确')
                tap('visualGuide');source=manifest['materials'][i]['source']
                tap('source:'+source)
                p.wait_for_function('()=>document.querySelector(".standImg img")?.naturalWidth>0')
                d['textbook']=source;tap('close')
            put(d,'embedded/'+k,'精简 HTML 仍使用三维画布，可以旋转、放大、复位和打开教材原页。','断网直接打开 '+name+'，点转向、缩放、复位，最后点参考与原书。',operate,'P0',pic=i in (1,3,5,8,9))
            print('embedded',i,flush=True)
        for i in (1,3):
            params='?pairs=1'if i==3 else'?theme=dark&labels=1'
            goto(i,params)
            for w,h in [(320,240),(360,240),(366,260),(480,300),(530,320),(531,320),(640,360),(1024,600),(1366,768)]:
                d=dict(file=files[i].name,resource=TARGETS[i])
                def layout():
                    p.set_viewport_size(dict(width=w,height=h));wait(4)
                    u=d['geometry']=p.evaluate(LAYOUT)
                    require(u['lostWidth']<=1 and u['gap']>=-.5 and all(min(q)>50 for q in u['size']),'画布太小、控制栏覆盖模型或超出窗口')
                    require(len(u['boxes'])==10 and all(q['hit']and q['visible']and q['label']for q in u['boxes']),'精简页按钮不可见或无名称')
                    require(all(min(q['w'],q['h'])>=43.99 for q in u['boxes']),'未达到建议的 44 CSS 像素')
                put(d,'embedded-size/'+TARGETS[i]+'-'+str(w)+'x'+str(h),'画布和十个控制按钮互不遮挡，按钮可命中且不少于建议的 44 CSS px。','打开 '+files[i].name+'#model'+params+'，将窗口调到 '+str(w)+'×'+str(h)+'。',layout,pic=w==360)
        p.set_viewport_size(dict(width=1024,height=600));d={}
        def fullscreen():
            goto(1,'?theme=dark&labels=1&spin=1')
            first=d['spinning']=view()[0];wait(6)
            require(not same(first,view()[0]),'启用自转后没有连续变化')
            tap('mini:toggle');d['pause']=view()[0];wait(8)
            require(same(d['pause'],view()[0]),'暂停后仍在转动')
            tap('mini:reset');initial=view()[0]
            for j in range(2):
                tap('expandModel')
                p.wait_for_selector('#app.lab .viewport')
                d['fullscreen'+str(j)]=p.evaluate('()=>Boolean(document.fullscreenElement)')
                require(p.locator('[data-act="mv:projection"]').count()==1,'未进入完整实验室')
                tap('collapseModel')
                p.wait_for_selector('#app.inline3D .viewport')
                require(p.locator('.inlineScenes .viewport').count()==1,'收起后未回到精简模式')
                tap('mini:reset');require(same(initial,view()[0]),'精简与完整模式切换后无法复位')
            require(d['fullscreen0']and d['fullscreen1'],'本浏览器不能确认进入全屏')
        put(d,'embedded-fullscreen/CH4','自动转动可暂停，完整实验室全屏可展开和返回，连续两次。','打开 V02.html#model?theme=dark&labels=1&spin=1，暂停复位，两次点开完整实验室及返回。',fullscreen,pic=True)
        d={}
        def iframe():
            p.set_viewport_size(dict(width=640,height=416));p.goto(wrapper.as_uri(),timeout=55000)
            p.wait_for_function("()=>events.includes('model')")
            clip=dict(x=0,y=56,width=640,height=360)
            def grab():wait(4);return p.screenshot(clip=clip)
            def run_button(label):p.get_by_text(label,exact=True).click();return grab()
            first=grab()
            d['events']=p.evaluate('()=>events')
            d['turn']=difference(first,run_button('向左转'))
            d['reset']=difference(first,run_button('复位'))
            d['zoom']=difference(first,run_button('放大'))
            run_button('复位');a=run_button('自转');wait(5);d['spin']=difference(a,grab())
            u=run_button('暂停');p.wait_for_timeout(320);d['still']=difference(u,grab())
            require(min(d['turn'],d['zoom'],d['spin'])>500 and max(d['still'],d['reset'])<130,'嵌入页未正确响应播放、暂停、旋转、放大或复位')
        put(d,'embedded-parent/CH4','独立容器收到模型已就绪事件，能通过课堂消息接口旋转、放大、复位、播放及暂停。','离线打开 inline-iframe.html，点外部控制栏。逐次对比嵌入区画面。',iframe,'P0',True)
        d=dict(file=files[7].name)
        def nonmodel():
            p.set_viewport_size(dict(width=1366,height=768))
            p.goto(files[7].as_uri()+'#model',timeout=55000)
            p.wait_for_selector('main[data-visual="demos/organic/56"]')
            require(not p.locator('.inline3D').count(),'把非模型页错判为三维')
            tap('orgStep:2');d['equation']=p.locator('.orgTitle').inner_text()
            require('KOH'in d['equation']and 'CH₂=CH₂↑'in d['equation'],'非模型页操作异常')
        put(d,'embedded-guard/organic56','非三维资源仍打开正确反应课例。','对非三维演示 V08.html 追加 #model 并选择反应式。',nonmodel,'P0')
        e.record('embedded/network','本地依赖完整，无外部请求、加载或脚本异常。',dict(external=external,failed=failed,errors=errors),not(external or failed or errors))
        b.close()
    e.save()
if __name__=='__main__':run(cmdline().parse_args())
