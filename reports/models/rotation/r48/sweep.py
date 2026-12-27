"""Supplementary paired taps for all stable rod-over-atom-centre candidates.
Choose the test points from geometry before reading the actual framebuffer.
"""
from occlusion import targets,READ_SELECTION
from probe import *
from replay import rows,write

def plan_pairs(spec,turn,W,H):
    a,b,R,nr,eye,s=angles(spec,W,H,turn)
    p,q=rays(project(a,eye),eye,a,b[:nr])
    eligible=np.flatnonzero((q.min(1)+.04<p.min(1))&(p.argmin(1)==np.arange(len(a))))
    tests=[];excluded=[]
    for idx in eligible:
        atom=int(idx)+1
        try: test=targets(spec,turn,atom,W,H)
        except (ValueError,AssertionError):
            # A margin of 1.25 CSS pixels is required around each click.
            excluded.append(atom)
            continue
        tests.append(test)
    return tests,excluded

def channels(image,loc,css):
    x,y=loc;w,h=css
    return image[int(y*image.shape[0]/h),int(x*image.shape[1]/w)].tolist()

def pair_ok(record):
    neg,pos=record['covered'],record['exposed']
    return (not neg['active'] and neg['id'] is None and pos['active'] and pos['id']==record['geometry']['atom']
            and min(neg['rgba'][3],pos['rgba'][3])>=128)

def sample_pairs(page,spec,turn,frame,png):
    tests,excluded=plan_pairs(spec,turn,*frame['css'])
    rec=dict(pairs=[],excluded=excluded)
    if tests:
        rgba=np.asarray(Image.open(BytesIO(png)).convert('RGBA'))
        for test in tests:
            result=dict(geometry=test)
            for side in ('covered','exposed'):
                loc=test[side]
                point=(np.array(frame['screen'])+loc).tolist()
                page.mouse.click(*point)
                read=page.evaluate(READ_SELECTION)
                result[side]=dict(point=point,rgba=channels(rgba,loc,frame['css']),**read)
            result['pass']=pair_ok(result)
            rec['pairs'].append(result)
    return rec

def replay_pairs(mode):
    root=OUT/'full'
    seen=[];excluded=[];count=frames=0
    for row in rows(root,mode):
        path=row['id'];name=path.rsplit('/',1)[1]
        spec=dict(base=geometry(path),cfg=config(path))
        for step,fr in enumerate(row['frames']):
            frames+=1
            tests,skipped=plan_pairs(spec,step,*fr['css'])
            record=fr['rodTap']
            assert record['excluded']==skipped
            assert [p['geometry'] for p in record['pairs']]==tests
            if skipped:excluded.append([path,step,skipped])
            if not tests:continue
            filename=f'{mode}-{name}-{step}.png'
            png=(root/'selected'/filename).read_bytes()
            assert rhash(png)==fr['png_sha256']
            pixels=np.asarray(Image.open(BytesIO(png)).convert('RGBA'))
            local=[]
            for r in record['pairs']:
                for side in ('covered','exposed'):
                    loc=r['geometry'][side]
                    assert (np.array(fr['screen'])+loc).tolist()==r[side]['point']
                    assert r[side]['rgba']==channels(pixels,loc,fr['css'])
                assert r['pass'] and pair_ok(r)
                count+=1
                local.append(dict(rearAtom=r['geometry']['atom'],frontRod=r['geometry']['rod'],
                                  covered=r['covered']['id'],exposed=r['exposed']['id']))
            seen.append(dict(id=path,turn=step,png=filename,checks=local))
    assert frames==876 and count>0
    return dict(scannedFrames=frames,testedFrames=len(seen),testedModels=len({i['id'] for i in seen}),pairs=count,
                excludedAtoms=sum(len(r[2]) for r in excluded),excluded=excluded,records=seen)

if __name__=='__main__':
    out={m:replay_pairs(m) for m in ('software','gpu')}
    assert out['software']['pairs']==out['gpu']['pairs']
    a,b=[{r['id']:r for r in rows(OUT/'full',m)} for m in ('software','gpu')]
    assert a.keys()==b.keys()
    count=0
    for name in a:
        for u,v in zip(a[name]['frames'],b[name]['frames']):
            one,two=u['rodTap'],v['rodTap']
            assert one['excluded']==two['excluded']
            assert len(one['pairs'])==len(two['pairs'])
            for x,y in zip(one['pairs'],two['pairs']):
                assert x['geometry']==y['geometry']
                for side in ('covered','exposed'):
                    assert all(x[side][k]==y[side][k] for k in ('active','id','point'))
                count+=1
    assert count==out['software']['pairs']
    for part in out.values():part['matchingPairedPositionsAndResults']=count
    for m,rec in out.items():print(m,{k:v for k,v in rec.items() if k not in ('records','excluded')})
    write(OUT/'rod-taps.json',out)

