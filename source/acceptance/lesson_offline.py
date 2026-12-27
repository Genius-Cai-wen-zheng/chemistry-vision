"""Offline playback of the actual distributed lesson and its PPTX sidecars.
This does not launch PowerPoint or emulate an actual Seewo device.
"""
from collections import Counter
from pathlib import Path
from zipfile import ZipFile
from tempfile import TemporaryDirectory
from playwright.sync_api import sync_playwright
from checks import require
from lesson_files import HTML,PACKAGE,ENTRIES,document,compact
from evidence import Evidence,DIST,cmdline,read,sha
from panels import SET,norm

ANSWERS={2:['结构式','怎样连接','不能说明','共线'],3:['水流明显','四氯化碳','未见明显偏转'],
4:['109.5°','109°28′'],5:['一对孤电子','三角锥形'],6:['104.5°','107.3°'],
8:['角平分线','不为零'],9:['等长反向','抵消'],11:['正四面体','相互抵消','没有极性']}
ACTIONS={4:['lab/2'],6:['lab/4'],7:['step/10/1'],8:['step/9/1'],9:['step/9/2','step/9/3'],10:['lab/1','step/11/2']}
VIEW=SET.split(' const execute=')[0]+' return read()}'
ACTIVE={1:6,4:2,5:3,6:4,8:6,9:8,11:5}
SIDECARS=[1,2,3,4,5,9,10]
def run(o):
    index=DIST/'data/library.json';lib=read(index);assets={a['id']:a for a in lib['assets']}
    stepFiles={n:DIST/'data/media'/(assets[ENTRIES[n]]['key']+'.steps.json')for n in (9,10,11)}
    e=Evidence('lesson-offline',o.out,[HTML,PACKAGE,index,*stepFiles.values()])
    pages=document()['pages'];stats=Counter()
    e.data['scope']='断网直接打开实际示范课 HTML 及 PPTX 附件。逐页检查教师讲稿、看答案、模型和指定分步。没有模拟 Windows 放映器中的信任弹窗、鼠标或触控驱动。'
    save=e.out/e.name;save.mkdir(exist_ok=True)
    with sync_playwright()as pw:
        b=pw.firefox.launch(headless=True)
        ctx=b.new_context(viewport=dict(width=1366,height=768),locale='zh-CN',offline=True,has_touch=True)
        p=ctx.new_page();p.set_default_timeout(18000);e.data['browser']='Firefox '+b.version
        errors=[];external=[];failed=[]
        p.on('request',lambda r:external.append(r.url[:160])if r.url.startswith(('http:','https:'))else None)
        p.on('pageerror',lambda err:errors.append(str(err)[:240]))
        p.on('requestfailed',lambda r:failed.append([r.url.split('/')[-1][:80],r.failure])if r.failure!='NS_BINDING_ABORTED'else None)
        def shot(tag):
            path=save/(tag+'.png');p.screenshot(path=path,timeout=30000)
            return path.relative_to(e.out).as_posix()
        def button(key,where='nav'):
            p.locator(where+' [data-action="'+key+'"]').first.click()
        def ready(n):
            p.wait_for_function('n=>location.hash==="#p"+n&&!document.querySelector("#page").classList.contains("pageTurn")',arg=n)
            require(p.locator('#counter').inner_text().split('/')[0].strip()==str(n).zfill(2),'导航序号与所在课件不符')
            require(not p.evaluate('navigator.onLine'),'尚未断网')
            require(p.title().startswith(pages[n-1]['title']),'页标题没有跟随步骤变化')
            p.evaluate('()=>document.fonts.ready.then(()=>true)')
        def frame(where):
            child=p.locator(where+' iframe').element_handle().content_frame()
            child.wait_for_function('()=>document.querySelector("main[data-visual]")?.dataset.visual',timeout=30000)
            return child
        def model(f,entry):
            f.wait_for_function('()=>[...document.querySelectorAll(".viewport canvas:first-child")].some(x=>x.width>10&&x.parentElement.dataset.pipeline)')
            data=f.evaluate("""()=>({id:document.querySelector('main')?.dataset.visual,views:[...document.querySelectorAll('.viewport canvas:first-child')].map(c=>[c.width,c.height,c.parentElement.dataset.pipeline])})""")
            require(data['id']==ENTRIES[entry]and all(x[0]>10 and x[1]>10 and x[2]in ('raycast-zbuffer','webgl-mesh')for x in data['views']),'三维模型 ID、视口或绘制链路不符')
            return data
        def steps(f,k,no):
            given=read(stepFiles[k])[no-1];f.wait_for_selector('.exBody')
            value=f.evaluate(VIEW,[])
            require(f.locator('main').get_attribute('data-visual')==ENTRIES[k],'没有打开对应探究示范')
            require(all(norm(value[key])==norm(given[key])for key in ('title','sub','stats')),'指定分步的提示或读数不符')
            return {k:value[k]for k in ('title','sub','stats')}
        def close():
            p.locator('#done').click();p.locator('#dialog').wait_for(state='hidden')
        p.goto(HTML.as_uri()+'#p1',wait_until='domcontentloaded',timeout=90000)
        for n,meta in enumerate(pages,1):
            d=dict(page=n,expectedTitle=meta['title'],source=meta['source'],actions={});ok=True;pic=None
            try:
                if n>1:button('next')
                ready(n);d['title']=p.title();d['text']=p.locator('#page').inner_text()
                if n in ACTIVE:d['model']=model(frame('#page'),ACTIVE[n]);stats['embedded']+=1
                button('notes')
                notes=p.locator('#dialogBody').inner_text()
                d['notes']=notes
                require(all(compact(x)in compact(notes)for x in [meta['source'],*meta['cues']]),'讲稿提示与本页出处不同')
                close()
                if n in ANSWERS:
                    button('show','#page')
                    p.locator('#answer').wait_for(state='visible')
                    d['answer']=p.locator('#answer').inner_text()
                    require(all(x in compact(d['answer'])for x in ANSWERS[n]),'看答案没有说明关键结论')
                    if n==3:require('四氯化碳有毒'in d['text']and '只观察教材图片'in d['text'],'演示缺少毒性及使用限制')
                    stats['answers']+=1
                if n in (1,3,4,5,6,8,9,11,12):pic=shot('page-'+str(n))
                for key in ACTIONS.get(n,[]):
                    button(key,'#page');f=frame('#dialogBody')
                    how,k,*parts=key.split('/');k=int(k)
                    d['actions'][key]=model(f,k)if how=='lab'else steps(f,k,int(parts[0]));stats[how]+=1
                    if n in (4,7,9,10):d['actions'][key]['shot']=shot('page-'+str(n)+'-'+key.replace('/','-'))
                    close();ready(n)
                if n==3:
                    button('goto/11','#page');ready(11);button('goto/3','#page');ready(3)
                    d['branch']='3 → 11 → 3'
                stats['pages']+=1
            except Exception as err:
                d['error']=str(err).replace(str(HTML.parent),'…')[:400];ok=False;print('failed',n,d['error'],flush=True)
                pic=shot('failure-'+str(n))
                if p.locator('#dialog[open]').count():close()
                if p.evaluate('location.hash')!='#p'+str(n):
                    p.goto('about:blank');p.goto(HTML.as_uri()+'#p'+str(n),wait_until='domcontentloaded',timeout=90000)
            e.record('examples/polarity.html#p'+str(n),'讲稿、页码、答案、示范模型和选步与本页一致，返回后仍在原页。',d,ok,'P0',
                     'Firefox 断网以文件方式打开分子极性课件，翻到第 '+str(n)+' 页，点讲稿和本页可用的答案、图解或三维入口，关闭返回。',pic)
            print('lesson',n,dict(stats),flush=True)
        button('next');ready(1)
        e.record('examples/polarity.html#wrap','末页的回到首页按钮能返回第 1 页。',dict(current=p.locator('#counter').inner_text(),title=p.title()))
        with TemporaryDirectory(dir=e.out)as temp,ZipFile(PACKAGE)as z:
            for n in SIDECARS:
                filename='V%02d.html'%n;path=Path(temp)/filename
                path.write_bytes(z.read(filename));d=dict(file=filename,id=ENTRIES[n],sha256=sha(path));ok=True;pic=None
                try:
                    p.goto(path.as_uri(),wait_until='domcontentloaded',timeout=45000)
                    p.wait_for_selector('main[data-visual]')
                    require(not p.evaluate('navigator.onLine'),'浏览器尚未断网')
                    if n<9:d['model']=model(p,n)
                    else:
                        d['selected']=[]
                        for j in (1,2,3)if n==9 else (1,):
                            p.goto(path.as_uri()+'#step='+str(j))
                            p.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r())))')
                            d['selected'].append(steps(p,n,j))
                    if n in (2,9):pic=shot(filename)
                    stats['sidecars']+=1
                except Exception as err:
                    d['error']=str(err).replace(temp,'…')[:340];ok=False;pic=shot('failure-'+filename)
                    print('failed',filename,d['error'],flush=True)
                e.record('examples/powerpoint.zip!/'+filename,'PPTX 配套文件可直接离线打开指定模型或图解。',d,ok,'P0',
                         '将压缩包完整解压到本地目录，Firefox 断网打开 '+filename+'，核查模型或切换到记录的步骤。',pic)
        e.record('lesson/offline','无外部联网请求、未加载资源或浏览器运行错误。',dict(errors=errors,failed=failed,external=external),not(errors or failed or external))
        b.close()
    e.data['inventory']=dict(stats);e.save()
if __name__=='__main__':run(cmdline().parse_args())
