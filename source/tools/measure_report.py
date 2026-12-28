"""Recompute endpoint, tap and layout evidence. Python 3.11+, standard library.

Run in a restored developer checkout after making the standalone library and
the two measurement logs. --evidence can also point to an archived run.
Never count passive screenshot timestamps as hardware motion-to-photon times.
"""
import argparse,csv,hashlib,json,math,statistics
from pathlib import Path

def sha(p):
    with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()

def theta(points):
    a,b,c=points
    u,v=[[x-y for x,y in zip(p,b,strict=True)]for p in [a,c]]
    assert 2<=len(u)==len(v)<=3 and math.hypot(*u)*math.hypot(*v)>0
    dot=sum(x*y for x,y in zip(u,v))/(math.hypot(*u)*math.hypot(*v))
    assert math.isfinite(dot)
    return math.degrees(math.acos(max(-1,min(1,dot))))

def hits(d):
    for b in d['layout']['buttons']:
        assert b['hit'] and min(b['width'],b['height'])>=43.99
    return min(min(b['width'],b['height'])for b in d['layout']['buttons'])

def angle_check(d):
    pts=d['glbCentres']
    value=theta([pts[i-1][:3]for i in d['taps']])
    assert abs(value-d['expectedAngle'])<1e-6
    line=d['afterTap'][-1]
    assert '空间角' in line and '%.1f°'%value in line
    for i in d['taps']:assert '#'+str(i) in line
    first,face,side,back=d['states']
    assert first['hash']==back['hash'] and len(first['hash'])==64
    assert first['projection']==back['projection']=='perspective'
    assert face['projection']==side['projection']=='orthographic'
    assert [s['tag']for s in d['states']]==['picked','front','side','back']
    for s in d['states']:
        assert s['frames']and all(p['v']==line for p in s['frames'])
        assert s['projected']==s['frames'][-1]['points']
    angle=theta(face['projected'])
    assert abs(value-angle)<.005
    a,b,c=side['projected']
    assert math.dist(a,c)<.03
    if value>179.99999:assert math.dist(a,b)<.03
    delta=max(math.dist(x,y)for x,y in zip(first['projected'],back['projected']))
    assert delta<.01
    assert len(d['sampleAtDelay'])==3
    for sample,state in zip(d['sampleAtDelay'],[face,side,back],strict=True):
        assert sample['click']['act']=='angleLook:'+state['tag']
        assert [x['busy']for x in sample['cycle']]==['true',None]
        if not d['reduced']:assert sample['cycle'][0]['text']=='转动中'
        assert max(x['overflow'] for x in sample['cycle'])<=1
        assert sample['cycle'][1]['time']>=state['frames'][-1]['time']-.5
    layout=d['layout']
    assert layout['horizontal']<=1 and layout['overflow']<=1
    assert layout['area']['bottom']<=layout['line']['y']+.5 and layout['line']['bottom']<=layout['tools']['y']+.5
    assert len(layout['buttons'])==4
    return {'glbDegrees':value,'frontScreenDegrees':angle,'frontErrorDegrees':abs(value-angle),
        'edgeGapPx':math.dist(a,c),'restoredGapPx':delta,'minTargetCSS':hits(d),
        'canvasRestored':back['hash'],'activeLabels':line}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--evidence',type=Path,default=Path('work/measure-views'))
    p.add_argument('--page',type=Path,default=Path('output/ChemistryVision-3D.html'))
    p.add_argument('--out',type=Path,default=Path('work/measure-views/report'))
    opt=p.parse_args()
    root=opt.evidence
    read=lambda f:json.loads(f.read_bytes())
    stats=read(root/'results.json')
    summary={'librarySHA':sha(opt.page),'mathSHA':sha(root/'results.json'),'qaSHA':sha(Path(__file__).with_name('measure_view_qa.py')),
        'cameras':stats['totals'],'bench':'Linux headless browser simulation only','engines':{}}
    assert len(stats['models'])==len(set(m['id']for m in stats['models']))==438
    assert len(stats['timeline'])==6 and len(stats['refused'])==7
    for key in ('sites','anglePairs','extra','linear','occluded'):
        assert sum(d[key] for d in stats['models'])==stats['totals'][key]
    assert stats['totals']['insufficientSites']==sum(d['sites']<3 for d in stats['models'])==14
    assert stats['totals']['companionPairs']==2*(stats['totals']['anglePairs']+stats['totals']['extra'])
    assert all(0<=n<2e-7 for n in stats['maxAbs'].values())
    rows=[];cohort=None
    for engine in ['software','webgl','firefox']:
        files=root/'browser'/engine
        r=read(files/'observations.json')
        assert r['engine']==engine and r['complete'] and r['errors']==[]
        assert r['inputs']['ChemistryVision-3D.html']==summary['librarySHA'] and r['inputs']['script']==summary['qaSHA']
        assert (r['delivery']=='local file' and not r['requests']) if engine=='firefox' else (r['delivery']=='intercept' and set(r['requests'])=={'https://measure.invalid/'})
        delays=[];witnesses=[];seen=set();observations=[]
        for d in r['cases']:
            route=d['route'];w,h=d['size'];idx=d['index']
            result=angle_check(d)
            key=(route,idx,w,h,tuple(d['taps']),d['reduced'])
            assert key not in seen
            seen.add(key)
            entry=dict(engine=engine,version=r['version'],route=route,pane=idx,width=w,height=h,reduced=d['reduced'],**result)
            for name,hsh in d.get('snapshots',{}).items():
                assert name==Path(name).name and sha(files/name)==hsh
            for hit in d['sampleAtDelay']:
                delays.append(hit['cycle'][1]['time']-hit['click']['at'])
                witnesses.append(hit['changedLater'])
            rows.append(entry);observations.append(result)
        if cohort is None:cohort=seen
        assert len(seen)==18 and seen==cohort
        summary['engines'][engine]={'version':r['version'],'delivery':r['delivery'],'sha':sha(files/'observations.json'),
          'cases':len(observations),'transitions':len(delays),'witnessesUpdatedLater':sum(witnesses),
          'wallClockMsToIdle':{'median':statistics.median(delays),'max':max(delays)},
          'maxFrontErrorDeg':max(e['frontErrorDegrees']for e in observations),
          'maxSideGapPx':max(e['edgeGapPx']for e in observations),'minControlCSS':min(e['minTargetCSS']for e in observations)}
    opt.out.mkdir(exist_ok=True,parents=True)
    with (opt.out/'cases.csv').open('w',encoding='utf-8-sig',newline='')as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    (opt.out/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=1)+'\n')
    print(len(rows),'browser cases,',sum(v['transitions']for v in summary['engines'].values()),'button transitions checked')

if __name__=='__main__':main()
