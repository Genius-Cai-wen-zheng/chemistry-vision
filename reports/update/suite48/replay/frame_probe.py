"""Recompute simulation quantiles from callback intervals. No real-time work here."""
from pathlib import Path
import csv,json,hashlib,math,argparse,collections
def sha(f):
    with f.open('rb')as src:return hashlib.file_digest(src,'sha256').hexdigest()
def cell(rows):
    assert rows and all('ms'in x and math.isfinite(x['ms']) and x['ms']>=0 for x in rows)
    rank=(len(rows)*95+99)//100
    selected=sorted(rows,key=lambda x:x['ms'])[rank-1]
    return dict(N=len(rows),rank=rank,valueMs=selected['ms'],witness=selected,beyond33_3=sum(x['ms']>33.3 for x in rows))
def intervals(x,step):
    v=x['intervalsMs'];values=[dict(turn=step,position=i,ms=t)for i,t in enumerate(v,1)]
    assert len(v)==x['n'] and cell(values)['valueMs']==x['p95Ms']
    return values
def analyze(read):
    result={};touch={};cold={};service={}
    clock=read('raw/simulation.json');seen={}
    def metrics(d):
        for x in d['cases']:
            a=x['actual']
            if 'valueMs'in a and 'targetMs'in a:
                assert x['id']not in seen and x['severity']=='P2'
                seen[x['id']]=dict(value=a['valueMs'],goal=a['targetMs'],observed=x['conclusion'])
                assert (a['valueMs']<=a['targetMs'])==(x['conclusion']=='通过')
    metrics(clock)
    for name in ['auto','canvas','webgl']:
        key='touch-'+name
        data=read('raw/'+key+'.json');rows={x['id']:x['actual']for x in data['cases']}
        first=rows['OFFLINE/lab/mol/H2O'];d=rows['STABILITY/lab-motion-lab']
        # Keep rAF-presentation waits separate from drag rAF intervals.
        frames=cell(intervals(rows['TOUCH/drag-release-retouch']['drag'],0));gestures=[]
        for label in ['drag-release-retouch','pinch-to-drag','out-of-canvas','cancel']:
            v=rows['TOUCH/'+label]
            for i,e in enumerate(v['events'],1):
                if 'nextFrame'in e:gestures.append(dict(action=label,event=e['type'],position=i,ms=e['nextFrame']))
        delay=cell(gestures)
        motion=cell([x for t in d['turns']for x in intervals(t['playing'],t['n'])])
        assert len(d['turns'])==20 and motion['N']==d['activeFrames']
        assert frames['valueMs']==data['simulatorTiming']['dragIntervalP95Ms']==seen[key+'/ROTATE']['value']
        assert delay['valueMs']==data['simulatorTiming']['eventToRafP95Ms']and delay['N']==data['simulatorTiming']['eventSamples']
        assert motion['valueMs']==d['activeFrameP95Ms']==seen[key+'/MOTION']['value']
        assert first['launchToFirstRotationMs']==seen[key+'/OFFLINE']['value']
        heap={n:round(v['afterGC']['JSHeapUsedSize']/1048576,3)for n,v in d['samples'].items()}
        assert set(heap)=={'0','5','10','15','20'}
        touch[key]=dict(turns=len(d['turns']),engine=first['canvas']['engine'],pipeline=first['canvas']['pipeline'],
                  startToModelMs=first['launchToSampleMs'],startToRotationMs=first['launchToFirstRotationMs'],
                  eventToCallback=delay,drag=frames,motion=motion,heapAfterGCMiB=heap,delta=d['heapDeltaAfterGCMiB'])
    extra=read('raw/cold-recheck.json');metrics(extra)
    for row in extra['cases']:
        q=row['actual'];k=row['id'].split('/')[0]
        if 'drag' in q:
            a=cell(intervals(q['drag'],1));b=cell(intervals(q['playing'],1))
            assert a['valueMs']==seen[k+'/dragP95']['value']and b['valueMs']==seen[k+'/motionP95']['value']
            cold[k]=dict(drag=a,motion=b,firstMs=q['launchToFirstRotationMs'],eventToRafP95Ms=q['eventToRafP95Ms'],devices=q['gpuDeviceFiles'],capability=q['capability'],action=q['collisionAction'])
        if 'coldToZoomMs'in q:cold['Firefox']=dict(modelMs=q['coldToModelMs'],zoomMs=q['coldToZoomMs'])
    speed=read('raw/service-speed.json');metrics(speed)
    for r in speed['cases']:
        a=r['actual'];k=r['id']
        if 'toRotationMs'in a:
            service[k]={j:a[j]for j in ('printedAddressMs','toContextMs','toSelectorMs','toModelMs','toRotationMs','capability')}
            assert a['toRotationMs']==seen[k+'/elapsed']['value']
    assert len(seen)==24 and len(service)==2 and len(cold)==4
    return dict(measurements=seen,counts=dict(collections.Counter(v['observed']for v in seen.values())),touch=touch,cold=cold,service=service)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--out',type=Path,required=True);opts=p.parse_args()
    summary=analyze(lambda k:json.loads((opts.root/k).read_text()))
    with opts.out.open('x')as f:json.dump(summary,f,ensure_ascii=False,indent=1)
    print(summary['counts'])
