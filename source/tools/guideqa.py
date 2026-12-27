"""Verify lecture context after changing modes and inside explanation dialogs.

Uses only public browser controls in the actual offline HTML from export_materials.
Firefox reads file URLs directly. Chromium receives the identical document via
one in-memory route. No external requests or model account are required.
"""
import argparse, asyncio, hashlib, json, re
from pathlib import Path
from tempfile import TemporaryDirectory
from tools.personalqa import prepare
from tools.screens import launch, page, sync_playwright
from tools.session import chem

def digest(body):
    return hashlib.sha256(body).hexdigest()

# Each help modal is opened from the corresponding standalone resource.
hidden = {
    'demos/ions': ('precipHelp', ['B3-P120']),
    'demos/balance': ('eqNote', ['B3-P85', 'B3-P87']),
    'table': ('eInfo', ['B2-P14', 'B4-P21']),
    'demos/cell': ('cellExplain', ['B3-P14', 'B3-P24']),
    'demos/cell/electrolysis': ('cellExplain', ['B3-P14', 'B3-P24']),
    'demos/ph': ('phNote', ['B3-P135']),
}
switches = {
    'demos/ions': [('demoNav:cell','demos/cell'),('cellTab:electrolysis','demos/cell/electrolysis'),
                   ('demoNav:motion','demos/motion'),('demoNav:ions','demos/ions')],
    'demos/cell': [('cellTab:electrolysis','demos/cell/electrolysis'),('cellTab:battery','demos/cell')],
    'demos/cell/electrolysis': [('cellTab:battery','demos/cell'),('cellTab:electrolysis','demos/cell/electrolysis')],
    'demos/motion': [('trajectory:'+str(i),'demos/motion'+('/'+str(i) if i else '')) for i in [1,2,3,4,0]],
    'demos/organic/2': [('orgAt:5','demos/organic/5'),('orgAt:2','demos/organic/2')],
    'board/0': [('useEq:4','board/4'),('useEq:0','board/0')],
    'explore/x1-origins': [],
}
targets=list(dict.fromkeys([*hidden,*switches,'lab/mol/H2O']))
doc=json.loads(Path('dist/data/library.json').read_bytes())
assets={x['id']:x for x in doc['assets']}
pages={p['id']:p for p in doc['pages']}

def image_data(ref):
    p=pages[ref]
    key='%s/%s'%(p['book'],p['pdf'])
    text=Path('dist/pages',key+'.js').read_text()
    prefix='window.chemPage("'+key+'","'
    assert text.startswith(prefix+'data:image/webp;base64,') and text.endswith('");')
    return text[len(prefix):-3]

async def export(folder):
    prepare(folder)
    async with chem(folder) as call:
        res=await call('export_materials',title='复核教学参考和课堂切换',visuals=targets,visualFormats=['html'])
        d=Path(res['folder'])
        assert d.is_relative_to(folder)
        return {m['id']:d/m['files']['html'] for m in json.loads((d/'materials.json').read_bytes())['materials']}

