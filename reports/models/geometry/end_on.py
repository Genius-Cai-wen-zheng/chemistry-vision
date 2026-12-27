"""Rotate a molecule around exact axes using the public drag surface. Inspect actual orthographic bond sections."""
from touch import *
from capture import sig
from c60_corrected import check as c60_check
import re
def align_drag(vec,w,h):
    u=vec/np.linalg.norm(vec)
    if u[2]<0:u=-u
    axis=np.cross(u,[0.,0.,1.])
    rot=axis/np.linalg.norm(axis)*np.arccos(u[2])
    dx,dy=rot[[1,0]]*max(300,min(round(w),round(h)))/4
    return float(dx),float(dy)
def section(pixels,bond):
    h,w=pixels.shape[:2]
    uv=(bond[:2]-bond[3:5])*[1,-1]
    uv/=np.linalg.norm(uv)
    v=np.array([-uv[1],uv[0]])
    xy=np.arange(-.08,.0801,.0002)[:,None]*min(w,h)*v+[w/2,h/2]
    i,j=xy.astype(int).T
    bits=pixels[j,i,3]>=128
    groups=np.flatnonzero(bits&~np.r_[False,bits[:-1]])
    return int(len(groups))
def name_to_path(br,name):
    path=modelpath(name)
    br.page.evaluate('(p)=>location.hash="#"+p',path);br.page.wait_for_function('p=>document.querySelector("main").dataset.visual===p',arg=path)
    br.tick()
def extra(p,mode,out):
    br=Browser(p,mode,wh=(1200,805));br.page.set_default_timeout(50000)
    br.go('C2H2');br.page.context.set_offline(True)
    results=[]
    for name,n in [('C2H2',3),('C2H4',2)]:
        if name=='C2H4':name_to_path(br,name)
        a,b,R=geometry(name)
        a,b=transform(a,b,R)
        br.act('mv:projection')
        x,y,w,h=br.rect()
        before=br.frame()
        width=section(before,b[0])
        dx,dy=align_drag(b[0,:3]-b[1,:3],w,h)
        rot=br.drag(dx,dy);a1,b1=transform(a,b,rot)
        after=br.frame()
        overlap=section(after,b1[0])
        Image.fromarray(before).save(out/(mode+'_'+name+'_facing.png'))
        Image.fromarray(after).save(out/(mode+'_'+name+'_overlap.png'))
        # Look down the molecular axis. In ethyne the terminal H must be in front at the shared centre.
        br.act('mv:reset');br.act('mv:projection')
        u,v=align_drag(a[0,:3]-a[1,:3],w,h)
        rot=br.drag(u,v);a2,b2=transform(a,b,rot)
        Image.fromarray(br.frame()).save(out/(mode+'_'+name+'_axis.png'))
        sx=x+round(w)/2;sy=y+round(h)/2
        br.page.mouse.click(sx,sy);br.tick()
        msg=br.page.locator('#notify').text_content()
        match=re.search(r'#([0-9]+)',msg);picked=int(match.group(1)) if match else None
        ps,qs=rays(np.zeros((1,2)),np.inf,a2,b2)
        visible=int(ps.argmin()+1)
        assert ps.min()<qs.min()
        # Verify sub-degree motion within one physical drag, without resetting the sampling grid or pose.
        br.act('mv:reset')
        mx,my=round(sx),round(sy)
        mouse=br.page.mouse;mouse.move(mx,my);mouse.down()
        frames=[];stages=[];sizes=[]
        for j in range(9):
            dx=17.125+.75*j;dy=44.375-.25*j
            mouse.move(mx+dx,my+dy);br.tick()
            image=br.frame()
            sizes.append(image.shape[:2])
            frames.append(np.asarray(Image.fromarray(image[...,3]).resize((round(w),round(h)),Image.Resampling.BILINEAR))>=128)
            stages.append(hashlib.sha256(image.tobytes()).hexdigest())
        mouse.up();br.tick()
        diffs=[int((p!=q).sum()) for p,q in zip(frames,frames[1:])]
        record=dict(name=name,defaultCount=width,alignedCount=overlap,overlapDrag=align_drag(b[0,:3]-b[1,:3],w,h),axialDrag=[u,v],axisExpected=visible,axisPicked=picked,axisMessage=msg,
            stepDeg=float(np.rad2deg(np.hypot(.75,.25)*4/max(300,min(round(w),round(h))))),uniqueFrames=len(set(stages)),samplingGrids=sizes,changedPixels=diffs)
        record['pass']=width==n and overlap==1 and visible==picked and len(set(stages))==9 and min(diffs)>0
        results.append(record);print(mode,record,flush=True)
    obs=dict(app_sha256=br.sha256,renderer=br.renderer(),checks=results,errors=br.errors,external=br.blocked)
    br.close();return obs
if __name__=='__main__':
    start=sig();out=OUT/('axes-'+start['dist/app.js'][:12]);out.mkdir(exist_ok=True)
    batch=[]
    with sync_playwright() as p:
        for mode in ['software','gpu']:
            check=c60_check(mode,p,out)
            (out/f'c60-{mode}.json').write_text(json.dumps(check,ensure_ascii=False,indent=2))
            batch.append(dict(c60=check,axes=extra(p,mode,out)))
            (out/'checks.json').write_text(json.dumps(dict(before=start,after=sig(),batch=batch),ensure_ascii=False,indent=2))
    assert all(row['c60']['pass'] and all(i['pass'] for i in row['axes']['checks']) for row in batch)
