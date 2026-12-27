"""Exercise the exact files in a classroom selection, including touch and external file links.
Windows PowerPoint native interactivity and a physical panel still require local validation.
"""
import json, sys, time
from zipfile import ZipFile
from pathlib import Path
from urllib.parse import urlparse,unquote
from tools.screens import sync_playwright,launch,page
from tools.classroom_pack import target,title,build,sha
from PIL import Image

out=build/'qa'
out.mkdir(exist_ok=True)
summary=json.loads((build/'summary.json').read_bytes())
outer=build/'classroom'
info=json.loads((outer/'课堂索引.json').read_bytes())
report={'zip':summary['sha256'],'browser':[]}
def unpacked():
    assert sha(target.read_bytes())==summary['sha256']
    with ZipFile(target)as z:
        assert len(z.namelist())==summary['files']
        for name in z.namelist():assert z.read(name)==(outer/name).read_bytes()
    for line in (outer/'SHA256SUMS.txt').read_text().splitlines():
        checksum,name=line.split('  ',1)
        assert sha((outer/name).read_bytes())==checksum
    glbs=list(outer.rglob('*.glb'))
    assert len(glbs)==438
    with ZipFile(outer/info['pptx'])as z:
        bysha={sha(p.read_bytes())for p in glbs}
        native=[k for k in z.namelist() if k.lower().endswith('.glb')]
        assert len(native)==7 and all(sha(z.read(k))in bysha for k in native)
    report['glbFiles']=len(glbs)
    report['nativeParts']=len(native)
    print('readback',summary['files'],len(glbs),len(native),flush=True)

