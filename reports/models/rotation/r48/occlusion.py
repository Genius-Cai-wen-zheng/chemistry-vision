"""Pair a foreground-rod click with an exposed part of the same rear sphere."""
from audit import *
CHALLENGES={'C60':{0:[58,56],1:[25]},'blackP':{0:[70,81,89],1:[71]},'glucoseA':{1:[8]}}
READ_SELECTION="""()=>{const label=document.querySelector('#measured b')?.textContent||'';
 const m=label.match(/#([0-9]+)/),clear=document.querySelector('[data-act="clearPick"]');
 if(clear)clear.click();return {active:!!clear,id:m?Number(m[1]):null};}"""
def targets(spec,step,atom,W,H):
    a,b,R,nr,eye,s=angles(spec,W,H,step)
    k=atom-1;v=project(a,eye)[k]
    b=b[:nr]
    p,q=rays(v[None,:],eye,a,b)
    rod=int(q.argmin());near=int(p.argmin())
    assert q.min()+.04<p.min()
    theta=np.arange(16)*np.pi/8
    dirs=np.stack([np.cos(theta),np.sin(theta)],axis=1)
    check=v+dirs[::2]*1.25/s
    pp,qq=rays(check,eye,a,b)
    assert ((qq.argmin(1)==rod)&(qq.min(1)<pp.min(1))).all()
    radius=a[k,3]/(1-a[k,2]/eye)
    for delta in dirs*radius*.74:
        exp=v+delta
        pp,qq=rays(exp+np.vstack([np.zeros(2),dirs])*1.25/s,eye,a,b)
        if ((pp.argmin(1)==k)&(pp.min(1)<qq.min(1))).all():break
    else:raise ValueError('No exposed area')
    def point(xy):return (xy*[s,-s]+[W/2,H/2]).round(6).tolist()
    return dict(atom=atom,rod=rod+1,nearestSphere=near+1,rodDistance=round(float(q.min()),8),
                sphereDistance=round(float(p.min()),8),covered=point(v),exposed=point(exp))
def exercise(page,mode,out):
    checks=[]
    for key,steps in CHALLENGES.items():
        path=modelpath(key);spec=dict(base=geometry(path),cfg=config(path))
        dx,dy,perspective=spec['cfg']
        projection='perspective' if perspective else 'orthographic'
        assert page.evaluate(PREP,[path,projection])==projection
        fr=page.evaluate(FRAME,False)
        W,H=fr['css'];x0,y0=fr['pos']
        for step in (0,1):
            if step:
                x=round(x0+W/2);y=round(y0+H/2)
                page.mouse.move(x,y);page.mouse.down();page.mouse.move(x+dx,y+dy);page.mouse.up()
                fr=page.evaluate(FRAME,True)
            if step not in steps:continue
            assert fr['proj']==projection and fr['path']==path
            assert fr['pipeline']==('raycast-zbuffer' if mode=='software' else 'webgl-mesh')
            buf,alpha=decode(fr['png'])
            h,w=alpha.shape;filename=f'{mode}-{key}-occlusion-{step}.png'
            (out/filename).write_bytes(buf)
            for atom in steps[step]:
                case=targets(spec,step,atom,W,H)
                record=dict(id=path,turn=step,css=[W,H],screen=[x0,y0],drag=[dx,dy],file=filename,sha256=rhash(buf),
                            projection=projection,geometry=case)
                for side in ('covered','exposed'):
                    u,v=case[side];point=[x0+u,y0+v]
                    page.mouse.click(*point)
                    actual=page.evaluate(READ_SELECTION)
                    record[side]=dict(point=point,alpha=int(alpha[int(v*h/H),int(u*w/W)]),**actual)
                record['pass']=not record['covered']['active'] and record['covered']['id'] is None and record['exposed']['id']==atom and min(record[k]['alpha']for k in ('covered','exposed'))>=128
                print('occlusion',mode,key,step,atom,'ok' if record['pass'] else record,flush=True)
                checks.append(record)
            from symbols import capture
            checks[-1]['symbols']=capture(page,out,f'{mode}-{key}-occlusion-{step}',path,spec,step,W,H)
    return checks

def verify_occlusion(checks,folder):
    assert len(checks)==sum(len(ids)for cases in CHALLENGES.values() for ids in cases.values())
    for rec in checks:
        path=rec['id'];spec=dict(base=geometry(path),cfg=config(path));step=rec['turn']
        assert rec['drag']==list(spec['cfg'][:2])
        assert rec['geometry']==targets(spec,step,rec['geometry']['atom'],*rec['css'])
        buf=(folder/rec['file']).read_bytes();assert rhash(buf)==rec['sha256']
        alpha=decode(base64.b64encode(buf))[1]
        w,h=rec['css']
        for side in ('covered','exposed'):
            xy=rec['geometry'][side]
            assert np.max(np.abs(np.array(rec[side]['point'])-rec['screen']-xy))<1e-6
            assert int(alpha[int(xy[1]*alpha.shape[0]/h),int(xy[0]*alpha.shape[1]/w)])==rec[side]['alpha']>=128
        assert rec['pass'] and not rec['covered']['active'] and rec['covered']['id'] is None
        assert rec['exposed']['active'] and rec['exposed']['id']==rec['geometry']['atom']
    return len(checks)
