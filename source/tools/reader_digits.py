"""Measure page-number ink in the actual offline reader using a wider reference field.

This is an image test. The comparison is with an independent DOM clone at
the same subpixel position. Native browser controls, zoom and font metrics
vary by platform. It is not a measurement of a physical touchscreen.
"""
import argparse
import hashlib
import io
import json
from pathlib import Path
from urllib.parse import urlsplit,unquote
from PIL import Image
import numpy as np
from tools.screens import sync_playwright,launch

def digest(data):
    return hashlib.sha256(data).hexdigest()

def ink(data):
    # Ignore the rounded frame and focus ring. Use weighted darkness to
    # avoid counting each antialiased fractional edge as a whole pixel.
    im=Image.open(io.BytesIO(data)).convert('L')
    x,y=im.size
    a=np.array(im,dtype=float)
    a=a[int(.15*y):int(.85*y),int(.065*x):x-int(.065*x)]
    # Luminance of a fully painted ink pixel is ~40. Firefox can show
    # native gray stepper arrows (~153), which must not count as digits.
    pix=(1.-a/135.).clip(0.,1.)
    cols=np.where(pix.max(axis=0)>.12)[0]
    assert len(cols)>0
    return dict(sha256=digest(data),width=int(cols[-1]-cols[0]+1),weight=round(float(pix.sum()),3),size=[x,y])

VIEWS=[(1024,600,1),(1280,720,1),(1366,768,1),(1536,864,1.25),(1920,1080,1),(1920,1080,2),(2560,1440,1),(3840,2160,1)]
SAMPLE=[114,108,99,100,152,1,88,118,147]
def run(b,kind,dist,out,view,report):
    w,h,ratio=view
    k=kind+'-'+str(w)+'-d'+str(ratio)
    e=dict(browser=kind,version=b.version,view=view,external=[],errors=[],snapshots=[],rejected=[],moves=[])
    report[k]=e
    context=b.new_context(has_touch=True,viewport=dict(width=w,height=h),device_scale_factor=ratio,offline=True,service_workers='block')
    try:
        url=(dist/'index.html').as_uri()
        if kind=='chromium':
            base='http://127.0.0.1:3547/'
            def serve(route):
                f=(dist/unquote(urlsplit(route.request.url).path).lstrip('/')).resolve()
                if f.is_relative_to(dist) and f.is_file():
                    route.fulfill(path=f)
                else:
                    e['errors'].append(route.request.url[:80]);route.abort()
            context.route(base+'**',serve)
            url=base+'index.html'
        def notice(req):
            if req.url.startswith(('http:','https:')) and (kind=='firefox' or not req.url.startswith(base)):
                e['external'].append(req.url[:90])
        context.on('request',notice)
        p=context.new_page()
        p.set_default_timeout(60000)
        p.on('pageerror',lambda exc:e['errors'].append(str(exc)[:130]))
        p.goto(url+'#explore/x1-walk132',wait_until='domcontentloaded')
        assert not p.evaluate('navigator.onLine')
        opener=p.locator('.exTop button.ref').first
        assert '108' in opener.inner_text()
        opener.tap()
        field=p.locator('#pgNum')
        def check(n):
            p.wait_for_function("""n=>document.querySelector('#pgNum')?.value===String(n) &&
                document.querySelector('.readerMedia img')?.naturalWidth>0 &&
                document.querySelector('.rRail .origLink')?.href.endsWith('#page='+n)""",arg=n)
            boxes=p.locator('.rRail .row').first.evaluate("""el=>Array.from(el.children, a=>{
                const r=a.getBoundingClientRect()
                return [r.x,r.y,r.width,r.height,r.x>=0&&r.right<=innerWidth&&r.y>=0&&r.bottom<=innerHeight]
            })""")
            assert all(min(b[2:4])>=43.98 and b[-1] for b in boxes),boxes
            return boxes
        def enter(number):
            field.fill(str(number));field.press('Enter')
        for i,n in enumerate(SAMPLE):
            if i:enter(n)
            boxes=check(n)
            assert not field.evaluate('el=>el===document.activeElement')
            stem=k+'-'+str(n)
            real=ink(field.screenshot(path=out/(stem+'.png')))
            if n==114:
                p.locator('.rRail .row').first.screenshot(path=out/(k+'-controls.png'))
            # Capture real first. Use a 96px wider box on the same modal
            # layer as reference. Never modify the measured input itself.
            field.evaluate("""el=>{
                const a=el.cloneNode(),r=el.getBoundingClientRect()
                a.id='uncropped';a.tabIndex=-1;a.setAttribute('aria-hidden','true');a.value=el.value
                Object.assign(a.style,{position:'fixed',top:r.y+'px',left:(r.x-96)+'px',width:(r.width+96)+'px',height:r.height+'px',zIndex:9999,pointerEvents:'none'})
                el.parentElement.append(a)
            }""")
            ref=p.locator('#uncropped')
            wide=ink(ref.screenshot(path=out/(stem+'-wide.png')))
            ref.evaluate('el=>el.remove()')
            a=round(real['weight']/wide['weight'],5)
            delta=real['width']-wide['width']
            item=dict(pdf=n,boxes=boxes,actual=real,reference=wide,weightRatio=a,widthDelta=delta,
                passed=abs(delta)<=max(1,ratio) and .94<=a<=1.06)
            e['snapshots'].append(item)
            if not item['passed']:e['rejected'].append(n)
        for bad in [0,153,2.5,'']:
            enter(bad)
            check(SAMPLE[-1])
            e['moves'].append([bad,SAMPLE[-1]])
        for action,expected in [('pv:-1',146),('pv:1',147)]:
            p.locator('[data-act="'+action+'"]').tap()
            check(expected)
            e['moves'].append([action,expected])
        p.locator('#modal [data-act="close"]').first.tap()
        p.locator('#pgNum').wait_for(state='hidden')
        assert '108' in opener.inner_text()
        assert not e['external'] and not e['errors']
        e['returned']=True
        print(k,'measured',len(e['snapshots']),'failed',e['rejected'],flush=True)
    finally:context.close()

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--app',type=Path,default=Path('dist'))
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--quick',action='store_true')
    p.add_argument('--engine',choices=['both','chromium','firefox'],default='both')
    o=p.parse_args()
    dist=o.app.resolve();o.out.mkdir(parents=True,exist_ok=False)
    doc=dict(files={k:digest((dist/k).read_bytes())for k in ['app.js','app.css','pages/1/114.js']},runs={})
    with sync_playwright()as pw:
        for kind in ['chromium','firefox']:
            if o.engine not in (kind,'both'):continue
            b=launch(pw,False)if kind=='chromium'else pw.firefox.launch(headless=True)
            try:
                for view in ([VIEWS[2]]if o.quick else VIEWS):
                    try:run(b,kind,dist,o.out,view,doc['runs'])
                    finally:
                        (o.out/'result.json').write_text(json.dumps(doc,ensure_ascii=False,indent=1)+'\n',encoding='utf-8')
            finally:b.close()
    assert all(not e['rejected'] and e.get('returned')for e in doc['runs'].values()),'visible ink differs from wide control'
if __name__=='__main__':main()
