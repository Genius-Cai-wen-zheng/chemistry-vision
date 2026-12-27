"""Open exported HTML in a clean offline browser and verify every scoped textbook image."""
from inspect_upgrade import *
from browser_local import local_page,expect
from lxml import html
from PIL import ImageChops,ImageStat
import fitz,re,math

def luminance(pic):
    return pic.convert('L').resize((300,424),Image.Resampling.LANCZOS)
def correlation(a,b):
    x=ImageStat.Stat(a)
    y=ImageStat.Stat(b)
    diff=ImageStat.Stat(ImageChops.difference(a,b)).rms[0]
    return round((x.stddev[0]**2+y.stddev[0]**2+(x.mean[0]-y.mean[0])**2-diff**2)/(2*x.stddev[0]*y.stddev[0]),5)
def reference(app,key):
    book,paper=map(int,key[1:].split('-P'))
    n=paper+(7 if book==2 else 6)
    source=(app/f'pages/{book}/{n}.js').read_text()
    packed=re.search(r'data:image/webp;base64,([a-zA-Z0-9+/=]+)',source).group(1)
    raw=base64.b64decode(packed,validate=True)
    with Image.open(io.BytesIO(raw)) as img:
        img.load()
        dims=img.size
        gray=luminance(img)
    pdf=next((app/'books').glob(f'*-{book:02}.pdf'))
    with fitz.open(pdf) as doc:
        page=doc[n-1]
        canvas=page.get_pixmap(matrix=fitz.Matrix(1.6,1.6),colorspace=fitz.csGRAY,alpha=False)
        thumb=luminance(Image.frombytes('L',(canvas.width,canvas.height),canvas.samples))
    return dict(data=packed,info=dict(source=key,paper=paper,pdf=n,pixels=list(dims),
        sha256=hashlib.sha256(raw).hexdigest(),correlationWithOriginalPdf=correlation(gray,thumb)))

def current_heading(page,key,title):
    expect(page.locator('#app')).to_have_attribute('data-visual',key,timeout=45000)
    expect(page.locator('#visual-controls b').first).to_have_text(title,timeout=45000)
    assert page.title()==title+' · 化学视界',page.title()
def direct_page(page,source,images,menu=None):
    book,number=map(int,source[1:].split('-P'))
    pdf=number+(7 if book==2 else 6)
    if menu:
        page.locator('[data-act="'+menu+'"]').first.click()
    holder='#modal ' if menu else '#app '
    button=page.locator(holder+'[data-act="page:'+str(book-1)+':'+str(number)+'"]').first
    expect(button).to_be_visible(timeout=25000)
    button.click()
    picture=page.locator('#modal .standImg img')
    expect(picture).to_be_visible(timeout=25000)
    picture.evaluate('(img)=>img.decode()')
    assert picture.get_attribute('src')==images[source]
    title=page.locator('#modal .modalHead h2').inner_text()
    assert '第 '+str(number)+' 页' in title and 'PDF 第 '+str(pdf)+' 页' in title
    page.locator('#modal [data-act="close"]').click()
    expect(page.locator('#modal')).not_to_be_visible()
    print('Direct route',menu or 'cell teaching note',source,title,flush=True)
    return dict(menu=menu or 'electrolysis explanation',page=source,title=title,exactImageMatch=True)
def cross_cell(page,original,original_title,images):
    choices={'demos/cell':('battery','双液铜锌原电池'),'demos/cell/electrolysis':('electrolysis','电解熔融氯化钠')}
    if original not in choices:return
    other=next(key for key in choices if key!=original)
    tab,title=choices[other]
    current_heading(page,original,original_title)
    page.locator('[data-act="cellTab:'+tab+'"]').click()
    current_heading(page,other,title)
    direct=direct_page(page,'B3-P25',images) if tab=='electrolysis' else None
    page.locator('[data-act="visualGuide"]').first.click()
    expect(page.locator('#modal .prose h3').first).to_have_text(title)
    ids=page.locator('#modal [data-act^="source:"]').evaluate_all('(els)=>els.map(e=>e.dataset.act.slice(7))')
    primary,other_pages=TARGETS[other]
    assert ids==[primary,*other_pages],ids
    page.locator('#modal [data-act="originalGuide"]').click()
    expect(page.locator('#modal .prose h3').first).to_have_text(original_title)
    expect(page.locator('#modal .modalHead h2')).to_have_text('原课参考')
    page.locator('#modal [data-act="close"]').click()
    expect(page.locator('#modal')).not_to_be_visible()
    current_heading(page,other,title)
    page.locator('#visual-controls [data-act="initial"]').click()
    current_heading(page,original,original_title)
    print('Switched and returned',original,other,original,flush=True)
    return dict(current=other,title=title,guideHeadingMatches=True,referenceOrder=ids,
                originalGuideHeadingMatches=True,returnedTo=original,switchedElectrolysis=direct)
