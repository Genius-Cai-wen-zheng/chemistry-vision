"""Use real taps, text input and unmodified screenshots. No UI or CSS injection."""
import argparse,datetime,json,os,sys,re,hashlib,shutil
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright
from urllib.parse import urlsplit,unquote
SIZES=[(1366,768),(1024,600),(1920,1080),(3840,2160)]
def date():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def sha(f):
    with f.open('rb')as x:return hashlib.file_digest(x,'sha256').hexdigest()
def save(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=1)+'\n')
def ink(p):
    # Deliberately do not trim, resample or edit the saved image.
    with Image.open(p)as im:
        w,h=im.size; cols={}
        for x in range(3,w-3):
            ys=[y for y in range(4,h-4)if max(im.getpixel((x,y))[:3])<170]
            if ys:cols[x]=ys
    runs=[]
    for x,vals in cols.items():
        if not runs or runs[-1]['right']+1<x:runs.append(dict(left=x,right=x,top=h,bottom=0,pixels=0))
        z=runs[-1];z.update(right=x,top=min(min(vals),z['top']),bottom=max(max(vals),z['bottom']),pixels=z['pixels']+len(vals))
    for z in runs:z.update(width=z['right']-z['left']+1,height=z['bottom']-z['top']+1)
    return dict(width=w,height=h,runs=runs)
