"""True file://, offline Firefox. Exercise exported HTML and embed/link transport from the PPTX test batch."""
import time
from pathlib import Path
from playwright.sync_api import sync_playwright
from evidence import BASE,DIST,read,sha,dump,cmdline,Evidence
from checks import require
from screen import CANVAS
from touch import same

WRAPPER='''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><title>本地课堂回环测试</title>
<style>body{margin:0;font-family:sans-serif}nav{display:flex;height:52px;gap:.7rem;align-items:center;padding-inline:.6rem}button{height:44px;padding-inline:1.2rem;border:1px solid #07998a;border-radius:8px;background:white;color:#114658;font-size:18px}iframe{border:0;width:100vw;height:calc(100vh - 52px);display:block}</style>
<nav><button onclick="player.src='V01.html'">水分子</button><button onclick="player.src='V03.html'">分子碰撞</button>
<button onclick="player.contentWindow.postMessage({type:'chemistry-vision/v1',action:'reset'},'*')">回到初始画面</button>
<button onclick="player.contentWindow.postMessage({type:'chemistry-vision/v1',action:'guide'},'*')">教学参考</button></nav>
<iframe id="player" allowfullscreen src="V01.html" title="离线演示" onload="this.dataset.file=this.src.split('/').pop();this.dataset.load=Number(this.dataset.load||0)+1"></iframe></html>'''
# Inspect the displayed pixels of the embedded HTML. File origins may
# be opaque, so we use no iframe DOM handles or script injection.
def difference(a,b):
    from PIL import Image,ImageChops
    import io
    imgs=[Image.open(io.BytesIO(x)).convert('RGB')for x in (a,b)]
    counts=ImageChops.difference(*imgs).convert('L').histogram()
    return sum(counts[12:])
