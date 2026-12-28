"""Recompute the values displayed after selecting every site in small models.

The camera renderer can reorder spheres. Use the unordered set of model numbers
and the pair distance, both invariant under permutation for a two-site model.
"""
import math,io,csv,re
from collections import Counter
def selected_ids(text):
    return sorted(int(i) for i in re.findall(r'·#(\d+)',text))
def distance_pm(text):
    m=re.findall(r'([0-9]+[.][0-9]) pm',text)
    assert len(m)==1,text
    return float(m[0])
def recompute(indexed,keys):
    measurements=[];comparison=[]
    for g,k in keys:
        c=indexed[g,k];d=c['actual']
        if c['conclusion']!='通过' or k.endswith('/hint'):continue
        if k.startswith('mixed-'):
            obs=[]
            for j,a in enumerate(d['observations']):
                w=a['worldA'];seq=a['indices'];traces=[t['result'] for t in a['taps']]
                assert a['i']==(j%2) and len(seq)==min(len(w),3)
                assert all(selected_ids(traces[n])==sorted(i+1 for i in seq[:n+1])for n in range(len(seq)))
                dist=math.dist(w[seq[0]],w[seq[1]])*100
                assert abs(dist-a['pm'])<1e-6 and abs(distance_pm(traces[1])-dist)<.050001
                deg=None
                if len(seq)==3:
                    x,y,z=(w[i]for i in seq);p=math.dist(x,y);q=math.dist(y,z);r=math.dist(x,z)
                    deg=math.degrees(math.acos(max(-1,min(1,(p*p+q*q-r*r)/(2*p*q)))))
                    assert abs(deg-a['angleDeg'])<1e-5 and f'{deg:.1f}°'in traces[2]
                else:assert not a['controls']and '°'not in traces[1] and '测角'not in traces[1]
                obs.append(dict(model=a['model'],side=a['i'],measured=traces[-1],distancePm=dist,angleDeg=deg))
            assert len(obs)==3
            comparison.append(dict(id=k,hint=d['hint'],steps=obs))
        elif k.startswith(('two-','solid-')):
            solid=k.startswith('solid-')
            if solid:
                w=[x[1:]for x in d['positions']];factor=d['cell']['lengths'][0]
                assert len(w)==d['siteCount'] and d['cell']['lengthUnit']=='Å' and d['angstromPerUnit']==factor>0
                assert '分子'not in d['initial']+d['text']
                starts=d['initial'];expected=d.get('expectedPm');end=d['tools']
            else:
                w=d['worldA'];factor=1;starts=d['hint'];expected=d['distancePm'];end=d['observedAngleControls']
            n=len(w);t=d['text']
            assert n in (1,2)and not end and '°'not in t and selected_ids(t)==list(range(1,n+1))
            assert not selected_ids(d['cleared'])
            distance=display=None
            if n==2:
                distance=math.dist(*w)*factor*100;display=distance_pm(t)
                assert abs(expected-distance)<1e-5 and abs(display-distance)<.050001
            else:assert 'pm'not in t
            hint=indexed[g,k+'/hint']
            assert hint['actual']['text']==t
            passed=hint['conclusion']=='通过'
            if passed:
                if solid:
                    assert (n==1 and '全部'in t)or(n==2 and '仅测距'in t)
                else:assert '双原子分子'in t and '仅测距'in t
            else:assert '再选一点测角'in t or '再选一点测距'in t
            measurements.append(dict(key=k,group=g,route=d['route'],count=n,angstromPerUnit=factor,expectedPm=distance,displayPm=display,initial=starts,text=t,cleared=d['cleared'],hint=hint['conclusion']))
    return dict(measurements=measurements,mixed=comparison)
def export(x):
    f=io.StringIO(); w=csv.writer(f)
    w.writerow(['编号','取证批次','资源路径','可选粒子','1 单位折合 Å','预计 pm','实显 pm','初始文字','点完所有粒子后的文字','清除后的文字','提示判定 P2'])
    for q in x['focus']['measurements']:
        w.writerow([q[k]for k in ('key','group','route','count','angstromPerUnit','expectedPm','displayPm','initial','text','cleared','hint')])
    return f.getvalue().encode('utf-8-sig')