def run(browser,engine):
    t=page(browser,1366,768,force_webgl=engine=='webgl')
    c=t.context
    t.set_default_timeout(25000)
    c.set_default_timeout(25000)
    issues=[];records=[];net=[]
    q=dict(engine=engine,version=browser.version,issues=issues,blocked=net,records=records)
    report['browser'].append(q)
    def save():
        (out/'status.json').write_text(json.dumps(report,indent=1,ensure_ascii=False)+'\n')
    loc=(outer/title).resolve().as_uri()if engine=='firefox'else 'https://pack.invalid/'
    def block(r):
        if engine!='firefox'and r.request.url==loc:
            return r.fulfill(path=outer/title,content_type='text/html; charset=utf-8')
        net.append(urlparse(r.request.url).netloc);r.abort()
    def attach(p):
        p.on('pageerror',lambda e:issues.append(str(e)))
        p.on('console',lambda m:issues.append(m.text[:152])if m.type=='error' else None)
    attach(t)
    c.on('page',attach)
    c.set_offline(True)
    if '--pages' in sys.argv:
        from tools.ref_taps import init
        c.add_init_script(init)
    c.route('http**://**/*',block)
    def shot(p,fn):
        path=out/f'{engine}-{fn}.png'
        p.screenshot(path=path,timeout=20000)
        with Image.open(path)as im:
            im.thumbnail((960,600));im.save(path.with_name(path.stem+'-s.png'))
        return path.name
    def action(id):t.locator('[data-act="'+id+'"]').tap()
    def canvas():
        t.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>requestAnimationFrame(r))))')
        encoded=t.locator('#model canvas').first.evaluate('e=>e.toDataURL()')
        assert len(encoded)>2000
        return sha(encoded.encode())
    def layout(w,h):
        t.set_viewport_size(dict(width=w,height=h))
        t.evaluate('window.scrollTo(0,0)')
        t.wait_for_timeout(240)
        d=t.evaluate("""()=>{
        const box=el=>el.getBoundingClientRect()
        const visible=[...document.querySelectorAll('a,button')].filter(x=>x.offsetWidth)
        const cuts=visible.filter(el=>{
          const b=box(el); return b.left<-.5 || b.right>innerWidth+.5 || b.width<43.9 || b.height<43.9 || el.scrollWidth>el.clientWidth+1
        }).map(el=>[el.textContent.slice(0,22),el.dataset.act,box(el).width,box(el).height])
        const hit=visible.filter(el=>{
          const b=box(el)
          if(b.top<0||b.bottom>innerHeight)return false
          return !el.contains(document.elementFromPoint(b.left+b.width/2,b.top+b.height/2))
        }).map(el=>el.textContent.slice(0,16))
        const m=box(document.querySelector('#model')),z=box(document.querySelector('.zoom'))
        return {w:innerWidth,h:innerHeight,overflow:document.documentElement.scrollWidth-innerWidth,
          actions:visible.length,cuts,hit,graphic:[m.width,m.height],overlap:m.right-z.left,
          last:box(document.querySelector('.grid')).bottom}
        }""")
        d['screenshot']=shot(t,f'width-{w}x{h}')
        print(engine,w,d['overflow'],d['last'],d['cuts'],flush=True)
        records.append(d)
        assert not d['cuts'] and not d['hit'] and d['overflow']<=0,d
        assert min(d['graphic'])>140 and d['overlap']<2,d
        if w>=1250 and w/h<=1.81:assert d['last']<=h+1,d
    try:
        t.goto(loc,wait_until='load')
        t.wait_for_selector('#model[data-engine] canvas')
        assert t.locator('#model').get_attribute('data-engine')==('WebGL'if engine=='webgl' else 'Canvas')
        assert t.locator('a[href]').count()>=9
        for dim in ([(1366,768)]if engine=='webgl' else [(1366,768),(1920,1080),(3840,2160),(1280,720),(1024,600),(1024,768),(820,1160),(390,844),(320,640)]):
            layout(*dim)
        t.set_viewport_size(dict(width=1366,height=768))
        t.wait_for_timeout(300)
        for model,number in [('H2O','104.5°'),('CH4','109.5°'),('NH3','106.7°'),('CO2','180.0°')]:
            t.locator('[data-mol="'+model+'"]').tap()
            t.wait_for_selector('#model[data-id="'+model+'"]')
            assert number in t.locator('#formula').inner_text()
            assert t.locator('#model canvas').count()==2
            fingerprint=canvas()
            action('left');left=canvas()
            action('up');up=canvas()
            action('plus');large=canvas()
            assert len(set((fingerprint,left,up,large)))==4
            action('reset');reset=canvas()
            assert reset==fingerprint,(model,reset,fingerprint)
            action('spin');t.wait_for_timeout(480);action('spin')
            assert canvas()!=fingerprint,(engine,model)
            action('reset')
            action('sources')
            assert 'NIST' in t.locator('dialog').inner_text()
            shot(t,'source-'+model)
            action('close')
            records.append(dict(id=model,expectedAngle=number,initial=fingerprint,rotated=left,raised=up,zoomed=large,restored=reset))
        action('full');t.wait_for_function('!!document.fullscreenElement')
        action('full');t.wait_for_function('!document.fullscreenElement')
        for dialog in ['pptx','prepare']:
            action(dialog)
            assert t.locator('#modal').is_visible()
            if dialog=='prepare':
                action('copy')
                assert t.locator('textarea').first.input_value().startswith('请读这份教案')
                t.wait_for_function("()=>document.querySelector('#result').innerText.startsWith('已')",timeout=4000)
                q['copy']=t.locator('#result').inner_text()
                if '手动' in q['copy']:
                    assert t.locator('textarea').first.evaluate('e=>e.selectionStart===0 && e.selectionEnd===e.value.length')
            shot(t,dialog);action('close')
        if engine=='firefox':
            selectors=[('.go a','lesson'),('.shelf','shelf')]
            selectors.extend((f'#activities a:nth-child({i+1})',a['id'])for i,a in enumerate(info['entries']))
            selectors.append(('dialog .link','index'))
            for control,id in selectors:
                if id=='index':action('prepare')
                a=t.locator(control).first
                resource=a.get_attribute('href')
                assert (outer/resource.split('#')[0]).is_file()
                with c.expect_page()as pending:a.click()
                p=pending.value
                p.wait_for_load_state()
                p.wait_for_url(lambda x:unquote(urlparse(x).path).endswith(resource.split('#')[0]))
                result=dict(link=resource,id=id)
                if id=='lesson':p.wait_for_selector('#counter')
                elif id=='index':p.wait_for_selector('#hits')
                else:
                    wanted='lab/mol/CH4' if id=='shelf' else id
                    p.wait_for_function("v=>document.querySelector('main')?.dataset.visual===v",arg=wanted)
                    if 'mol/' in wanted:
                        p.wait_for_selector('#scene0[data-engine] canvas')
                        if wanted.endswith('/NH3'):
                            assert p.locator('.viewport').count()==2
                        p.locator('[data-act="mv:measure"]').tap()
                        assert p.locator('#measured').is_visible()
                    elif 'organic' in id:
                        for n in (0,1,2):
                            p.locator('[data-act="orgStep:'+str(n)+'"]').tap()
                            assert p.locator('[data-act="orgStep:'+str(n)+'"]').get_attribute('aria-pressed')=='true'
                    else:
                        act,key={'demos/motion':('trajPlay','trajAt'),'demos/ions':('mixPlay','mixProgress'),'demos/ph':('phPlay','pHAmount')}[id]
                        def current():
                            return p.locator('#'+key).input_value()
                        def tap():p.locator('[data-act="'+act+'"]').tap()
                        v0=current();tap()
                        p.wait_for_function("a=>document.getElementById(a[0]).value!==a[1]",arg=[key,v0])
                        tap();p.wait_for_timeout(120);frozen=current()
                        p.wait_for_timeout(300)
                        assert current()==frozen
                        result.update(start=v0,paused=frozen)
                p.wait_for_timeout(180)
                result['shot']=shot(p,'open-'+id.replace('/','-'))
                if '--pages' in sys.argv and id.startswith('demos/'):
                    entry=next(a for a in info['entries']if a['id']==id)
                    included=[entry['source'],*entry['pages']]
                    byid={v['id']:v for v in json.loads(Path('dist/data/library.json').read_bytes())['pages']}
                    result['references']=[]
                    def original(ref,action):
                        row=byid[ref]
                        started=time.monotonic()
                        try:
                            p.locator(f'[data-act="{action}"]:visible').first.tap()
                            dialog=p.locator('#modal[open]')
                            p.wait_for_function("""()=>document.querySelector('#modal[open] .standImg img')?.naturalWidth>0""",timeout=7500)
                        except Exception:
                            q['failedReference']=dict(id=id,action=action,ref=ref,events=p.evaluate('window.refTrace?.slice(-24)'))
                            raise
                        elapsed=round((time.monotonic()-started)*1000)
                        img=dialog.locator('.standImg img')
                        locator=f'{row["book"]}/{row["pdf"]}'
                        prefix=f'window.chemPage("{locator}","'
                        js=Path('dist/pages',locator+'.js').read_text()
                        assert js.startswith(prefix) and js.endswith('");')
                        expected=js[len(prefix):-3]
                        actual=img.get_attribute('src')
                        assert expected==actual and f'PDF 第 {row["pdf"]} 页' in dialog.inner_text()
                        item=dict(ref=ref,via=action,pdf=row['pdf'],uriSHA=sha(actual.encode()),elapsedMs=elapsed,
                                  events=p.evaluate('window.refTrace?.slice(-4)'))
                        if id=='demos/ions'and action in ('page:0:58','source:B1-P61'):
                            item['shot']=shot(p,'ions-'+ref)
                        result['references'].append(item)
                        dialog.locator('[data-act=close]').first.tap()
                        dialog.wait_for(state='hidden')
                    for ref in included:
                        p.locator('[data-act=visualGuide]').tap()
                        original(ref,'source:'+ref)
                    actions=p.locator('[data-act^="page:"]:visible').evaluate_all('xs=>xs.map(x=>x.dataset.act)')
                    for act in sorted(set(actions)):
                        _,book,paper=act.split(':')
                        ref=f'B{int(book)+1}-P{paper}'
                        assert ref in included,(id,act,ref)
                        original(ref,act)
                    if id=='demos/ions':assert 'page:0:58'in actions
                records.append(result)
                print(id,resource,flush=True)
                p.close()
                if id=='index':action('close')
                assert t.locator('.hero').is_visible()
                assert not net and not issues,(net,issues)
        assert not net and not issues,(net,issues)
        q['ok']=True
    except Exception as e:
        q.update(ok=False,error=str(e)[:800])
        for i,w in enumerate(c.pages):
            try:shot(w,'fail-'+str(i))
            except Exception:pass
        raise
    finally:
        save();c.close()
if __name__=='__main__':
    unpacked()
    with sync_playwright()as pc:
        for engine in ['firefox','webgl']:
            b=pc.firefox.launch()if engine=='firefox'else launch(pc,True)
            try:run(b,engine)
            finally:b.close()
    print('Classroom ZIP verified locally. No real hardware tested.')
