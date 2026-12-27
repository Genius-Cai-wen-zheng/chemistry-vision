"""Touch real crystal fragments and check the pm/degree answers against deposited coordinates.
Projection matrices only locate targets. All lengths and angles use world coordinates.
A second profile replays the *same* viewport coordinates in the automatic renderer.
"""
from itertools import combinations
from math import dist
import re,numpy as np
from scipy.spatial.distance import pdist,cdist
from scipy.spatial.transform import Rotation
from scipy.optimize import linear_sum_assignment
from models import read_glb
from screen import Screen
from depth import INSTRUMENT,trace
from touch import case,capture,same
from evidence import SRC,DIST,Evidence,read,cmdline,sha
from crystal_data import FRAGMENTS
from checks import require,xyz,angle

def projected(s,p,d,glb):
    gl=trace(s,True)
    draws=gl['draws'];n=len(p)
    largest=max(t['n']for t in draws)
    balls=[t for t in draws if t['n']==largest and t['mode']==4][-n:]
    require(len(balls)==n and largest>250,'原子球绘制次数不符')
    uv=[];centers=[]
    for t in balls:
        F=np.asarray(t['matrix']).reshape((4,4),order='F')
        P=np.asarray(t['projection']).reshape((4,4),order='F')
        q=P@F[:,3]
        uv.append([float(.5+.5*q[0]/q[3]),float(.5-.5*q[1]/q[3])])
        centers.append(F[:3,3])
    # For crystals Three.js can sort draw calls by material and depth.
    # The unmodified exported root quaternion gives an independent way to
    # identify the indices, including symmetry-equivalent terminal oxygens.
    root,_,_=read_glb(glb.read_bytes())
    R=Rotation.from_quat(root['nodes'][0]['rotation'])
    C=R.apply(p-p.mean(axis=0));U=np.array(centers)
    cost=cdist(C,U-U.mean(axis=0))
    i,match=linear_sum_assignment(cost)
    d['maxDrawResidual_A']=float(np.max(cost[i,match]))
    d['drawOrderForEachAtom']=match.tolist()
    uv=[uv[j]for j in match];centers=U[match].tolist()
    require(d['maxDrawResidual_A']<1e-5,'导出姿态与绘制姿态不符')
    d['maxModelviewResidual_A']=float(max(abs(pdist(centers)-pdist(p))))
    d['modelview_A']=[list(c)for c in centers]
    require(d['maxModelviewResidual_A']<1e-5,'实际绘制坐标距离偏离世界坐标')
    return uv

