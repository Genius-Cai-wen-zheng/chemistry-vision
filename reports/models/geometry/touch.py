from geometry import *
from playwright.sync_api import sync_playwright
import base64,io
from PIL import Image
BASE='http://127.0.0.1:3547/'
class Browser:
    def __init__(self,p,mode,wh=(1440,930)):
        self.b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage','--disable-background-networking','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'],headless=True)
        self.page=self.b.new_page(viewport={'width':wh[0],'height':wh[1]},device_scale_factor=1)
        self.page.set_default_timeout(45000)
        self.bundles=[]
        self.page.on("response",lambda res:self.bundles.append(res) if res.url==BASE+"app.js" else None)
        self.page.add_init_script(f"localStorage.setItem('chem1:renderer3D',JSON.stringify('{mode}'))")
        self.errors=[]
        self.page.on('pageerror',lambda e:self.errors.append(str(e)))
        self.blocked=[]
        def block(r):
            if r.request.url.startswith(BASE):r.continue_()
            else:self.blocked.append(r.request.url);r.abort()
        self.page.route('**/*',block)
        self.mode=mode
    def go(self,name):
        path=modelpath(name)
        self.page.goto(BASE+'#'+path)
        self.sha256=hashlib.sha256(self.bundles[-1].body()).hexdigest()
        self.page.wait_for_function('id=>document.querySelector("main").dataset.visual===id&&document.querySelector("#scene0 canvas")',arg=path)
        self.tick()
        self.pipeline=self.page.locator('#scene0').get_attribute('data-pipeline')
        assert self.pipeline==('raycast-zbuffer' if self.mode=='software' else 'webgl-mesh'),(self.mode,self.pipeline)
    def canvas(self,index=0):return self.page.locator(f'#scene{index} canvas:not(.overlay)')
    def rect(self,index=0):
        return tuple(self.canvas(index).bounding_box()[k] for k in ('x','y','width','height'))
    def drag(self,dx,dy,index=0):
        x0,y0,w,h=self.rect(index);x=round(x0+w*.5);y=round(y0+h*.5)
        m=self.page.mouse;m.move(x,y);m.down();m.move(x+dx,y+dy);m.up();self.tick()
        return dragmat(dx,dy,round(w),round(h))
    def tick(self):
        self.page.evaluate('()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(()=>resolve(true))))')
    def act(self,action):
        self.page.locator('[data-act="'+action+'"]').first.click();self.tick()
    def frame(self,index=0):
        data=self.canvas(index).evaluate('c=>c.toDataURL("image/png").split(",")[1]')
        return np.asarray(Image.open(io.BytesIO(base64.b64decode(data))).convert('RGBA'))
    def renderer(self):
        return self.canvas().evaluate("""c=>{const gl=c.getContext("webgl2");if(!gl)return 'CPU ray';const ext=gl.getExtension('WEBGL_debug_renderer_info');return gl.getParameter(ext?ext.UNMASKED_RENDERER_WEBGL:gl.RENDERER)}""")
    def close(self):self.b.close()
def repro(mode,p,out):
    br=Browser(p,mode);br.go('C60')
    page=br.page
    print(mode,br.pipeline,br.renderer(),flush=True)
    br.act('mv:measure')
    x0,y0,w,h=br.rect();W=round(w);H=round(h)
    a,b,R=geometry('C60')
    a,b=transform(a,b,R)
    eye,extent=view(a);s=.447*min(W,H)/extent
    uv=project(a,eye)
    x,y=uv[57]*[s,-s]+[W/2,H/2]
    U=np.array([[x0+x,y0+y]])
    sx,sy=U[0]
    spheres,cyls=rays(uv[57:58],eye,a,b)
    ri=int(cyls[0].argmin())
    px=br.frame()
    rgba=px[round(y*px.shape[0]/h),round(x*px.shape[1]/w)].tolist()
    page.locator('.screenArea').screenshot(path=out/f'C60-before-{mode}.png')
    page.mouse.click(sx,sy);br.tick()
    info=page.locator('#measured').inner_text()
    page.locator('.screenArea').screenshot(path=out/f'C60-click-{mode}.png')
    if page.locator('[data-act=clearPick]').count():br.act('clearPick')
    br.act('mv:labels')
    page.locator('.screenArea').screenshot(path=out/f'C60-labels-{mode}.png')
    rec=dict(app_sha256=br.sha256,engine=br.pipeline,renderer=br.renderer(),browser=br.b.version,
        viewport=[1440,930],rect=[x0,y0,w,h],click=[sx,sy],pixel=rgba,measured=info,
        rod=ri+1,rodAtoms=(np.linalg.norm(a[:,:3,None]-b[ri,:6].reshape((2,3)).T,axis=1).argmin(axis=0)+1).tolist(),rodDepth=float(cyls.min()),atom=int(spheres[0].argmin()+1),atomDepth=float(spheres.min()),errors=br.errors,blocked=br.blocked)
    print(rec,flush=True);br.close();return rec
if __name__=='__main__':
    with sync_playwright() as p:
        out=OUT/('repro-'+hashlib.sha256((ROOT/'dist/app.js').read_bytes()).hexdigest()[:12]);out.mkdir(exist_ok=True)
        cases=[repro(m,p,out) for m in ['software','gpu']]
    (out/'C60-repro.json').write_text(json.dumps(cases,ensure_ascii=False,indent=2))
