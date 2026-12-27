"""Select visible, connected sites in the shipped crystal UI using recorded draw calls.
No product selection or measurement API is called. Pixel coordinates only locate
finger targets; all lengths and angles come from the unprojected coordinates.
"""
from collections import defaultdict
from math import dist,floor
from itertools import combinations
import numpy as np
from scipy.spatial.distance import pdist,squareform,cdist
from checks import require,angle
from evidence import SRC,DIST,Evidence,cmdline,read
from depth import INSTRUMENT,trace
from screen import Screen
from touch import case,same,capture
from crystal_measure import projected
from readouts import tap,overlay,TEXT
from crystal_pairs import PAIRS

def locate(s,p,path,d):
    gl=trace(s);draws=gl['draws']
    n=len(p);largest=max(t['n']for t in draws)
    spheres=[t for t in draws if t['n']==largest and t['mode']==4][-n:]
    raw={};uv=projected(s,p,raw,path)
    x,y,w,h=s.area();d['viewCentreWH']=[x,y,w,h]
    d.update(maxDrawResidual=raw['maxDrawResidual_A'],maxPairwiseResidual=raw['maxModelviewResidual_A'])
    floor_z=np.array(raw['modelview_A'])[:,2]
    xy=np.asarray(uv)*[w,h]
    radii=[]
    for j in raw['drawOrderForEachAtom']:
        t=spheres[j];F=np.asarray(t['matrix']).reshape(4,4,order='F');P=np.asarray(t['projection']).reshape(4,4,order='F')
        radii.append(float(h*.5*P[1,1]*np.linalg.norm(F[:3,1])/abs(F[2,3])))
    # Occlusion by nearer spheres. Prefer separated visible positions; do
    # not attempt to measure through the front surface of a different sphere.
    gap=cdist(xy,xy)-np.asarray(radii)[None,:]
    gap[floor_z[:,None]>=floor_z[None,:]]=1000
    safe=np.minimum(gap.min(axis=1),np.minimum(xy,[w,h]-xy).min(axis=1))
    return uv,safe,xy

def choose(s,v,path,d):
    p=np.asarray([x[1:]for x in v['positions']]);uv,safe,xy=locate(s,p,path,d)
    graph=defaultdict(set)
    for a,b,k in v['links']:
        graph[a-1].add(b-1);graph[b-1].add(a-1)
    candidates=[]
    for b in graph:
        if v['id']=='I2-crystal':
            # The third atom belongs to a different molecule. No second bond is implied.
            pair=next(iter(graph[b]))
            options=[(pair,j)for j in range(len(p))if j not in (pair,b)]
        else:options=list(combinations(graph[b],2))
        for a,c in options:
            j=[a,b,c];clear=float(min(safe[j]));separation=float(min(pdist(xy[j])))
            if clear<1.5:continue
            score=min(25,clear)+min(75,separation)
            if v['id']=='I2-crystal':score-=3*dist(p[b],p[c])
            if v['id']=='MgO' and angle(p[a],p[b],p[c])>100:score-=100
            if v['id']=='blackP' and abs(dist(p[a],p[b])-dist(p[b],p[c]))<.01:score-=20
            candidates.append((score,j,clear,separation))
    require(candidates,'未定位到无遮挡的相连三点，须换视角复核')
    _,j,margin,minimum=max(candidates)
    d.update(clearance_px=margin,minSeparation_px=minimum,candidates=len(candidates))
    return j,[uv[i]for i in j]

