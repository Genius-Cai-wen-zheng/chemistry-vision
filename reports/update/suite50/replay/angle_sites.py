"""Targeted supplement. One visible site or two visible sites after unit-cell filtering.
Qualified labels must describe the remaining choice, never misidentify a crystal as a molecule.
"""
from pathlib import Path
import argparse,json,sys,math,os,re,collections
sys.path.insert(0,str(Path.cwd()/'acceptance'))
ap=argparse.ArgumentParser()
ap.add_argument('--root',type=Path,required=True)
ap.add_argument('--dist',type=Path)
ap.add_argument('--name',default='angles-sites')
opts=ap.parse_args()
os.environ['CHEM_DIST']=str(opts.dist or opts.root/'runtime/dist')
for key in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):os.environ[key]='1'
from evidence import Evidence,read,sha,dump,DIST
from screen import Screen
from depth import INSTRUMENT
from readouts import tap
# Three.js caches uniforms per program. A previous line-material update can
# remain the last API call even when a sphere program reuses its cached matrix.
# Observe the currently bound program values at draw time, separately for each mesh.
INSTRUMENT=INSTRUMENT.replace("const glp=", """function actual(gl,n){
   const p=gl.getParameter(gl.CURRENT_PROGRAM)
   const u=p?gl.getUniformLocation(p,n):null
   return u?Array.from(gl.getUniform(p,u)):null
 }
 const glp=""").replace("matrix:q.modelViewMatrix,projection:q.projectionMatrix","matrix:actual(this,'modelViewMatrix'),projection:actual(this,'projectionMatrix')")
import numpy as np
def truth(x,msg):
    if not x:raise ValueError(msg)
def chosen_points(s,pts):
    # The largest draw of a mesh in ball mode is a sphere. Re-read center coordinates
    # from the final draw, rather than assuming each site lies at the canvas center.
    z=s.p.evaluate("""()=>{let c=document.querySelector('#scene0 canvas:first-child'),r=_traceCanvas(c,true)
      let meshes=r.draws.filter(v=>v.mode===4),n=Math.max(...meshes.map(a=>a.n))
      return {balls:meshes.filter(a=>a.n===n).slice(-8),pipeline:r.pipeline,canvas:r.size}}""")
    v=z['balls'][-len(pts):]
    truth(len(v)==len(pts) and z['pipeline']=='webgl-mesh','球体绘制证据不足')
    coords=[];uv=[]
    for m in v:
        F=np.array(m['matrix']).reshape((4,4),order='F')
        P=np.array(m['projection']).reshape((4,4),order='F')
        truth(.025<np.linalg.norm(F[:3,0])<.45,'矩阵不是当前球体模型')
        f=P@F[:,3];coords.append(F[:3,3].tolist())
        uv.append([float(.5+.5*f[0]/f[3]),float(.5-.5*f[1]/f[3])])
    z.update(balls=v,uv=uv,modelView=coords)
    if len(pts)==2:
        truth(abs(math.dist(*coords)-math.dist(*(a[1:]for a in pts)))<2e-5,'过滤后的坐标间距与实际模型视图不同')
    return z
def state(k,m,half):
    q=m['cell']['lengths'][0];c=m['cell']['lengths'][2]
    pts=[a for a,site in zip(m['positions'],m['sites'])if site=='body' and (not half or a[3]*q<=c*.5+1e-7)]
    return pts,q