def run(o):
    folder=(o.batch or o.out/'presentation').resolve()
    materials=read(folder/'materials.json')['materials']
    files=[folder/m['files']['html']for m in materials]
    e=Evidence('portable',o.out,[*files,DIST/'app.js',DIST/'app.css',DIST/'index.html'])
    out=e.out/e.name;out.mkdir(exist_ok=True)
    e.data['scope']='Firefox 新建离线环境，通过 file:// 读取本地页面。应用之外的网络请求无权限、无替换。只测试桌面浏览器和本地 HTML，不代表实际课桌距离或希沃联动。'
    wrapper=folder/'iframe-test.html';wrapper.write_text(WRAPPER)
    with sync_playwright()as pw:
        start=time.perf_counter();browser=pw.firefox.launch(headless=True)
        ctx=browser.new_context(viewport=dict(width=1366,height=768),locale='zh-CN',offline=True)
        page=ctx.new_page();page.set_default_timeout(13000);e.data['browser']='Firefox '+browser.version
        errors=[];external=[];failed=[]
        page.on('request',lambda r:external.append(r.url[:160]) if r.url.startswith(('http:','https:'))else None)
        page.on('pageerror',lambda err:errors.append(str(err)[:400]))
        page.on('requestfailed',lambda r:failed.append((r.url[:130],r.failure)) if r.failure!='NS_BINDING_ABORTED'else None)
        wait=lambda s:s.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))')
        view=lambda s:s.evaluate(CANVAS,'.viewport canvas:first-child')
        hit=lambda frame,act:frame.locator('[data-act="'+act+'"]').first.click()
        def shot(tag):
            p=out/(tag+'.png');page.screenshot(path=p)
            return str(p.relative_to(e.out))
        for idx,(m,f) in enumerate(zip([{'id':'lab/mol/H2O'}]+materials,[DIST/'index.html']+files)):
            k=m['id'];d=dict(file=f.name);ok=True
            step='断网以 Firefox 打开 '+f.name+(' #'+k if idx==0 else '')+'，测试画面、操作和复位。'
            try:
                page.goto(f.as_uri()+('#'+k if not idx else ''),wait_until='domcontentloaded',timeout=55000)
                page.wait_for_selector('main[data-visual="'+k+'"]');wait(page)
                d.update(page.evaluate('()=>({online:navigator.onLine,protocol:location.protocol,fonts:document.fonts.status})'))
                require(not d['online']and d['protocol']=='file:','离线文件访问不成立')
                if k.startswith('lab/'):
                    first=view(page);d['initial']=first
                    if not idx:d['coldToModelMs']=round((time.perf_counter()-start)*1000,2)
                    require(first and first['pixels']>200 and first['meanRGB']>15,'无模型')
                    hit(page,'mv:plus');wait(page);d['zoom']=view(page);require(d['zoom']['pixels']>1.1*first['pixels'],'不能放大')
                    hit(page,'mv:reset');wait(page);require(same(first,view(page)),'复位失败')
                    if k.endswith('/C6H6'):require('离域' in page.locator('.detail').inner_text(),'苯的离域提示缺失')
                elif k in ('demos/ions','demos/motion'):
                    require('微观示意'in page.locator('main').inner_text(),'标注缺失')
                    play,slider=('mixPlay','#mixProgress')if k=='demos/ions'else('trajPlay','#trajAt')
                    hit(page,play);page.wait_for_function('s=>document.querySelector(s).valueAsNumber>0',arg=slider)
                    hit(page,play);d['pause']=page.locator(slider).input_value();wait(page)
                    require(d['pause']==page.locator(slider).input_value(),'暂停无效')
                    hit(page,'initial');wait(page);require(page.locator(slider).input_value()=='0','复位未归零')
                elif k.startswith('demos/organic/'):
                    hit(page,'orgStep:2');d['equation']=page.locator('.orgTitle').inner_text()
                    require('CH₂=CH₂↑'in d['equation'] and 'KOH'in d['equation'] and 'KBr'in d['equation'],'离线导出未同步修正')
                elif k.startswith('board/'):
                    hit(page,'bstep:2');d['equation']=page.locator('.bigEq').inner_text()
                    require('AgCl↓'in d['equation'] and 'Cl⁻'in d['equation'],'板书显示错误')
                if idx:
                    d['imageRefCount']=page.evaluate("()=>Object.keys(JSON.parse(document.querySelector('#visual-data').textContent).images).length")
                    hit(page,'visualGuide');hit(page,'source:'+m['source']);wait(page)
                    page.wait_for_function("()=>document.querySelector('.standImg img')?.naturalWidth>0")
                    d['originalSize']=page.locator('.standImg img').first.evaluate('img=>[img.naturalWidth,img.naturalHeight]')
                    if idx==5:d['pdfEvidence']=shot('original')
                    hit(page,'close')
            except Exception as ex:
                ok=False;d['error']=str(ex)[:500];print('failed',k,d['error'],flush=True)
            e.record(('file/' if not idx else 'HTML/')+k,'本地可用，模型或反应正确，导出 HTML 可复位或查关联原页。',d,ok,'P0',step,shot('item-'+str(idx)))
        d={};ok=True
        try:
            # Ground mouse coordinates in the same HTML opened by itself at
            # the exact viewport of this test wrapper. Also record initial
            # pixels for an independent comparison with the real iframe.
            clips={};initial={};buttons={};d['controls']={}
            page.set_viewport_size(dict(width=1366,height=716))
            for i,act in ((0,'mv:plus'),(2,'trajPlay')):
                page.goto(files[i].as_uri())
                page.wait_for_selector('.viewport canvas:first-child')
                wait(page)
                ctl=page.locator('[data-act="'+act+'"]').first
                box=ctl.bounding_box();label=ctl.inner_text()
                buttons[act]=(box['x']+box['width']/2,52+box['y']+box['height']/2)
                d['controls'][act]=dict(label=label,xy=buttons[act])
                crop={k:round(v)for k,v in page.locator('.viewport canvas:first-child').first.bounding_box().items()}
                initial[i]=page.screenshot(clip=crop);clips[i]={**crop,'y':crop['y']+52}
                require(crop['height']>=120 and crop['width']>=200,'授课画布太小')
                if i==0:
                    hit(page,'visualGuide');wait(page)
                    page.wait_for_selector('#modal[open]')
                    guide=page.screenshot()
            d['regions']=clips
            page.set_viewport_size(dict(width=1366,height=768))
            page.goto(wrapper.as_uri())
            def take(i):
                wait(page)
                return page.screenshot(clip=clips[i])
            def frame(i,label=None):
                start=time.perf_counter()
                index=len(d.get('navigations',[]))+1
                if label:page.get_by_text(label,exact=True).click()
                file=files[i].name
                page.wait_for_function("p=>player.dataset.file===p[0]&&Number(player.dataset.load)===p[1]",arg=[file,index],timeout=30000)
                seen=take(i)
                pixels=difference(seen,initial[i])
                d.setdefault('navigations',[]).append(dict(id=materials[i]['id'],file=file,loadEvent=index,loadMs=round((time.perf_counter()-start)*1000,1),diffPixels=pixels))
                require(pixels<150,'与同尺寸独立页面初始画面不同')
                return seen
            a=frame(0)
            page.mouse.click(*buttons['mv:plus']);d['zoomChange']=difference(take(0),a)
            require(d['zoomChange']>1000,'嵌入页放大无响应')
            page.get_by_text('回到初始画面').click()
            d['resetDiff']=difference(a,take(0));require(d['resetDiff']<150,'消息复位无效')
            d['trips']=[]
            for i in range(3):
                first=frame(2,'分子碰撞')
                page.mouse.click(*buttons['trajPlay'])
                for _ in range(10):
                    changed=difference(first,take(2))
                    if changed>1000:break
                require(changed>1000,'嵌入演示没有播放')
                page.mouse.click(*buttons['trajPlay'])
                paused=take(2)
                page.wait_for_timeout(350)
                still=difference(paused,take(2))
                t=dict(movedPixels=changed,pausedFromStart=difference(paused,first),pausedChange350ms=still)
                d['trips'].append(t)
                require(still<150 and t['pausedFromStart']>1000,'嵌入演示暂停未维持中间帧')
                if i==0:d['proof']=shot('iframe-motion')
                returned=frame(0,'水分子');t['returnedDiff']=difference(a,returned)
                require(t['returnedDiff']<150,'返回模型未复位')
            page.get_by_text('教学参考').click();wait(page)
            page.wait_for_timeout(300)
            d['guideDiff']=difference(guide,page.screenshot(clip=dict(x=0,y=52,width=1366,height=716)))
            require(d['guideDiff']<2000,'教学参考画面与独立页不同')
        except Exception as ex:ok=False;d['error']=str(ex)[:380]
        e.record('HTML/iframe','嵌入水，按钮放大，外层复位，切换碰撞页播放暂停并返回，往返三次后开教学参考。',d,ok,'P0',
               '断网打开 iframe-test.html，按上述顺序操作。',shot('iframe-back'))
        e.record('offline/file','无外部网络、脚本异常或本地加载错误。',dict(external=external,errors=errors,failed=failed),not(external or errors or failed))
        browser.close()
    e.save()
if __name__=='__main__':
    p=cmdline();p.add_argument('--batch',type=Path);run(p.parse_args())
