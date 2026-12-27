"""Offline dist UI, scripted inputs only. Save canvas observations for analysis."""
from touch import *
import sys,time
from collections import Counter
import re
SINGLES=['C2H4','C2H2','C6H6','acrylonitrile','butadiene','C60','CH3CH2OH','NaCl','CO2-dry','ice-Ih','graphite','quartz']
EXTRA=['MgO','SiC','I2-crystal','blackP']
PAIRS=['dichloroetheneE/dichloroetheneZ','halogenS/halogenR','lacticS/lacticR']
def sig():
    return {p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in ['dist/app.js','dist/data/models.json','src/render3d.js','src/raycast.js']}
def sample(br,name,index,R,stage,proj,log,folder,utest=True):
    a,b,_=geometry(name)
    a,b=transform(a,b,R)
    x,y,w,h=br.rect(index)
    W,H=round(w),round(h)
    eye,extent=view(a,proj);s=.447*min(W,H)/extent
    img=br.frame(index)
    alpha=img[...,3]
    assert np.count_nonzero(alpha)>40,(name,stage)
    tag=f'{name}_{stage}'
    Image.fromarray(alpha).save(folder/(tag+'.png'))
    if name in ['C2H2','C6H6','acrylonitrile','dichloroetheneE','dichloroetheneZ','halogenS','halogenR','CO2-dry','NaCl'] and stage in [0,1,2]:
        Image.fromarray(img).save(folder/(tag+'-color.png'))
    obs=dict(name=name,slot=index,frame=tag,stage=stage,perspective=proj,mat=R.tolist(),canvas=[W,H],texture=[img.shape[1],img.shape[0]],eye=eye if proj else None,scale=s)
    log['observations'].append(obs)
    if not utest or modelpath(name).startswith('lab/solid/'):return
    uv=project(a,eye)
    balls,rods=rays(uv,eye,a,b)
    # Front visible surface through an atom centre. Prefer rays passing through two or more spheres.
    prior=[]
    for k,(p,q) in enumerate(zip(balls,rods)):
        j=int(p.argmin())
        if np.min(p)>=np.min(q) or not np.isfinite(p[j]):continue
        order=np.argsort(p)
        if len(p)>1 and p[order[1]]-p[j]<.1:continue
        if j==k and len(p)>1 and not np.isfinite(p[order[1]]):continue
        prior.append((j!=k,k,j))
    for _,k,j in sorted(prior,reverse=True)+[(False,k,k)for k in range(len(a))]:
        v=uv[k]
        around=v+np.array([[0,0],[1,0],[-1,0],[0,-1],[0,1]])*3/s
        ps,qs=rays(around,eye,a,b)
        if not np.all((ps.argmin(1)==j)&(ps.min(1)<qs.min(1))):continue
        sx,sy=v*[s,-s]+[x+W/2,y+H/2]
        ok=br.page.evaluate('([x,y])=>document.elementFromPoint(x,y)?.tagName==="CANVAS"',[float(sx),float(sy)])
        if not ok:continue
        br.page.mouse.click(sx,sy)
        result=br.page.locator('#notify').text_content()
        m=re.search(r'#(\d+)',result)
        obs['pick']=dict(x=float(sx),y=float(sy),center=k+1,expect=j+1,spheres=int(np.isfinite(ps[0]).sum()),actual=int(m.group(1)) if m else None,text=result)
        return
def run(mode,p,additional=False):
    folder=OUT/(('added-' if additional else 'capture-')+mode);folder.mkdir(exist_ok=True)
    br=Browser(p,mode,wh=(1232,802));br.page.set_default_timeout(45000)
    start=time.time()
    log=dict(mode=mode,browser=br.b.version,start=sig(),viewport=[1232,802],observations=[],assets=[],errors=br.errors,blocked=br.blocked)
    br.page.on('request',lambda r:log['assets'].append(r.url))
    for count,path in enumerate(EXTRA if additional else SINGLES+PAIRS):
        names=path.split('/')
        route=modelpath(names[0])+('' if len(names)==1 else '/'+names[1])
        if count==0:
            br.go(names[0])
            log['renderer']=br.renderer()
            log['app_sha256']=br.sha256
            br.page.context.set_offline(True)
        else:
            br.page.evaluate('(path)=>location.hash="#"+path',route)
            br.page.wait_for_function('id=>document.querySelector("main").dataset.visual===id&&document.querySelector("#scene0 canvas")',arg=route)
            br.tick()
        if path==PAIRS[0]:br.act('syncPair')
        poses=[geometry(name)[2] for name in names]
        for step in range(4):
            if step==2:br.act('mv:projection')
            if step in (1,3):
                idx=1 if len(names)==2 and step==3 else 0
                dx,dy=(93,-47) if step==1 else (-59,111)
                shift=br.drag(dx,dy,idx)
                for k in range(len(poses)):
                    delta=shift
                    if len(poses)==2 and path!=PAIRS[0] and k!=idx:
                        m=np.diag([-1,1,1]);delta=m@shift@m
                    poses[k]=delta@poses[k]
            for j,name in enumerate(names):
                assert br.page.locator('#scene'+str(j)).get_attribute('data-pipeline')==br.pipeline
                sample(br,name,j,poses[j],step,step<2,log,folder,step in (1,3))
        log['end']=sig()
        (folder/'log.json').write_text(json.dumps(log,ensure_ascii=False,indent=1))
        print(mode,path,len(log['observations']),'frames',round(time.time()-start,1),'s',flush=True)
    br.close()
if __name__=='__main__':
    with sync_playwright() as p:
        for mode in sys.argv[1:] or ['software','gpu','added-software','added-gpu']:run(mode.split('-')[-1],p,mode.startswith('added-'))