def probe(s,key,m,prior,glb):
    k='lab/solid/'+key;v=m[k];quartz=key=='quartz'
    steps='1024×600，进入 #'+k+'。'+('石英先点中心、桥氧。依次取中心硅、桥氧和相邻硅。'if quartz else '依次点 O、中心和另一个 O，循环至每个氧。')
    numeric=[]
    with case(s,k+'/measure','P1',steps+'按模型序号对照原坐标。','距离乘 100 后以 pm 保留一位，三点夹角以第二点为顶点。重新点选和清除有效。',key+'-reading')as d:
        s.route(k);s.settle(4);initial=capture(s,d,'initial')
        d['controls']=s.buttons('#tools button,#mode button')
        require(initial['engine']==s.engine and initial['preference']==s.preference,'渲染器与测试配置不同')
        if quartz:
            s.tap('repeat:2');a=capture(s,d,'oneSi')
            s.tap('repeat:3');b=capture(s,d,'bridging')
            require(not same(initial,b)and not same(a,b),'石英层级没有变化')
        s.tap('mv:measure');s.settle(3)
        atoms=v['positions'][:9]if quartz else v['positions']
        p=xyz(atoms)
        if prior is None:uv=projected(s,p,d,glb)
        else:uv=prior[k+'/measure']['uv']
        d['uv']=uv
        x,y,w,h=s.area();d['centerRect']=[x,y,w,h]
        triples=[(0,i,4+i)for i in range(1,5)]if quartz else [(i,0,i%(len(p)-1)+1)for i in range(1,len(p))]
        d['readings']=[]
        for seq,(a,b,c)in enumerate(triples):
            if seq:s.tap('clearPick');s.settle(2)
            keyList=[atoms[i][0]+'·#'+str(i+1)for i in (a,b,c)]
            line=dict(expected=keyList,length_pm=dist(p[a],p[b])*100,angle_deg=angle(p[a],p[b],p[c]),screen=[])
            d['readings'].append(line)
            for i in [a,b,c]:
                u,q=uv[i];px,py=x+(u-.5)*w,y+(q-.5)*h
                require(0<u<1 and 0<q<1,'原子中心超出视口')
                hit=s.p.evaluate('''([x,y])=>{
                  let el=document.elementFromPoint(x,y),r=document.querySelector('#measured').getBoundingClientRect()
                  return {x,y,layer:el?.closest('#measured')?'readout':el?.tagName,rect:[r.left,r.top,r.width,r.height]}
                }''',[px,py])
                line.setdefault('targets',[]).append(hit)
                s.p.touchscreen.tap(px,py);s.settle(2)
                line['screen'].append(s.p.locator('#measured').inner_text())
            first,second,third=line['screen']
            require(keyList[0]in first and ' — '.join(keyList[:2])in second and ' — '.join(keyList)in third,'实测触点序号或顺序错误')
            numeric.append(dict(target=keyList,wantLength='%0.1f pm'%line['length_pm'],wantAngle='%0.1f°'%line['angle_deg'],
                                gotLength=second,gotAngle=third))
        d['clear']=s.buttons('#measured button')
    if numeric:
        s.e.record(k+'/numeric','已成功选中三点的读数与世界坐标一致，按 pm 和 ° 保留一位。触及失败另行列出。',numeric,
                    all(v['wantLength']in v['gotLength']and v['wantAngle']in v['gotAngle']for v in numeric),'P0',steps)
    with case(s,k+'/restore','P1',steps+'清除本次测量，隐藏连杆，切换正交，点复位。','测量、清除、复位、局部层级在屏内可点，恢复原始姿态，不留旧读数。',key+'-reset')as d:
        d['buttons']=s.buttons('#tools button,#mode button,#measured button')
        require(all(t['hit']and min(t['w'],t['h'])>=43.99 for t in d['buttons']),'控件中心或尺寸不符合 44 CSS px 建议')
        if not s.p.locator('[data-act="clearPick"]').count():s.tap('mv:reset');s.settle();raise ValueError('前序测量未形成结果，须以上一步判断为准')
        s.tap('clearPick');d['cleared']=s.p.locator('#measured').inner_text()
        require('两点测距'in d['cleared'],'清除后文字未还原')
        before=capture(s,d,'before')
        s.tap('mv:links');d['linksOff']=s.view()
        s.tap('mv:projection');d['ortho']=s.view()
        s.tap('mv:reset');s.settle(3)
        d['reset']=s.view()
        require(not same(before,d['linksOff'])and d['ortho']['projection']=='orthographic','隐藏连线或正交无效')
        require(s.p.locator('#measured').is_hidden()and same(initial,d['reset']),'复位后与初始状态不同')

def run(o):
    files=[SRC/'localStructure.js',SRC/'localSites.json',DIST/'app.js',DIST/'app.css',DIST/'data/models.json']
    library=DIST/'data/library.json'
    index={v['id']:v for v in read(library)['assets']}
    glb={k:DIST/'data/media'/(index['lab/solid/'+k]['key']+'.glb')for k in FRAGMENTS}
    files+=[library,*glb.values()]
    previous=o.out/'fragment-touch-webgl.json'
    e=Evidence('fragment-touch-'+o.engine.lower(),o.out,files+([previous]if o.engine!='WebGL'else []))
    prior=None
    if o.engine!='WebGL':
        data=read(previous)
        require(e.data['versionAtStart']==data['versionAtStart']==data['versionAtFinish'],'按钮与定位依据使用不同版本')
        require(all(e.data['input'][k]==v for k,v in data['input'].items()),'两个配置的应用或数据文件不同')
        prior={c['id']:c['actual']for c in data['cases']}
    models=read(DIST/'data/models.json')
    with Screen(e,engine=o.engine,size=(1024,600))as s:
        if not prior:s.p.add_init_script(INSTRUMENT)
        for key in FRAGMENTS:probe(s,key,models,prior,glb[key])
        e.record('fragments/browser','浏览器离线，无网络请求失败和脚本异常。',dict(errors=s.errors,failed=s.failed,external=s.external),not(s.errors or s.failed or s.external))
    e.save()
if __name__=='__main__':
    p=cmdline();p.add_argument('--engine',choices=['WebGL','Auto'],default='WebGL')
    run(p.parse_args())
