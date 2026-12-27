"""Exercise the shipped one-file lab without an internet connection.

Firefox opens local files directly. Chromium receives the very same exported
bytes through a closed URL fixture (managed Chromium can forbid file: pages).
All model interactions use public controls and the actual rendered canvas.
"""
import hashlib
import json
import os
import sys
from pathlib import Path
from PIL import Image
from tools.screens import launch, page, sync_playwright
from tools.measurementqa import geometry, target

out=Path('work/model-pack/qa')
out.mkdir(exist_ok=True,parents=True)
source=Path('output/ChemistryVision-3D.html').resolve()
manifest=json.loads(Path('work/model-pack/catalog.json').read_bytes())
geometries=json.loads(Path('dist/data/models.json').read_bytes())
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
assert sha(source)==manifest['sha256']
report={'stamp':manifest['stamp'],'file':source.name,'sha256':sha(source),'tests':[]}
def record():
    (out/'browser.json').write_text(json.dumps(report,ensure_ascii=False,indent=1)+'\n')
def exercise(b,name,w=1366,h=768,smoke=False):
    t=page(b,w,h,force_webgl=name=='webgl')
    c=t.context
    t.set_default_timeout(30000)
    host='https://shelf.invalid/'
    paths={host:source}
    blocked=[];errors=[]
    checkpoints=[]
    tag=f'{name}-{w}'
    case={'engine':name,'version':b.version,'size':[w,h],'transport':'file' if name=='firefox' else 'intercepted exact bytes','blocked':blocked,'errors':errors,'checks':checkpoints}
    report['tests'].append(case)
    t.on('pageerror',lambda e:errors.append(str(e)))
    def serve(r):
        if r.request.url in paths and name!='firefox':
            return r.fulfill(path=paths[r.request.url],content_type='text/html; charset=utf-8')
        blocked.append(r.request.url[:120])
        r.abort()
    c.route('http**://**/*',serve)
    c.set_offline(True)
    def navigate(path,visual):
        uri=path.resolve().as_uri()
        if name!='firefox':
            uri=host if path==source else host+'review.html'
            paths[uri]=path
        t.goto(uri,wait_until='domcontentloaded')
        ready(visual)
    def ready(visual):
        t.wait_for_function("v=>document.querySelector('main').dataset.visual===v&&document.querySelector('#scene0[data-engine] canvas')",arg=visual)
        t.wait_for_timeout(460)
        assert not errors,(visual,errors)
        real=t.locator('#scene0').get_attribute('data-pipeline')
        assert t.locator('#scene0').get_attribute('data-engine')==('WebGL' if name=='webgl' else 'Canvas')
        checkpoints.append(dict(view=visual,pipeline=real))
    def action(act,within=''):
        t.locator(within+'[data-act="'+act+'"]').first.tap()
    def snap(label):
        file=out/f'{tag}-{label}.png'
        t.screenshot(path=file)
        with Image.open(file)as im:
            im.thumbnail((960,620));im.save(file.with_name(file.stem+'-s.png'))
        checkpoints.append(dict(file=file.name,sha256=sha(file)))
    def canvas_hash():
        t.wait_for_timeout(300)
        # Capture the raw drawing buffer. The CSS ground shadow outside the
        # canvas can differ by one quantisation step after recomposition.
        raw=t.locator('#scene0 canvas').first.evaluate('e=>e.toDataURL().split(",")[1]')
        from base64 import b64decode
        data=b64decode(raw)
        assert len(data)>2500
        return hashlib.sha256(data).hexdigest()
    def save(act):
        with t.expect_download(timeout=40000) as ev:
            action(act,'#modal ')
        d=ev.value
        assert Path(d.suggested_filename).name==d.suggested_filename
        p=out/(tag+'-'+d.suggested_filename)
        d.save_as(p)
        checkpoints.append(dict(download=d.suggested_filename,sha256=sha(p),bytes=p.stat().st_size))
        return p
    def material(id,i):
        item=manifest['assets'][id]
        if 'file' in item:
            p=save('getBinary:'+str(i))
            assert sha(p)==item['sha256'],id
        else:
            assert t.locator('#modal [data-act^="getBinary"]').count()==0
        p=save('getData:'+str(i))
        content=json.loads(p.read_bytes())
        assert content['geometry']==geometries[id] and content['id']==id
        assert content['source']==item['source'] and content.get('sha256')==item.get('sha256')
    def controls():
        info=t.evaluate('''()=>{
          const list=[...document.querySelectorAll('header button')].map(b=>{
            const r=b.getBoundingClientRect();return [b.dataset.act,r.x,r.right,r.width,r.height,b.scrollWidth-b.clientWidth]
          }).filter(b=>b[3])
          return {buttons:list, overflow:document.documentElement.scrollWidth-innerWidth}
        }''')
        assert info['overflow']<=1,info
        for button,x,right,width,height,cut in info['buttons']:
            assert x>=-1 and right<=w+1 and width>=43.9 and height>=43.9 and cut<=1,info
        checkpoints.append(info)
    try:
        navigate(source,'lab/mol/CH4')
        snap('methane')
        controls()
        action('fileInfo')
        snap('menu')
        assert t.locator('#modal').evaluate('d=>d.scrollWidth<=d.clientWidth+1')
        if smoke:
            assert t.locator('[data-act=saveEntry]').count()==1
            action('close','#modal ')
            action('mv:fine')
            action('rotateStep:0:up')
            action('mv:reset')
            case['ok']=True
            return
        material('lab/mol/CH4',0)
        action('close','#modal ')
        original=canvas_hash()
        action('mv:fine');action('rotateStep:0:left')
        rotated=canvas_hash()
        action('mv:plus')
        enlarged=canvas_hash()
        assert len({original,rotated,enlarged})==3
        action('mv:reset')
        restored=canvas_hash()
        assert original==restored,(original,restored)
        action('mv:spin')
        t.wait_for_timeout(750)
        action('mv:spin')
        spun=canvas_hash()
        assert original!=spun
        checkpoints.append(dict(initial=original,turned=rotated,zoom=enlarged,reset=restored,spin=spun))
        action('lib')
        t.locator('#modelSearch').fill('H2O')
        action('model:H2O','#modal ')
        ready('lab/mol/H2O')
        action('mv:measure')
        t.wait_for_timeout(300)
        box=t.locator('#scene0 canvas').first.bounding_box()
        points=geometry('lab/mol/H2O',3)
        answer=[]
        for i,field in zip([2,1,3],['H·','95.8 pm','104.5°']):
            t.touchscreen.tap(*target(box,points,i))
            t.wait_for_timeout(190)
            line=t.locator('#measured').inner_text()
            assert field in line,(field,line,box)
            answer.append(line)
        snap('measured')
        checkpoints.append(dict(measured=answer))
        action('mv:reset')
        action('mv:compare');t.locator('#modelSearch').fill('氨')
        action('other:NH3','#modal ')
        pair='lab/mol/H2O/NH3'
        ready(pair)
        action('fileInfo')
        material('lab/mol/H2O',0);material('lab/mol/NH3',1)
        saved=save('saveEntry')
        assert 'shelf-script' in saved.read_text()
        navigate(saved,pair)
        assert t.locator('.viewport').count()==2
        snap('saved')
        action('sources')
        assert 'NIST' in t.locator('#modal').inner_text()
        action('close','#modal ')
        action('domain:solid')
        ready('lab/solid/NaCl')
        action('repeat:2')
        t.wait_for_timeout(350)
        snap('solid')
        action('fileInfo')
        material('lab/solid/NaCl',0)
        action('close','#modal ')
        action('domain:cloud')
        ready('lab/cloud/1s')
        action('cut:cut')
        t.wait_for_timeout(350)
        snap('orbital')
        action('fileInfo')
        material('lab/cloud/1s',0)
        action('close','#modal ')
        action('domain:mol')
        ready('lab/mol/CH3CH2OH')
        t.locator('.sideBody [data-act^="page:"]').first.tap()
        assert 'B4-P53' in t.locator('#modal').inner_text()
        action('close','#modal ')
        action('help','header ')
        action('credits','#modal ')
        assert manifest['stamp']['sceneVersion'] in t.locator('#modal').inner_text()
        assert not errors and not blocked,(errors,blocked)
        case['ok']=True
    except Exception as err:
        case['failure']=str(err)[:600];case['ok']=False
        try:snap('fault')
        except Exception:pass
        raise
    finally:
        if errors or blocked:case['ok']=False
        print(tag,case.get('ok'),len(checkpoints),flush=True)
        record();c.close()

if __name__=='__main__':
    with sync_playwright()as pc:
        for name in os.environ.get('SHELF_BROWSERS','firefox software webgl').split():
            b=pc.firefox.launch()if name=='firefox' else launch(pc,name=='webgl')
            exercise(b,name,**({'w':1920,'h':1080} if name=='webgl' else {}))
            if name=='software' and '--quick' not in sys.argv:
                for w,h in [(1024,600),(1280,720),(3840,2160),(800,640),(390,844),(320,670)]:
                    exercise(b,name,w,h,True)
            b.close()
    assert all(item['ok'] for item in report['tests'])
