"""Build the two-page classroom guide with real R51 recordings and source assertions."""
from pathlib import Path
from base64 import b64encode, b64decode
from zipfile import ZipFile
import json
import hashlib
import argparse
from io import BytesIO
import posixpath
from xml.etree import ElementTree as XML
import fitz
from tools.screens import launch, sync_playwright


def check_embeds(pptx, assets):
    index={asset['sha256']:asset['id'] for asset in assets}
    results=[]
    wanted={1:['H2O'],4:['CH4'],5:['CH4','NH3'],6:['H2O','NH3'],11:['CCl4']}
    with ZipFile(BytesIO(pptx)) as z:
        for page in range(1,13):
            r=XML.fromstring(z.read(f'ppt/slides/_rels/slide{page}.xml.rels'))
            rels={x.attrib['Id']:x.attrib['Target'] for x in r if x.get('TargetMode')!='External'}
            xml=XML.fromstring(z.read(f'ppt/slides/slide{page}.xml'))
            found=[]
            for n in xml.iter('{http://schemas.microsoft.com/office/drawing/2017/model3d}model3d'):
                embed=n.attrib['{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed']
                f=posixpath.normpath('ppt/slides/'+rels[embed])
                assert f.startswith('ppt/media/') and f.endswith('.glb')
                h=hashlib.sha256(z.read(f)).hexdigest()
                key=index[h]
                found.append(key)
                results.append(dict(page=page,relationship=embed,file=f,sha256=h,id=key))
            assert sorted(found)==sorted('lab/mol/'+k for k in wanted.get(page,[]))
    return results


def mesh_capture(reports, folder):
    folder.mkdir(exist_ok=True,parents=True)
    target=(reports/'models/distance/Measure-Review.html').resolve()
    url='https://teacher-handout.invalid/'
    with sync_playwright()as wp:
        b=launch(wp,False)
        t=b.new_page(viewport=dict(width=1440,height=810),has_touch=True)
        t.context.set_offline(True)
        errors=[]
        t.on('pageerror',lambda e:errors.append(str(e)))
        def local(req):
            if req.request.url==url and req.request.method=='GET':
                return req.fulfill(path=target, content_type='text/html;charset=utf-8')
            errors.append(req.request.url)
            req.abort()
        t.context.route('**/*',local)
        t.goto(url+'#lab/mol/CH4',wait_until='domcontentloaded',timeout=60000)
        def wait(mode):
            t.wait_for_selector('#mesh canvas[data-id="lab/mol/CH4"][data-busy="false"][data-mesh="'+mode+'"]')
            el=t.locator('#mesh canvas')
            assert el.get_attribute('data-renderer')=='glb-indexed-zbuffer'
            assert el.get_attribute('data-pose')=='0.000000 0.000000 0.000000 1.000000'
            return b64decode(el.evaluate('c=>c.toDataURL().split(",")[1]'))
        initial=wait('solid')
        assert initial==(reports/'models/distance/recording/canvas-methane.png').read_bytes()
        t.locator('[data-act=grid]').tap()
        photo=wait('grid')
        assert initial!=photo and not errors
        (folder/'canvas-grid.png').write_bytes(photo)
        t.screenshot(path=folder/'methane-grid.png')
        b.close()


