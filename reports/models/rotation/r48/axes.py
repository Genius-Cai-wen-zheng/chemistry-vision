"""Extra directional tests of fixed parallel rods on the same public canvas.
Run sequentially after the full rotation sweep. No second browser is used.
"""
from audit import *
from replay import billboard,read
from scipy.spatial.transform import Rotation
CASES=[('C2H2',3),('C2H4',2),('acrylonitrile',3),('dichloroetheneE',2),('acrylonitrile',2),('dichloroetheneZ',2),('CO2',2),('HCN',3)]

def firstgroup(path,n):
    cursor=0
    for bond in MODELS[path]['bonds']:
        order=bond[2] if bond[2] in (2,3) else 1
        if order==n:return cursor,bond[:2]
        cursor+=order
    raise ValueError(path)

def dense_region(b,first,n,scale,w,h):
    midpoints=(b[first:first+n,:3]+b[first:first+n,3:6])/2
    start=b[first:first+n,:3].mean(0);end=b[first:first+n,3:6].mean(0)
    delta=end-start
    d=delta[:2]/np.linalg.norm(delta[:2])
    normal=np.array([-d[1],d[0]])
    extent=np.linalg.norm(midpoints[0]-midpoints[-1])*.5+b[first,6]+1.5/scale
    bounds=np.array([(start+delta*t)[:2]+normal*width for t in (.28,.72) for width in (-extent,extent)])
    bounds=bounds*[scale,-scale]+[w/2,h/2]
    x0,y0=np.maximum(0,np.floor(bounds.min(0)).astype(int))
    x1,y1=np.minimum([w-1,h-1],np.ceil(bounds.max(0)).astype(int))
    x,y=np.meshgrid(np.arange(x0,x1+1),np.arange(y0,y1+1))
    pixels=np.stack((x.ravel(),y.ravel()),axis=1)
    uv=(pixels+.5-[w/2,h/2])/[scale,-scale]
    along=((uv-start[:2])@d)/np.linalg.norm(delta[:2]);side=(uv-start[:2])@normal
    ix=(along>=.28)&(along<=.72)&(np.abs(side)<=extent)
    return pixels[ix],uv[ix]

def occupancy(points,a,b):
    result=intersection(points,np.inf,a,b)
    return np.isfinite(result[:,:2].min(1))
def counterfactual(path,first,n,a,b,scale,w,h,alpha=None):
    # Only change the selected parallel-rod group in the alternative hypothesis.
    moved,_=billboard(path,a,b)
    alt=b.copy()
    alt[first:first+n]=moved[first:first+n]
    pixels,uv=dense_region(b,first,n,scale,w,h)
    rigid=occupancy(uv,a,b)
    flat=occupancy(uv,a,alt)
    ix=np.flatnonzero(rigid!=flat)
    theta=np.arange(8)*np.pi/4
    directions=np.stack([np.cos(theta),np.sin(theta)],axis=1)
    neighbours=(uv[ix,None,:]+(1.25/scale)*directions).reshape((-1,2))
    strict=np.ones(len(ix),dtype=bool)
    if len(ix):
        for candidate,reference in ((b,rigid),(alt,flat)):
            strict&=(occupancy(neighbours,a,candidate).reshape((-1,8))==reference[ix,None]).all(1)
    test=ix[strict]
    output=dict(region=len(pixels),different=len(ix),robust=len(test))
    if alpha is not None:
        values=alpha[pixels[:,1],pixels[:,0]]
        seen=values>=128
        output.update(rigidMatch=int((seen[test]==rigid[test]).sum()),
                       alternativeMatch=int((seen[test]==flat[test]).sum()),
                       rasterMismatchInRegion=int((seen!=rigid).sum()),
                       checks=[[int(pixels[i,0]),int(pixels[i,1]),int(values[i]),int(rigid[i]),int(flat[i])] for i in test[:5]])
    return output
def plan(path,n,W,H):
    A,B,Q,nr=geometry(path)
    a,b=transform(A,B,Q)
    first,bond=firstgroup(path,n)
    separation=b[first,:3]-b[first+n-1,:3]
    unit=separation/np.linalg.norm(separation)
    candidates=[]
    for sign in (1,-1):
        sight=np.array([0.,0.,sign])
        axis=np.cross(unit,sight)
        theta=np.arccos(unit@sight)
        drag=(theta*axis/np.linalg.norm(axis))*max(300,min(W,H))/4
        dx,dy=int(round(float(drag[1]))),int(round(float(drag[0])))
        dx=dx or 1;dy=dy or 1
        rot=dragmat(dx,dy,W,H)
        a2,b2=transform(a,b,rot)
        _,extent=view(a2,False)
        s=.447*min(W,H)/extent
        span=np.linalg.norm((rot@separation)[:2])*s
        score=counterfactual(path,first,n,a2,b2,s,W,H)
        candidates.append((score['robust'],dx,dy,span,s))
    robust,dx,dy,span,s=max(candidates,key=lambda row:row[0])
    return dict(path=path,first=first,bond=bond,n=n,drag=[dx,dy],estimatedRobust=robust,
                projectedGapBefore=round(float(np.linalg.norm(separation[:2])*s),5),
                projectedGapAfter=round(float(span),5))