def state(s,key,v,path,previous):
    k='lab/solid/'+key;caseid=k+'/tap'
    steps='1024×600 离线打开 #'+k+'，点测量，按记录中 # 序号点三点。对照 JSON 的 positions 和 unit。'
    ok=False
    with case(s,caseid,'P1',steps,'点选落在指定粒子，面板不挡画布，依次读出两点距离和三点夹角。',key+'-angle')as d:
        s.route(k);s.settle(3);initial=capture(s,d,'initial')
        require(initial['engine']==s.engine and initial['preference']==s.preference,'未按预期选择引擎')
        s.tap('mv:measure');s.settle(3)
        indices,uv=choose(s,v,path,d) if previous is None else (previous[caseid]['indices'],previous[caseid]['uv'])
        labels=[v['positions'][i][0]+'·#'+str(i+1)for i in indices]
        scale=1 if v['unit']=='Å'else v['cell']['lengths'][0]
        p=np.asarray([v['positions'][i][1:]for i in indices])*scale
        expected_pm=f'{floor(dist(p[0],p[1])*1000+.5+1.e-9)/10:.1f} pm'
        expected_angle=f'{angle(*p):.1f}°'
        d.update(uv=uv,indices=indices,targets=labels,world_A=p.tolist(),expectedDistance=expected_pm,expectedAngle=expected_angle,
            angleMeaning='I₂ 分子内轴与指向另一分子中原子的连线的几何夹角，非分子内键角。'if key=='I2-crystal'else'所选三点的几何夹角，以第二点为顶点。')
        d['taps']=[]
        for index,point in enumerate(uv):
            d['taps'].append(tap(s,0,point))
            if index==1 and key in PAIRS:d['distanceEvidence']=s.snapshot(key+'-distance')
        d['readoutClear']=overlay(s,d)
        d['buttons']=s.buttons('#tools button,#mode button,#measured button')
        d['bounds']=s.p.locator('.viewport').first.bounding_box()
        require(all(t['id']=='scene0'for t in d['taps']),'触点未传给画布')
        require(d['bounds']['y']+d['bounds']['height']<=d['taps'][-1]['readout'][1]+.1,'读数遮挡画布')
        require(all(' — '.join(labels[:i+1])in t['result']for i,t in enumerate(d['taps'])),'触点顺序或序号与预期不同')
        ok=True
    if not ok:return
    second=d['taps'][1]['result'];third=d['taps'][2]['result']
    s.e.record(k+'/numbers','标尺只按整组晶格统一恢复，读数与世界坐标吻合，精确至 0.1 pm 和 0.1°。',dict(
        targets=labels,scaleToAngstrom=scale,world_A=d['world_A'],angleMeaning=d['angleMeaning'],want=[expected_pm,expected_angle],got=[second,third]),
        expected_pm in second and expected_angle in third,'P0',steps,d.get('distanceEvidence'))
    s.e.record(k+'/labels','三个点选标签完整，标记框未盖到前一个标签文字。',dict(labels=d['overlay'],intersections=d['coveredGlyphBounds_px2']),d['readoutClear'],'P2',steps)
    with case(s,k+'/reset','P1',steps+'再点清除、复位。','清除与复位可用，原姿态恢复，文字未残留。')as r:
        r['buttons']=d['buttons']
        s.tap('clearPick');s.settle(3)
        r['cleared']=s.p.locator('#measured').inner_text()
        s.tap('mv:reset');s.settle(3)
        r['reset']=s.view()
        r['visible']=s.p.locator('#measured').is_visible()
        overlay(s,r)
        require('两点测距'in r['cleared']and not r['visible']and all(not q['labels']for q in r['overlay']),'未消除标记')
        require(same(initial,r['reset']),'姿态未还原')
        require(all(t['hit']and min(t['w'],t['h'])>=43.99 for t in r['buttons']),'有按钮命中或尺寸不达 44 CSS 像素建议')

def run(o):
    source=DIST/'data/models.json';library=DIST/'data/library.json'
    allm=read(source);assets={a['id']:a for a in read(library)['assets']}
    solid={k.split('/')[-1]:v for k,v in allm.items()if k.startswith('lab/solid/')}
    glb={i:DIST/'data/media'/(assets['lab/solid/'+i]['key']+'.glb')for i in solid}
    files=[source,library,SRC/'solid.js',SRC/'crystalComparisons.js',DIST/'app.js',DIST/'app.css',*glb.values()]
    other=o.out/'solid-readings-webgl.json'
    e=Evidence('solid-readings-'+o.engine.lower(),o.out,files+([other]if o.engine=='Auto'else []))
    previous=None
    if o.engine=='Auto':
        data=read(other)
        require(data['versionAtStart']==data['versionAtFinish']==e.data['versionAtStart'],'触摸参考与当前程序构建不同')
        require(all(e.data['input'][k]==v for k,v in data['input'].items()),'触摸参考与当前数据或模型文件不同')
        previous={c['id']:c['actual']for c in data['cases']}
    e.data['scope']='记录 WebGL 球心投影用于寻找可见触点，自动模式复用相同视口内的点。测量依据是原始世界坐标，与屏幕角度无关。未向课件注入测量值或强制设置选中状态。'
    with Screen(e,engine=o.engine,size=(1024,600))as s:
        if previous is None:s.p.add_init_script(INSTRUMENT)
        s.p.add_init_script(TEXT)
        for key in dict.fromkeys([*PAIRS,*solid]):
            state(s,key,solid[key],glb[key],previous)
        e.record('solid-readings/browser','离线页无脚本、外网或载入错误。',dict(errors=s.errors,failed=s.failed,external=s.external),not(s.errors or s.failed or s.external))
    e.save()
if __name__=='__main__':
    p=cmdline();p.add_argument('--engine',choices=['WebGL','Auto'],default='WebGL')
    run(p.parse_args())