def run(browser,engine,files,options):
    out=options.out/engine
    out.mkdir(parents=True,exist_ok=True)
    results=dict(version=browser.version,app=digest(Path('dist/app.js').read_bytes()),
                 stage=digest(Path('dist/data/stage.html').read_bytes()),
                 catalog=digest(Path('dist/data/library.json').read_bytes()),
                 checks=[],errors=[],exported={})
    p=page(browser,1366,768)
    p.set_default_timeout(18000)
    p.on('pageerror',lambda e: results['errors'].append([identifier,'PageError',str(e)[:140]]))
    p.context.set_offline(True)
    def block(route):
        if engine=='chromium' and route.request.url==testURL:
            return route.fulfill(status=200,content_type='text/html;charset=utf-8',body=data)
        results['errors'].append([identifier,'external',route.request.url[:65]])
        route.abort()
    p.context.route('**/*',block)

    def record(key,expected,actual,shot=False):
        i=len(results['checks'])+1
        r=dict(visual=identifier,case=key,expected=expected,actual=actual,ok=expected==actual)
        if not r['ok']:results['errors'].append([identifier,key])
        if shot or not r['ok']:
            name=f'proof-{i:03d}.png'
            p.screenshot(path=out/name)
            r['screen']=name
        results['checks'].append(r)
    def button(act):
        return p.locator('[data-act="'+act+'"]:visible').first
    def tap(act):
        button(act).tap()
    def close():
        if p.locator('#modal[open]').count():
            p.locator('#modal[open] [data-act=close]').first.tap()
            p.locator('#modal[open]').wait_for(state='detached')
    def guide(ref):
        spec=assets[ref]
        p.wait_for_function("k=>document.querySelector('main').dataset.visual===k",arg=ref)
        top=p.locator('#visual-controls b').first.text_content()
        record('title/'+ref,spec['name'],top)
        if ref.startswith('demos/'):
            attached={assets[identifier]['source'],*assets[identifier].get('additional',[])}
            visible=p.locator('main [data-act^="page:"]:visible').evaluate_all("""els=>els.map(el=>[
                el.dataset.act, el.innerText.includes('定位'), el.scrollWidth <= el.clientWidth+1])""")
            for act,marker,fit in visible:
                book,paper=map(int,act.split(':')[1:])
                key='B%d-P%d'%(book+1,paper)
                record('direct/'+ref+'/'+key,[key not in attached,True],[marker,fit],
                       key not in attached and ref in ('demos/cell','demos/cell/electrolysis'))
        tap('visualGuide')
        dlg=p.locator('#modal[open]')
        refs=dlg.locator('[data-act^="source:"]').evaluate_all('els=>els.map(x=>x.dataset.act.slice(7))')
        title=dlg.locator('h3').first.text_content()
        body=dlg.inner_text()
        record('reference/'+ref,dict(title=spec['name'],tip=True,source=True),
               dict(title=title,tip=spec['tip'] in body,source=spec['source'] in refs),
               identifier=='demos/cell' and ref.endswith('electrolysis'))
        if ref!=identifier and ('source:'+spec['source'] != 'source:'+assets[identifier]['source']):
            btn=button('source:'+spec['source'])
            if btn.count():
                attached=spec['source'] in [assets[identifier]['source'],*assets[identifier].get('additional',[])]
                record('locator-label/'+ref,not attached,'定位' in btn.inner_text())
        close()
    def scan_modal(act,ref):
        p.locator('main [data-act="'+act+'"]:visible').first.tap()
        book,paper=map(int,re.fullmatch(r'B(\d+)-P(\d+)',ref).groups())
        p.locator(f'#modal[open] [data-act="page:{book-1}:{paper}"]').first.tap()
        image=p.locator('#modal[open] .standImg img')
        actual=dict(opened=False)
        if image.count():
            image.evaluate("i=>i.decode()")
            src=image.get_attribute('src')
            page_no=pages[ref]['pdf']
            ok=f'PDF 第 {page_no} 页' in p.locator('#modal[open] .modalHead').inner_text()
            actual=dict(opened=True,uriSHA=digest(src.encode()),pdf=page_no if ok else None)
        record('help/'+act+'/'+ref,dict(opened=True,uriSHA=digest(image_data(ref).encode()),pdf=pages[ref]['pdf']),actual,
               ref in ['B2-P14','B3-P120','B3-P85'])
        close()
    def reset_page():
        tap('visualGuide')
        tap('source:'+assets[identifier]['source'])
        img=p.locator('#modal[open] .standImg img')
        img.evaluate("i=>i.decode()")
        p.wait_for_function("document.querySelector('.standImg img').style.width.length>0")
        def appearance():
            return img.evaluate("i=>[i.style.width,i.style.height,i.style.transform]")
        old=appearance()
        tap('paperZoom:in')
        tap('paperZoom:rot')
        record('zoom-and-rotate',True,appearance()!=old)
        tap('paperZoom:reset')
        record('restore-image',old,appearance(),True)
        close()
    for i,identifier in enumerate(targets):
        path=files[identifier]
        data=path.read_bytes()
        results['exported'][identifier]=digest(data)
        testURL='https://fixture.invalid/visual-'+str(i)+'.html'
        try:
            p.goto(path.as_uri() if engine=='firefox' else testURL)
            guide(identifier)
            if identifier in hidden:
                act,refs=hidden[identifier]
                for ref in refs:scan_modal(act,ref)
            if identifier=='demos/ions':reset_page()
            if identifier=='table':
                for m,ref in zip(['cat','block','r','en','ie'],[16,18,21,26,23],strict=True):
                    tap('metric:'+m)
                    record('metric/'+m,True,button('page:3:'+str(ref)).count()>0)
            for act,ref in switches.get(identifier,[]):
                tap(act)
                guide(ref)
            if identifier=='board/0':
                p.locator('#eq').fill('H2 + O2 -> H2O')
                record('manual-input',True,'原课参考' in button('visualGuide').inner_text())
                tap('initial')
                guide(identifier)
            if identifier=='explore/x1-origins':
                tap('exPrev:1')
                now=p.locator('main').get_attribute('data-visual')
                assert now!=identifier and now in assets
                guide(now)
                tap('initial')
                guide(identifier)
        except Exception as e:
            record('exception','none',str(e)[:180])
        (out/'result.json').write_text(json.dumps(results,ensure_ascii=False,indent=1)+'\n')
        print(engine,identifier,len(results['checks']),len(results['errors']),flush=True)
    p.close()
    return results['errors']

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,default=Path('work/guide-qa'))
    parser.add_argument('--engines',nargs='+',choices=['firefox','chromium'],default=['firefox','chromium'])
    options=parser.parse_args()
    failures=[]
    with TemporaryDirectory(dir=Path('work').resolve()) as tmp:
        files=asyncio.run(export(Path(tmp)))
        assert set(files)==set(targets)
        with sync_playwright() as api:
            for engine in options.engines:
                b=api.firefox.launch() if engine=='firefox' else launch(api,False)
                try:failures.extend(run(b,engine,files,options))
                finally:b.close()
    if failures:raise AssertionError(failures[:10])

if __name__=='__main__':
    main()