def main(profile,out):
    _,app,_=setup(profile)
    refs={key:reference(app,key) for key in sorted({x for main,more in TARGETS.values() for x in [main,*more]})}
    print('Original PDF correlations',[(k,r['info']['correlationWithOriginalPdf']) for k,r in refs.items()],flush=True)
    assert min(r['info']['correlationWithOriginalPdf'] for r in refs.values())>.85
    reports=[]
    errors=[]
    with local_page(profile) as (page,version,denied):
        page.on('pageerror',lambda exc:errors.append(str(exc)[:150]))
        for case in read(profile.folder/'batches.json'):
            file=Path(case['file'])
            assert file.parent.parent==profile.area/'备课素材' and sha(file)==case['sha256']
            data=file.read_text()
            tree=html.fromstring(data)
            assert not [s for s in tree.xpath('//script/@src|//img/@src|//link/@href|//iframe/@src') if not s.startswith(('data:','blob:'))]
            asset=json.loads(tree.xpath('//script[@id="visual-data"]/text()')[0])
            key=case['demo']
            primary,other=TARGETS[key]
            ids=[primary,*other]
            assert asset['asset']['id']==key and asset['asset']['source']==primary and asset['asset']['additional']==other
            state_count=len(asset.get('states') or [])
            assert state_count=={'demos/balance':6,'table':0}.get(key,5) and sorted(asset['images'])==sorted(ids)
            for ident in ids:
                assert asset['images'][ident]=='data:image/webp;base64,'+refs[ident]['data']
            page.goto('about:blank')
            page.set_content(data,wait_until='load',timeout=150000)
            print('Loaded offline',key,flush=True)
            opened=[]
            for ident in ids:
                info=refs[ident]['info']
                page.locator('[data-act="visualGuide"]').first.click()
                buttons=page.locator('#modal [data-act^="source:"]')
                expect(buttons).to_have_count(len(ids),timeout=30000)
                expect(page.locator('#modal .prose h3').first).to_have_text(asset['asset']['name'])
                assert buttons.evaluate_all('(els)=>els.map(e=>e.dataset.act.slice(7))')==ids
                button=page.locator('#modal [data-act="source:'+ident+'"]')
                label=button.inner_text().strip()
                assert str(info['paper']) in label
                assert '定位' not in label
                button.click()
                picture=page.locator('#modal .standImg img')
                expect(picture).to_be_visible(timeout=60000)
                picture.evaluate('(img)=>img.decode()')
                assert picture.evaluate('(img)=>[img.naturalWidth,img.naturalHeight]')==info['pixels']
                assert picture.get_attribute('src')==asset['images'][ident]
                title=page.locator('#modal .modalHead h2').inner_text()
                assert 'PDF' in title and str(info['pdf']) in title and str(info['paper']) in title
                width=picture.bounding_box()['width']
                assert width>120
                page.locator('[data-act="paperZoom:in"]').click()
                page.wait_for_function('(x)=>document.querySelector("#modal .standImg img").getBoundingClientRect().width > x*1.12',arg=width)
                page.locator('[data-act="paperZoom:reset"]').click()
                page.locator('#modal [data-act="close"]').click()
                expect(page.locator('#modal')).not_to_be_visible()
                opened.append(dict(source=ident,title=title,imageDecoded=True,exactImageMatch=True,zoom=True))
                print('Decoded and zoomed',key,ident,flush=True)
            extra={'demos/ions':('B3-P120','precipHelp'),'demos/balance':('B3-P85','eqNote'),
                   'table':('B2-P14','eInfo'),'demos/cell/electrolysis':('B3-P25',None)}
            direct=None
            if key in extra:
                source,menu=extra[key]
                direct=direct_page(page,source,asset['images'],menu)
            cross=cross_cell(page,key,asset['asset']['name'],asset['images'])
            reports.append(dict(visual=key,primary=primary,additional=other,htmlSha256=sha(file),embeddedPages=len(ids),
                standaloneStates=state_count,opened=opened,switchCheck=cross,directRoute=direct))
    assert not errors and not denied,(errors,denied)
    assert len(reports)==5 and sum(len(r['opened']) for r in reports)==19 and len(refs)==16
    routes=[x['directRoute'] for x in reports if x['directRoute']]
    routes.extend(x['switchCheck']['switchedElectrolysis'] for x in reports if (x['switchCheck'] or {}).get('switchedElectrolysis'))
    assert len(routes)==5 and all(x['exactImageMatch'] for x in routes)
    save(out,dict(manifest=NEW,browser=version,additionalRoutesChecked=len(routes),offlineInMemory=True,externalRequests=len(denied),pageErrors=len(errors),
        referenceImages=[v['info'] for v in refs.values()],exports=reports,imagesOpened=19,ok=True))
if __name__=='__main__':
    signal.alarm(1560)
    main(*get_options())