def verify_case(page,mode,key,n,out):
    path=modelpath(key)
    assert page.evaluate(PREP,[path,'orthographic'])=='orthographic'
    fr=page.evaluate(FRAME,False)
    W,H=fr['css'];x0,y0=fr['pos']
    cfg=plan(path,n,W,H);dx,dy=cfg['drag'];first=cfg['first']
    spec=dict(base=geometry(path),cfg=(dx,dy,False))
    frames=[]
    for step in (0,1):
        if step:
            x=round(x0+W/2);y=round(y0+H/2)
            page.mouse.move(x,y);page.mouse.down();page.mouse.move(x+dx,y+dy);page.mouse.up()
            fr=page.evaluate(FRAME,True)
        assert fr['path']==path and fr['proj']=='orthographic'
        test=score(spec,mode,step,fr)
        info,png=test[:2]
        name=f'{mode}-{key}-{n}-{step}.png'
        (out/name).write_bytes(png)
        info['file']=name
        page.mouse.click(*info['pick']['point'])
        info['pick']['actual']=page.evaluate(MEASURE)
        frames.append(test)
    alt_alpha=decode(fr['png'])[1]
    h,w=alt_alpha.shape
    a,b,R,nr,eye,s=angles(spec,W,H,True)
    result=counterfactual(path,first,n,a,b,s*w/W,w,h,alt_alpha)
    changes=compare(frames)
    checks=[f[0]for f in frames]
    issues=verdict(mode,checks,changes)
    if result['robust']<5 or result['alternativeMatch']!=0 or cfg['projectedGapAfter']>.5:
        issues.append('control')
    row=dict(config=cfg,control=result,frames=checks,delta=changes,issues=issues)
    if key in ('dichloroetheneE','dichloroetheneZ','HCN'):
        from symbols import capture
        row['symbols']=capture(page,out,f'{mode}-{key}-{n}-1',path,spec,1,W,H)
    return row

def axis_run():
    if os.getpriority(os.PRIO_PROCESS,0)<7:os.nice(7-os.getpriority(os.PRIO_PROCESS,0))
    if hasattr(os,'sched_getaffinity'):os.sched_setaffinity(0,set(sorted(os.sched_getaffinity(0))[-2:]))
    app=snapshot();folder=OUT/'axis'
    folder.mkdir(exist_ok=True)
    with loopback(app) as url,sync_playwright() as p:
        browser=p.chromium.launch(executable_path=shutil.which('chromium'),args=BROWSER_ARGS,headless=True,timeout=70000)
        for mode in ['software','gpu']:
            file=folder/f'{mode}.json'
            if file.exists():
                prior=read(file)
                if len(prior.get('cases',[]))==len(CASES) and prior.get('finished'):continue
            log=dict(mode=mode,nice=os.getpriority(os.PRIO_PROCESS,0),started=now(),requests=[],external=0,pageErrors=[],
                     browser=browser.version,offlineAfterLoad=True,cases=[])
            page=begin(browser,url,modelpath(CASES[0][0]),mode,log)
            if mode=='gpu':
                log['capabilities']=page.evaluate('''()=>{
                    const c=document.querySelector('#scene0 canvas:not(.overlay)'),gl=c.getContext('webgl2');
                    return {subpixelBits:gl.getParameter(gl.SUBPIXEL_BITS),samples:gl.getParameter(gl.SAMPLES),
                            sampleBuffers:gl.getParameter(gl.SAMPLE_BUFFERS),attributes:gl.getContextAttributes()};
                }''')
            assert all(CASES[i][0]!=CASES[i-1][0] for i in range(1,len(CASES)))
            for name,n in CASES:
                if (OUT/'PAUSE').exists():
                    page.context.close();browser.close();print('paused',flush=True);return
                data=verify_case(page,mode,name,n,folder)
                log['cases'].append(data)
                print(mode,name,n,'robust',data['control']['robust'],'matched',data['control']['rigidMatch'],data['issues'] or 'ok',flush=True)
                save(file,log)
            if (OUT/'PAUSE').exists():page.context.close();browser.close();print('paused',flush=True);return
            from occlusion import exercise
            log['occlusion']=exercise(page,mode,folder)
            if mode=='gpu':
                from subpixel import recapture
                log['recaptured']=recapture(page,folder)
                if (OUT/'PAUSE').exists():page.context.close();browser.close();print('paused',flush=True);return
            log['finished']=now()
            save(file,log)
            page.context.close()
        browser.close()
if __name__=='__main__':
    if '--plan' in sys.argv:
        for name,n in CASES:print(plan(modelpath(name),n,675,317))
    else:axis_run()