def build(reports, output):
    def read(name):
        return json.loads((reports / name).read_bytes())
    def sha(b):
        return hashlib.sha256(b).hexdigest()
    content = Path(__file__).with_suffix('.html').read_text()
    source = json.loads(Path('dist/data/library.json').read_bytes())
    p = next(v for v in source['pages'] if v['id'] == 'B4-P44')
    assert p['pdf'] == 50 and str(p['paper']) == '44'
    assert all(f in p['text'] for f in ('104.5°', '107.3°', '2-1-10'))
    a = read('models/distance/source/world.json')
    checks = {'lab/mol/H2O':104.5, 'lab/mol/NH3':106.7, 'lab/mol/CH4':109.5}
    for key, expected in checks.items():
        hit = next(v for v in a['assets'] if v['id'] == key)
        assert round(hit['angleDegrees'], 1) == expected
    package = reports / 'classroom/ChemistryVision-Classroom.zip'
    with ZipFile(package) as archive:
        assert '00-打开化学视界.html' in archive.namelist()
        for f in ['甲烷旋转.mp4','V02.html','V04.html','互动课件.html','分子的空间结构与极性.pptx']:
            assert '课件/' + f in archive.namelist()
        pptx = archive.read('课件/分子的空间结构与极性.pptx')
        native = check_embeds(pptx,a['assets'])
        brief = archive.read('课件/上课前请读.txt').decode()
        assert '第 4 页　 V02.html　甲烷' in brief and '第 6 页　 V04.html　水与氨' in brief
        exact = archive.read('三维/ChemistryVision-3D.html')
        assert sha(exact) == a['summary']['library']
        assert all(t.encode() in exact for t in ('保存互动网页','三维文件 GLB','保存与取材','侧视','转回'))
    out = output
    out.mkdir(parents=True, exist_ok=True)
    stem = out / 'Teacher-3D'
    entries = {}
    images = {
        'front':'models/distance/measure/browser/webgl/1366-H2O-single-front.png',
        'side':'models/distance/measure/browser/webgl/1366-H2O-single-side.png',
        'lesson':'classroom/r51/zip/firefox-open-lesson.png',
        'mesh':'classroom/r51/guide/canvas-grid.png',
        'methane':'models/distance/recording/canvas-methane.png',
    }
    for code, name in images.items():
        image = ((out/'canvas-grid.png') if code=='mesh' and (out/'canvas-grid.png').exists() else reports/name).read_bytes()
        entries[name] = sha(image)
        field = '{{' + code + '}}'
        assert content.count(field)==1 and image.startswith(b'\x89PNG')
        content = content.replace(field, 'data:image/png;base64,' + b64encode(image).decode())
    assert '{{' not in content
    stem.with_suffix('.html').write_text(content)
    with sync_playwright() as api:
        browser = launch(api, False)
        p = browser.new_page()
        p.context.set_offline(True)
        p.emulate_media(media='print')
        p.set_content(content)
        p.evaluate("async()=>{await document.fonts.ready;await Promise.all(Array.from(document.images,i=>i.decode()))}")
        sizes = p.locator('article').evaluate_all("""els=>els.map(el=>{
          const box = target=>target.getBoundingClientRect()
          const main=box(el.querySelector('section')), end=box(el.querySelector('footer'))
          return {height:el.scrollHeight-el.clientHeight,width:el.scrollWidth-el.clientWidth,
            gap:end.top-main.bottom,safe:box(el).bottom-end.bottom,
            count:el.querySelectorAll('img').length}
        })""")
        print(sizes,flush=True)
        p.pdf(path=stem.with_suffix('.pdf'), prefer_css_page_size=True,
              print_background=True, tagged=True)
        browser.close()
    with fitz.open(stem.with_suffix('.pdf')) as doc:
        print('pages',len(doc))
        phrases=[['104.5°','正视','侧视','107.3°','106.7°'],['甲烷','V04.html','GLB','Kimi Work','109.5°']]
        clips=[]
        for n, page in enumerate(doc):
            text=page.get_text().replace('\n','')
            seen=[frag in text for frag in phrases[n]] if n < 2 else []
            assert '\ufffd' not in text
            clips.append({'page':n+1,'matches':seen,'images':len(page.get_image_info())})
            page.get_pixmap(matrix=fitz.Matrix(1.6,1.6)).save(out/f'proof-{n+1}.png')
        print(clips,flush=True)
        assert len(doc)==2 and all(all(entry['matches']) for entry in clips)
        assert [item['images'] for item in clips]==[2,3]
        assert all(not o['width'] and not o['height'] and o['gap']>=7 and o['safe']>=33 for o in sizes)
    meta=dict(library=a['summary']['library'],images=entries,build=a['summary']['build'],
              pptx=sha(pptx),native=native,recording='Chromium offline, intercepted response of exact local HTML',
              page='B4-P44',modelChecks=checks,sizes=sizes,checks=clips,
              html=sha(stem.with_suffix('.html').read_bytes()),pdf=sha(stem.with_suffix('.pdf').read_bytes()))
    (out/'guide.json').write_text(json.dumps(meta,ensure_ascii=False,indent=1)+'\n')


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--reports',type=Path,default=Path('../reports'))
    cli.add_argument('--out',type=Path,default=Path('work/teacher-3d'))
    cli.add_argument('--capture',action='store_true')
    opt=cli.parse_args()
    if opt.capture:mesh_capture(opt.reports,opt.out)
    build(opt.reports,opt.out)
