"""Independently replay the controlled alignments from the archived source PNGs."""
from axes import *
def verify():
    root=OUT/'axis'
    result={}
    for mode in ('software','gpu'):
        batch=read(root/f'{mode}.json')
        assert batch['app_sha256']==EXPECTED and batch['nice']>=7 and batch['finished']
        assert not batch['pageErrors'] and not batch['external'] and batch['offlineAfterLoad']
        assert sorted(batch['requests'])==['app.css','app.js','index.html']
        assert len(batch['cases'])==len(CASES)
        cases=[]
        for (name,n),row in zip(CASES,batch['cases']):
            path=modelpath(name);W,H=row['frames'][0]['css']
            cfg=plan(path,n,W,H);assert cfg==row['config']
            spec=dict(base=geometry(path),cfg=(*cfg['drag'],False))
            observations=[]
            for step,info in enumerate(row['frames']):
                imgpath=root/info['file'];buf=imgpath.read_bytes()
                assert rhash(buf)==info['png_sha256']
                fr={'css':info['css'],'png':base64.b64encode(buf).decode(),'pos':info['screen'],'proj':'orthographic','pipeline':info['pipeline']}
                test=score(spec,mode,step,fr);new=test[0];new['file']=imgpath.name
                new['pick']['actual']=info['pick']['actual']
                assert new==info
                observations.append(test)
            assert row['delta']==compare(observations)
            assert not row['issues'] and not verdict(mode,row['frames'],row['delta'])
            alpha=decode(fr['png'])[1]
            h,w=alpha.shape
            a,b,R,nr,eye,s=angles(spec,W,H,True)
            control=counterfactual(path,cfg['first'],n,a,b,s*w/W,w,h,alpha)
            assert control==row['control']
            assert control['robust']>=5 and control['rigidMatch']==control['robust'] and not control['alternativeMatch']
            cases.append(dict(id=path,order=n,bond=cfg['bond'],drag=cfg['drag'],
                startGap=cfg['projectedGapBefore'],endGap=cfg['projectedGapAfter'],**control))
        from occlusion import verify_occlusion
        blocked=verify_occlusion(batch['occlusion'],root)
        result[mode]=dict(occlusionPairs=blocked,tests=len(cases),robust=sum(c['robust'] for c in cases),matched=sum(c['rigidMatch']for c in cases),
                          alternative=sum(c['alternativeMatch'] for c in cases),cases=cases)
    save(OUT/'axis-results.json',result)
    return result
if __name__=='__main__':
    result=verify()
    print([(m,row['robust'],row['matched']) for m,row in result.items()])