def test(s,e,k,m,half):
    tag='solid-'+m['id']+('-cut' if half else '-inside')
    steps='打开 '+k+'，单晶胞、内部'+('、剖切'if half else'')+'，进入测量，按顺序点击可见粒子。检查读数、提示、清除和复位。'
    pts,q=state(k,m,half)
    d=dict(route=k,cell=m['cell'],positions=pts,siteCount=len(pts),cut=half,angstromPerUnit=q,source=m['url'])
    phase='P1';want='可见粒子可点、无虚构角度。两点时按正确晶胞参数换算核间距。'
    try:
        if not s.p.url.endswith('#'+k):s.route(k)
        else:s.tap('mv:reset')
        s.settle(4);s.events(True)
        s.tap('kind:body');s.settle(4)
        if half:s.tap('mv:cut');s.settle(4)
        measure=s.p.locator('[data-act="mv:measure"]').first
        d['toolbar']=s.buttons('#tools button,.layerChoice button')
        d['disabled']=not measure.is_visible()or measure.is_disabled()
        if not d['disabled']:s.tap('mv:measure');s.settle(4)
        d['renderer']=obs=chosen_points(s,pts)
        d['initial']=s.p.locator('#measured').inner_text()
        d['taps']=[tap(s,0,u)for u in obs['uv']]
        d['text']=s.p.locator('#measured').inner_text()
        d['screenshot']=s.snapshot(tag)
        d['tools']=s.p.locator('#angleTools').is_visible()
        truth(len(re.findall('·#',d['text']))==len(pts),'未命中每个可见粒子')
        phase='P0'
        truth(not d['tools']and '°'not in d['text'],'少于三粒子却测角')
        if len(pts)==2:
            d['expectedPm']=math.dist(*(a[1:]for a in pts))*q*100.
            hit=re.search(r'([0-9.]+) pm',d['text'])
            truth(bool(hit)and abs(float(hit.group(1))-d['expectedPm'])<.05001,'两点间距不符')
        phrase=' | '.join([d['initial'],*[p['result']for p in d['taps']]])
        truth(not re.search('双原子分子|二原子分子|仅有两个原子的分子',phrase),'错误地称晶体为双原子分子')
        phase='P1'
        if s.p.locator('[data-act="clearPick"]').is_visible():s.tap('clearPick');s.settle(3)
        d['cleared']=s.p.locator('#measured').inner_text()
        s.tap('mv:reset');s.settle(4)
        d['events']=s.events(True)
        truth(not s.p.locator('#angleTools').is_visible(),'复位未清除观察按钮')
        e.record(tag,want,d,True,'P0',steps,d['screenshot'])
        rem=any(x in d['text']for x in ['再选一点测角','再选第三点','再选一点测距','再选第二点'])
        a=dict(route=k,siteCount=len(pts),cut=half,initial=d['initial'],text=d['text'],screenshot=d['screenshot'])
        if rem:a['failure']='当前可见 '+str(len(pts))+' 个粒子，已全部选完，仍提示继续点选。'
        e.record(tag+'/hint','按可选粒子数说明能否继续测距或测角。',a,not rem,'P2',steps,d['screenshot'])
    except Exception as ex:
        d['failure']=str(ex).replace(str(Path.cwd()),'.')[:270]
        if 'screenshot'not in d:d['screenshot']=s.snapshot(tag+'-error')
        e.record(tag,want,d,False,phase,steps,d['screenshot'])
    print(tag,d.get('text'),d.get('failure',''),flush=True)
    dump(e.out/(e.name+'-progress.json'),e.data)
def run():
    app=read(DIST/'data/models.json')
    e=Evidence(opts.name,opts.root/'supplement',[DIST/'app.js',DIST/'app.css',DIST/'data/models.json'])
    assert not(e.out/(e.name+'.json')).exists()
    e.data.update(scriptSHA=sha(Path(__file__)),command='python -B replay/angle_sites.py --root work/seewo-audit/suite50')
    tasks=[]
    for k,m in app.items():
        if k.startswith('lab/solid/') and 'body'in m.get('sites',[]):
            for half in (False,True):
                pts,_=state(k,m,half)
                if len(pts)in(1,2):tasks.append((k,m,half,len(pts)))
    assert collections.Counter(v[3]for v in tasks)=={1:12,2:3}
    assert {m['id']for k,m,half,n in tasks if n==2}=={'C','Si','SiC'}
    with Screen(e,engine='WebGL',size=(1024,600))as s:
        s.ctx.add_init_script(INSTRUMENT)
        for k,m,half,n in tasks:test(s,e,k,m,half)
    e.save()
if __name__=='__main__':run()