READ="""el=>{
 let c=getComputedStyle(el),r=el.getBoundingClientRect(),ctx=document.createElement('canvas').getContext('2d')
 ctx.font=c.font;let g=ctx.measureText(el.value)
 return {value:el.value,width:r.width,height:r.height,client:el.clientWidth,scroll:el.scrollWidth,scrollLeft:el.scrollLeft,
  font:ctx.font,textWidth:g.width,inkWidth:g.actualBoundingBoxLeft+g.actualBoundingBoxRight,paddingLeft:c.paddingLeft,paddingRight:c.paddingRight,
  type:el.type,appearance:c.appearance,active:document.activeElement===el,readableSig:el.getAttribute('aria-label'),
  header:document.querySelector('.reader .modalHead h2')?.innerText,status:document.querySelector('.rRail small').innerText,
  href:document.querySelector('.rRail .origLink').getAttribute('href'),image:document.querySelector('.readerMedia img').naturalWidth,
  targets:[...el.parentElement.children].map(b=>{let q=b.getBoundingClientRect();return [b.id||b.dataset.act,q.width,q.height,b.contains(document.elementFromPoint(q.x+q.width/2,q.y+q.height/2))]})}
}"""
def examine(b,engine,size,dist,folder):
    W,H=size;t=engine+'-'+str(W);d=dict(engine=engine,version=b.version,size=size,started=date(),screens={},numbers={},external=[],errors=[])
    ctx=b.new_context(offline=True,has_touch=True,viewport=dict(width=W,height=H),screen=dict(width=W,height=H),device_scale_factor=1,locale='zh-CN',service_workers='block')
    url=(dist/'index.html').as_uri()
    if engine=='chromium':
        root='http://127.0.0.1:3547/'
        def serve(route):
            path=(dist/unquote(urlsplit(route.request.url).path).lstrip('/')).resolve()
            if path.is_relative_to(dist) and path.is_file():route.fulfill(path=path)
            else:route.abort()
        ctx.route(root+'**',serve);url=root+'index.html'
    p=ctx.new_page();p.set_default_timeout(30000)
    p.on('pageerror',lambda e:d['errors'].append(str(e).replace(str(dist),'<dist>')[:120]))
    p.on('request',lambda req:d['external'].append(req.url[:120]) if req.url.startswith(('http:','https:')) and not req.url.startswith('http://127.0.0.1:3547/')else None)
    p.on('requestfailed',lambda r:d['errors'].append([str(r.url).replace(str(dist),'<dist>')[:120],r.failure])if r.failure!='net::ERR_ABORTED'else None)
    try:
        p.goto(url+'#explore/x1-walk132',wait_until='domcontentloaded',timeout=80000)
        d['online']=p.evaluate('navigator.onLine')
        d['protocol']=p.evaluate('location.protocol')
        header=p.locator('.exTop button.ref').first
        header.wait_for();d['source']=header.inner_text()
        assert '108' in d['source']
        header.tap()
        def read(n,suffix=''):
            p.wait_for_function("""n=>{const a=document.querySelector('.rRail .origLink');return document.querySelector('#pgNum')?.value===String(n)&&a?.getAttribute('href').endsWith('#page='+n)&&document.querySelector('.readerMedia img')?.naturalWidth>0}""",arg=n)
            p.evaluate('()=>document.fonts.ready.then(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r(true)))))')
            el=p.locator('#pgNum');v=el.evaluate(READ);k=str(n)+suffix
            f=folder/(t+'-'+k+'.png');el.screenshot(path=f,timeout=40000)
            v.update(file=f.name,sha256=sha(f),ink=ink(f))
            assert v['value']==str(n)and v['href'].endswith('#page='+str(n))and not v['active']
            assert all(box[3]for box in v['targets'])
            d['numbers'][k]=v
            if k=='114':
                if W in (1024,1366):
                    full=folder/(t+'-page.png');p.screenshot(path=full)
                    d['screens']['full']=dict(file=full.name,sha256=sha(full))
                else:
                    rail=folder/(t+'-rail.png');p.locator('.rRail').screenshot(path=rail,timeout=40000)
                    d['screens']['rail']=dict(file=rail.name,sha256=sha(rail))
        read(114)
        p.locator('[data-act="pv:-1"]').tap();read(113)
        p.locator('[data-act="pv:1"]').tap();read(114,'b')
        for n in (14,99,100,152):
            el=p.locator('#pgNum')
            el.fill(str(n));el.press('Enter');read(n)
        p.locator('#modal [data-act="close"]').first.tap()
        p.locator('.readerMedia').wait_for(state='hidden');d['returned']=header.inner_text()
        assert not d['online']and not d['external']and not d['errors']and d['returned']==d['source']
    except Exception as err:
        d['error']=str(err).replace(str(dist),'<dist>')[:330]
        fault=folder/(t+'-failed.png')
        try:p.screenshot(path=fault);d['screens']['failure']=dict(file=fault.name,sha256=sha(fault))
        except Exception:pass
    finally:
        ctx.close();d['finished']=date()
    print(t,'error',d.get('error'),[(q,round(v['width'],1),[(k['width'],k['pixels'])for k in v['ink']['runs']])for q,v in d['numbers'].items()if q in ('114','14','100','152')],flush=True)
    return d
def run(o):
    folder=o.out.resolve();assert folder.is_relative_to(Path('work/seewo-audit').resolve()) and not folder.exists()
    folder.mkdir(parents=True);dist=o.dist.resolve()
    stamp=dist.parent/'work/build/scene-version.json'
    signatures=lambda:{k:sha(dist/k) for k in ('app.js','app.css','index.html','pages/1/114.js')}
    d=dict(started=date(),stamp=json.loads(stamp.read_text())if stamp.exists()else None,files=signatures(),script=sha(Path(__file__)),sessions=[])
    with sync_playwright()as pw:
        for kind in ['chromium','firefox']:
            if kind=='chromium':b=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM')or shutil.which('chromium'),headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--disable-background-networking','--enable-webgl','--enable-unsafe-swiftshader','--use-angle=swiftshader'])
            else:b=pw.firefox.launch(headless=True)
            try:
                for size in SIZES:
                    d['sessions'].append(examine(b,kind,size,dist,folder));save(folder/'pages.json',d)
            finally:b.close()
    d.update(finished=date(),unchanged=d['files']==signatures())
    save(folder/'pages.json',d)
    assert d['unchanged']and not any(x.get('error')for x in d['sessions'])
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--dist',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    run(p.parse_args())
