"""Check the local evidence page on narrow and wide screens once the browser sweep has ended."""
import hashlib,json,os,shutil,tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
import threading,contextlib
@contextlib.contextmanager
def local_preview():
    class Handler(SimpleHTTPRequestHandler):
        def log_message(self,*args):pass
        def __init__(self,*args,**kwargs):super().__init__(*args,directory=str(root),**kwargs)
        def do_GET(self):
            target=Path(self.translate_path(self.path)).resolve()
            if not target.is_relative_to(root) or (target!=file and target.suffix!='.png'):
                return self.send_error(404)
            return super().do_GET()
    server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
    worker=threading.Thread(target=server.serve_forever,daemon=True);worker.start()
    try:yield 'http://127.0.0.1:'+str(server.server_port)+'/'
    finally:server.shutdown();server.server_close();worker.join()
root=Path(__file__).resolve().parent
if os.getpriority(os.PRIO_PROCESS,0)<7:os.nice(7-os.getpriority(os.PRIO_PROCESS,0))
if hasattr(os,'sched_getaffinity'):os.sched_setaffinity(0,set(sorted(os.sched_getaffinity(0))[-2:]))
file=root/'gallery.html'
report=dict(transport='loopback-http',gallery_sha256=hashlib.sha256(file.read_bytes()).hexdigest(),viewports=[],external=0,pageErrors=0)
with tempfile.TemporaryDirectory(dir=root,prefix='.preview-') as tmp:
    os.environ['TMPDIR']=tmp
    with local_preview() as url,sync_playwright() as p:
        b=p.chromium.launch(executable_path=shutil.which('chromium'),headless=True,args=['--no-sandbox','--disable-background-networking','--disable-sync','--disable-gpu','--disable-dev-shm-usage'])
        page=b.new_page(viewport=dict(width=1152,height=780),device_scale_factor=1)
        page.set_default_timeout(30000)
        def errors(e):report['pageErrors']+=1
        page.on('pageerror',errors)
        def allow(r):
            if r.request.url.startswith(url):r.continue_()
            else:report['external']+=1;r.abort()
        page.route('**/*',allow)
        page.goto(url+file.name)
        page.evaluate("""async ()=>{await Promise.all([...document.images].map(el=>{el.loading='eager';return el.decode()}))}""")
        for width in (1152,390):
            page.set_viewport_size(dict(width=width,height=780))
            for option,name in [('cpu','software'),('webgl','gpu')]:
                page.locator('label[for='+option+']').click()
                assert page.locator('#'+name).is_visible()
                if not page.locator('#clicks').is_checked():page.locator('label[for=clicks]').click()
                row=page.evaluate("""name=>{
                    const scope=document.getElementById(name),visible=[...scope.querySelectorAll('img')];
                    const markers=[...scope.querySelectorAll('.tap')];
                    const placed=markers.filter(m=>{const box=m.getBoundingClientRect(),r=m.parentElement.getBoundingClientRect();
                        return box.width>0&&box.left>r.left&&box.right<r.right&&box.top>r.top&&box.bottom<r.bottom});
                    const labels=visible.filter(im=>im.classList.contains('symbols'));
                    const aligned=labels.filter(im=>{
                        const a=im.getBoundingClientRect(),b=im.previousElementSibling.getBoundingClientRect();
                        return ['left','right','top','bottom'].every(edge=>Math.abs(a[edge]-b[edge])<.75);
                    });
                    return {symbolLayers:labels.length,aligned:aligned.length,width:window.innerWidth,mode:name,overflow:document.documentElement.scrollWidth-window.innerWidth,
                            images:visible.length,loaded:visible.filter(i=>i.complete&&i.naturalWidth>0&&i.clientWidth>0).length,
                            markers:markers.length,placed:placed.length};
                }""",name)
                report['viewports'].append(row)
                assert row['symbolLayers']==row['aligned'] and row['symbolLayers']>=7,row
                assert row['images']==row['loaded'] and row['images']>30 and row['markers']==row['placed'] and row['markers']>0 and row['overflow']==0,row
        b.close()
assert report['external']==report['pageErrors']==0
(root/'gallery-check.json').write_text(json.dumps(report,indent=1))
print(report)
