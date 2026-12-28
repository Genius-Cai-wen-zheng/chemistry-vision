"""4K review. Check glyph bounds against actual clipping ancestors. R50 angle audit. Only built assets, visible controls and passive graphics readback.
Usage from project root after fixture.py: taskset -c 0,1 python -B suite50/angle.py --root suite50 --part gpu
"""
from pathlib import Path
import argparse, os, sys, itertools, json, traceback, math, re
sys.path.insert(0,str(Path.cwd()/'acceptance'))
args=argparse.ArgumentParser()
args.add_argument('--root',required=True,type=Path)
args.add_argument('--part',choices=('gpu','cpu','files'),required=True)
args.add_argument('--name')
args.add_argument('--only',nargs='*')
args.add_argument('--seed',default='angles-gpu')
o=args.parse_args()
os.environ['CHEM_DIST']=str(o.root/'runtime/dist');os.environ['CHEM_SRC']=str(o.root/'runtime/src')
for n in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):os.environ[n]='1'
import numpy as np
from scipy.spatial.distance import pdist
from screen import Screen,TRACE,CANVAS
from depth import INSTRUMENT
from evidence import DIST,read,Evidence,sha,dump
from readouts import TEXT,overlay
from playwright.sync_api import sync_playwright
out=o.root/'supplement';out.mkdir(exist_ok=True)
name=o.name or 'angles-'+o.part
assert not (out/(name+'.json')).exists()
files=[DIST/'app.js',DIST/'app.css',DIST/'guides/使用指南.md',DIST/'data/models.json',DIST/'examples/polarity.html',DIST.parent/'output/ChemistryVision-3D.html',*(DIST/'skill').rglob('*.md')]
e=Evidence(name,out,files)
e.data.update(command=f'python -B replay/angle_recheck.py --root work/seewo-audit/suite50 --part {o.part} --name {name}{" --only 3840" if o.part=="cpu" else ""}',scriptSHA=sha(__file__),selection=o.only,seed=o.seed,
 method='选点用 WebGL 实际球心投影，软件与 Firefox 按视口短边传递相对点位。距离和空间角以发行文件世界坐标为准，GPU 阶段以最后一帧提交的模型视图矩阵复核刚体变换。截图只检查界面。')
models=read(DIST/'data/models.json')
def model(k):return models['lab/mol/'+k]
def coords(k):return np.array([a[1:]for a in model(k)['positions']],dtype=float)
def angle(p):
    u,v=p[0]-p[1],p[2]-p[1]
    return float(np.degrees(np.arccos(np.clip(np.dot(u,v)/(np.linalg.norm(u)*np.linalg.norm(v)),-1,1))))
def style(d): return re.sub('[^a-zA-Z0-9-]','-',d)
def snap(s,key,d):
    # PNG lossless, no resizing for normal screenshots.
    dest=out/name/(style(key)+'.png'); dest.parent.mkdir(exist_ok=True)
    s.p.screenshot(path=str(dest),timeout=45000)
    d['screenshot']=str(dest.relative_to(out))
    return d['screenshot']
def assertw(value,why):
    if not value:raise AssertionError(why)
def camera(s,i,k):
    a=s.p.evaluate('''i=>{
      const x=document.querySelector('#scene'+i+' canvas:first-child'),r=x.getBoundingClientRect(),a=_traceCanvas(x)
      let n=Math.max(...a.draws.filter(t=>t.mode===4).map(t=>t.n))
      return {view:[r.x,r.y,r.width,r.height],engine:a.engine,pipeline:a.pipeline,projection:a.projection,n,
        draws:a.draws.filter(t=>t.mode===4&&t.n===n).slice(-64)}
    }''',i)
    world=coords(k);N=len(world);draw=a.pop('draws')[-N:]
    assertw(a['engine']=='WebGL' and len(draw)==N and a['n']>250,'无完整 WebGL 球体记录')
    assertw(all(t['depth'] and t['write'] for t in draw),'缺深度测试或写入')
    F=np.array([np.array(t['matrix']).reshape((4,4),order='F') for t in draw])
    P=np.array(draw[-1]['projection']).reshape((4,4),order='F')
    assertw(all(t['projection']==draw[-1]['projection'] for t in draw),'投影不一致')
    q=F[:,:,3]@P.T;uv=.5+(.5*q[:,:2]/q[:,3:4])*np.array([1,-1])
    view=F[:,:3,3];r=np.linalg.norm(F[:,0:3,0],axis=1)
    R=F[0,:3,:3]/r[0]
    shift=view-world@R.T
    err=float(np.max(np.abs(pdist(world)-pdist(view))))
    rigid=float(np.max(np.abs(shift-shift.mean(axis=0))))
    w,h=a['view'][2:];scaled=(uv-.5)*np.array([w,h])/min(w,h)
    a.update(model=k,modelViewF32=F.tolist(),P=P.tolist(),properDet=float(np.linalg.det(R)),depthTest=True,
        pairwiseErrorA=err,rigidResidualA=rigid,uv=uv.tolist(),norm=scaled.tolist(),xyz=view.tolist(),radius=r.tolist(),
        orthographic=abs(float(P[3,3])-1)<1e-7)
    return a
def rigid(d):
    for f in d:
        assertw(f['pairwiseErrorA']<2e-5 and abs(f['properDet']-1)<1e-5 and f['rigidResidualA']<2e-5,'坐标非刚体变换或发生镜像')
def best(k,f):
    # Pick among visible equivalent H, or C-C-C sites. Use screen projection
    # for reachability only. No angle or chemical claim comes from pixels.
    pts=np.array(f['xyz']);uv=np.array(f['uv']);r=np.array(f['radius']);P=np.array(f['P'])
    w,h=f['view'][2:]
    rad=abs(P[0,0])*r*w*.5/((-pts[:,2]) if not f['orthographic'] else 1)
    xy=uv*np.array([w,h])
    def score(t):
        separation=min(np.linalg.norm(xy[i]-xy[j]) for i,j in itertools.combinations(t,2))
        margin=min((np.linalg.norm(xy[i]-xy[j])-rad[j] for i in t for j in range(len(pts))if i!=j and pts[j,2]+r[j]>pts[i,2]+r[i]),default=1000)
        return min(separation,margin)+separation*.001
    if k in ('H2O','NH3','CH4'):triples=[(i,0,j) for i,j in itertools.combinations(range(1,len(pts)),2)]
    elif k=='C6H6':triples=[((i+5)%6,i,(i+1)%6) for i in range(6)]
    elif k=='CO2':triples=[(0,1,2)]
    elif k in ('lacticR','lacticS'):
        triples=[(0,3,4),(0,3,5),(4,3,5),(1,5,2),(2,5,3),(1,5,3)]
    t=max(triples,key=score)
    return list(t),float(score(t))
def tap(s,index,pt):
    x,y,w,h=s.area('#scene'+str(index)+' canvas:first-child')
    a=x+pt[0]*min(w,h);b=y+pt[1]*min(w,h)
    offset=getattr(s.p,'offset',(0,0))
    m=s.p.evaluate('''([x,y])=>{const el=document.elementFromPoint(x,y);return {xy:[x,y],hit:el?.tagName,owner:el?.closest('.viewport,#measured')?.id}}''',[a-offset[0],b-offset[1]])
    m['pageXY']=[a,b]
    s.p.touchscreen.tap(a,b);s.settle(3)
    m['result']=s.p.locator('#measured').inner_text()
    return m
def wait(s):
    s.p.wait_for_function('()=>!document.querySelector("#angleTools [aria-busy=true]")',timeout=18000)
    s.settle(4)
def gui(s,v):
    m=s.p.locator('#measured')
    v.update(text=m.inner_text() if m.is_visible() else '',buttons=s.buttons('#angleTools button,#measured button'),
        layout=s.p.evaluate('''()=>{
          let rect=t=>{let r=t.getBoundingClientRect();return [r.x,r.y,r.width,r.height]}
          return {vw:innerWidth,vh:innerHeight,scroll:[document.documentElement.scrollWidth,document.documentElement.scrollHeight],
            areas:[...document.querySelectorAll('.viewport,.readoutLine,#measured,#angleTools')].map(t=>[t.id||t.className,rect(t)]),
            text:[...document.querySelectorAll('#measured b,#angleTools button')].map(t=>[t.textContent,t.clientWidth,t.scrollWidth,t.clientHeight,t.scrollHeight]),
            offline:!navigator.onLine}
        }'''))
    v['range']=s.p.evaluate('''()=>{
        const label=document.querySelector('#measured b');if(!label)return null;
        const range=document.createRange();range.selectNodeContents(label);
        const box=range.getBoundingClientRect();
        let bad=[],layers=[],i=label;
        const bounds=e=>[e.x,e.y,e.width,e.height]
        do {
          const css=getComputedStyle(i),r=i.getBoundingClientRect(),tag=i.id||i.tagName
          const testX=css.overflowX!=='visible'&&(box.left<r.left-1||box.right>r.right+1)
          const testY=css.overflowY!=='visible'&&(box.top<r.top-1||box.bottom>r.bottom+1)
          if(testX||testY)bad.push({tag,testX,testY})
          layers.push({tag,box:bounds(r),overflow:[css.overflowX,css.overflowY],content:[i.scrollWidth,i.scrollHeight]})
          i=i.parentElement
        }while(i)
        return {range:bounds(box),layers,bad,viewport:[innerWidth,innerHeight],color:getComputedStyle(label).color}
    }''')
    overlay(s,v)
def okbuttons(v):
    W,H=v['layout']['vw'],v['layout']['vh']
    why=[]
    for b in v['buttons']:
        if b['x']<-.51 or b['y']<-.51 or b['x']+b['w']>W+.51 or b['y']+b['h']>H+.51 or not b['hit']:why.append([b['act'],'裁切或中心无法命中'])
    for t,cw,sw,ch,sh in v['layout']['text']:
        if '空间角'in t and v.get('range'):
            if v['range']['bad']:why.append([t,'文字进入实际裁切区'])
        elif cw+2<sw or ch+2<sh:why.append([t,'按钮内容可能溢出'])
    rects=dict(v['layout']['areas'])
    if 'readoutLine' in rects:
        r=rects['readoutLine']
        for area in ('scene0','scene1'):
            if area in rects and rects[area][1]+rects[area][3]>r[1]+1:why.append([area,'读数栏覆盖画布'])
    return why
def pose(s,models0,i,t,kind,title):
    v={}
    wait(s);gui(s,v)
    if kind=='gpu':
        v['objects']=[camera(s,j,x)for j,x in enumerate(models0)]
        f=v['objects'][i]
        a=np.array(f['xyz'])[t];uv=np.array(f['uv'])[t]*np.array(f['view'][2:])
        v.update(actor=i,angleDeg=angle(a),planeSpreadA=float(np.ptp(a[:,2])),horizontalPx=abs(float(uv[0,1]-uv[2,1])),endGapPx=float(np.linalg.norm(uv[0]-uv[2])),allGapPx=float(max(pdist(uv))))
    else:v.update(canvas=[s.view('#scene'+str(j)+' canvas:first-child') for j in range(len(models0))])
    return v
def delta(a,b):
    return float(np.max(np.abs(np.array(a)-np.array(b))))
def record(item,level,want,steps,d,err=None):
    if err:d['failure']=err
    e.record(item,want,d,not bool(err),level,steps,d.get('screenshot')or next((v.get('screenshot')for v in d.values() if isinstance(v,dict)and v.get('screenshot')),None))
    print(item,err or '通过',flush=True)
    dump(out/(name+'-progress.json'),e.data)
def control(s,v,op):
    s.tap('angleLook:'+op)
    wait(s)
    calls=s.events()
    assertw(any(c['target']=='angleLook:'+op and c['type']=='click' and c['trusted']for c in calls),'未收到真实点击 '+op)
def settings(s):
    return s.p.evaluate('''()=>({ua:navigator.userAgent,online:navigator.onLine,viewport:[innerWidth,innerHeight],mode:document.querySelector('#scene0')?.dataset.engine,href:location.hash})''')
def check(s,tag,route,i=0,sync='none',zoom=False,ortho=False,seed=None,loaded=False,shots=False):
    models0=route.split('/')[2:]
    k=models0[i];world=coords(k);actor='#scene'+str(i)+' canvas:first-child'
    steps='打开 '+route+'，'+('放大一档，' if zoom else '')+('切正交，' if ortho else '')+'测量、按日志序号依次点三点，读角，切正视/横看、侧视/沿轴、转回，最后复位。'
    d=dict(route=route,actor=i,source=model(k)['url'],worldA=world.tolist(),sync=sync)
    phase='进入'
    try:
        if not loaded:s.route(route)
        s.p.locator(actor).wait_for(state='visible',timeout=45000)
        s.settle(4);s.events(True);d['environment']=settings(s)
        if sync=='on':s.tap('syncPair')
        if ortho:s.tap('mv:projection')
        if zoom:s.tap('mv:plus')
        phase='进入测量'
        s.tap('mv:measure');s.settle(5)
        if seed is None:
            d['entry']=f=camera(s,i,k)
            t,score=best(k,f);d['marginPx']=score
            d['norm']=[f['norm'][a]for a in t]
        else:
            t=seed['indices'];d['norm']=seed['norm']
        d['indices']=t;d['labels']=[model(k)['positions'][j][0]+'·#'+str(j+1)for j in t]
        d['worldAngleDeg']=wanted=angle(world[t])
        d['distancePm']=float(np.linalg.norm(world[t[0]]-world[t[1]])*100)
        d['taps']=[]
        phase='触摸选点'
        for u in d['norm']:d['taps'].append(tap(s,i,u))
        v=d['selected']=pose(s,models0,i,t,o.part,'selected')
        if shots:snap(s,tag+'-selected',v)
        assertw(re.findall('[A-Z][a-z]?·#\\d+',v['text'])==d['labels'],'命中原子序号不符 '+v['text'])
        assertw(len(v['buttons'])==4,'未见 3 个观察按钮和清除按钮')
        expect=['横看','沿轴','转回'] if k=='CO2' else ['正视','侧视','转回']
        assertw([b['text']for b in v['buttons'] if b['act'].startswith('angleLook:')]==expect,'观察用语')
        for op in ('front','side','back'):
            phase='触摸 '+op;control(s,v,op)
            p=d[op]=pose(s,models0,i,t,o.part,op)
            if shots or (o.part=='gpu' and op!='back'):snap(s,tag+'-'+op,p)
        phase='复位'
        s.tap('mv:reset');s.settle(5)
        d['reset']={'measureVisible':s.p.locator('#measured').is_visible(),'toolsVisible':s.p.locator('#angleTools').is_visible(),'projection':s.p.locator('#scene0').get_attribute('data-projection')}
        assertw(d['reset']=={'measureVisible':False,'toolsVisible':False,'projection':'perspective'},'复位未清除或恢复透视')
        phase='触控与显示'
        d['events']=s.events(True)
        d['layoutIssues']={op:notes for op in ('selected','front','side','back')if(notes:=okbuttons(d[op]))}
        d['compactTargets']=[b for b in v['buttons']if min(b['w'],b['h'])<43.99]
        assertw(not d['layoutIssues'],str(d['layoutIssues']))
        phase='空间角与投影'
        assertw(f"{d['distancePm']:.1f} pm" in d['taps'][1]['result'],'两点间距')
        for op in ('selected','front','side','back'):
            c=d[op]
            assertw('空间角 ' +f'{wanted:.1f}°' in c['text'] and c['text']==v['text'],'空间角变动或与世界坐标不符')
            if o.part=='gpu':
                rigid(c['objects']);f=c['objects'][i]
                assertw(abs(c['angleDeg']-wanted)<.001,'视图球心空间角发生变化')
                assertw(f['orthographic']==(ortho or op in ('front','side')),'投影矩阵未按预期切换')
            else:
                assertw(c['canvas'][i]['projection']==('orthographic' if (ortho or op in ('front','side')) else 'perspective'),'投影状态')
        if o.part=='gpu':
            assertw(d['front']['planeSpreadA']<2e-5 and d['front']['horizontalPx']<.005,'横向视线不垂直于指定平面')
            assertw(d['side']['endGapPx']<.005 and (k!='CO2' or d['side']['allGapPx']<.005),'沿 AC 的投影未重合')
            for start,back in zip(v['objects'],d['back']['objects']):
                assertw(delta(start['modelViewF32'],back['modelViewF32'])<2e-5 and delta(start['P'],back['P'])<2e-5,'转回未恢复原始模型视图/缩放和投影')
            if len(models0)==2:
                def M(f):
                    x=np.array(f['modelViewF32'][0])[:3,:3]
                    return x/np.linalg.norm(x[:,0])
                J=np.diag([-1,1,1])
                for op in ('front','side'):
                    dA=M(d[op]['objects'][i])@M(v['objects'][i]).T
                    dB=M(d[op]['objects'][1-i])@M(v['objects'][1-i]).T
                    predicted=J@dA@J if sync=='mirror' else dA if sync=='on' else np.eye(3)
                    d[op]['partnerDeltaError']=delta(dB,predicted)
                    assertw(d[op]['partnerDeltaError']<2e-5,'双模型联动转动不符')
        else:
            d['originalPixelHash']=v['canvas'][i]['hash'];d['restoredPixelHash']=d['back']['canvas'][i]['hash']
            assertw(d['side']['canvas'][i]['hash']!=d['front']['canvas'][i]['hash'],'正视与侧视像素未变化')
            assertw(d['originalPixelHash']==d['restoredPixelHash'],'转回像素不同，需复核')
            assertw(min(d[op]['canvas'][i]['pixels'] for op in ('selected','front','side','back'))>200,'疑似空白画布')
        record(tag,'P0','点序、间距、空间角与世界坐标一致。视角切换与转回保持构型与角值。',steps,d)
        record(tag+'/buttons','P2','清除与观察按钮均达到 44 CSS px 项目建议。',steps,dict(buttons=v['buttons'],screenshot=v.get('screenshot')),str(d['compactTargets']) if d['compactTargets'] else None)
        return d
    except Exception as err:
        d['events']=s.events(True)
        try:snap(s,tag+'-failure',d)
        except Exception:pass
        msg=(phase+' '+str(err)).replace(str(Path.cwd()),'.')[:440]
        record(tag,'P0' if phase=='空间角与投影' else 'P1','可按次序选点、切视角，控件完整，角度准确且可转回和复位。',steps,d,msg)
        return d
def only(tag):return o.only is None or any(tag.startswith(q) for q in o.only)
def drag_case(s):
    if not only('interrupt'):return
    route='lab/mol/H2O'
    s.route(route);s.settle(4);s.tap('mv:measure');s.settle(5)
    d={};tag='interrupt';level='P1';steps='水 → 测量 → H、O、H → 侧视，转动中触摸拖旋。点转回，清除，重选，切换。'
    try:
        s.events(True)
        f=d['before']=camera(s,0,'H2O')
        for j in [1,0,2]:tap(s,0,f['norm'][j])
        s.tap('angleLook:side')
        x,y,w,h=s.area('#scene0 canvas:first-child')
        d['busyBefore']=s.p.evaluate('!!document.querySelector("#angleTools [aria-busy=true]")')
        s.touch('Start',[(2,x,y)])
        for k in (1,2,3,4):s.touch('Move',[(2,x+.035*w*k,y-.03*h*k)])
        s.touch('End');wait(s)
        a=d['manual']=camera(s,0,'H2O');s.p.wait_for_timeout(620);wait(s)
        b=d['rest']=camera(s,0,'H2O')
        assertw(delta(a['modelViewF32'],b['modelViewF32'])<.00005,'松手后仍在动')
        d['afterDrag']=s.p.locator('#measured').inner_text()
        assertw('104.5°'in d['afterDrag'],'读数变化')
        s.tap('angleLook:back');wait(s);back=d['back']=camera(s,0,'H2O')
        assertw(delta(f['modelViewF32'],back['modelViewF32'])<.00005,'恢复失败')
        s.tap('clearPick');s.settle(4)
        assertw(not s.p.locator('#angleTools').is_visible(),'清除未隐藏按钮')
        d['again']=[tap(s,0,f['norm'][j]) for j in (2,0,1)]
        assertw('104.5°' in d['again'][-1]['result'],'重选失败')
        snap(s,'after-reselect',d)
        s.tap('angleLook:front');s.tap('mv:reset');s.settle(3);s.p.wait_for_timeout(620)
        d['reset']=s.p.locator('#angleTools').is_visible()
        assertw(not d['reset'],'复位后旧按钮仍可见')
        d['events']=s.events(True)
        assertw(d['busyBefore'],'未观察到转动中状态，须补试')
        record(tag,level,'主动拖旋打断过渡，松手停止，转回可用，清除和再次选点正确。',steps,d)
    except Exception as err:
        snap(s,'interrupt-failure',d);d['events']=s.events(True);record(tag,level,'转动中可手动接管。',steps,d,str(err)[:320])

def diatomic(s):
    for route,data in models.items():
        if not route.startswith('lab/mol/') or len(data['positions'])!=2:continue
        k=route.split('/')[-1];tag='two-'+k
        if not only(tag):continue
        d={'route':route,'worldA':coords(k).tolist(),'names':[q[0]for q in data['positions']]}
        steps='打开 '+route+'，点测量，依次触及两个原子的中心，检查读数、后续提示和清除。'
        phase='P1'
        try:
            s.route(route);s.settle(3);s.events(True);s.tap('mv:measure');s.settle(5)
            d['hint']=s.p.locator('#measured').inner_text()
            f=d['frame']=camera(s,0,k);rigid([f])
            d['taps']=[tap(s,0,t)for t in f['norm']]
            d['text']=d['taps'][-1]['result']
            d['observedAngleControls']=s.p.locator('#angleTools').is_visible()
            d['events']=s.events(True);snap(s,tag,d)
            assertw(all('·#'+str(j+1)in d['text']for j in (0,1)),'原子没有均被选上')
            phase='P0'
            pm=d['distancePm']=float(pdist(coords(k))[0]*100)
            assertw(abs(pm-100*pdist(f['xyz'])[0])<.003,'球心距离变化')
            assertw(re.search(r'([0-9.]+) pm',d['text'])and abs(float(re.search(r'([0-9.]+) pm',d['text']).group(1))-pm)<=.050001,'间距与世界坐标不符')
            assertw(not d['observedAngleControls']and '°'not in d['text'],'双原子不能测角')
            phase='P1';s.tap('clearPick');s.settle(3)
            d['cleared']=s.p.locator('#measured').inner_text()
            assertw('·#'not in d['cleared']and not s.p.locator('#angleTools').is_visible(),'清除未生效')
            record(tag,'P0','两个原子的核间距与世界坐标相符，只能测距。',steps,d)
            q={k0:d[k0]for k0 in ('route','hint','text','screenshot','cleared')}
            prompts=['再选一点测角','再选一点测量角度','再选第三点','再选一颗']
            wrong=any(p in d['text']for p in prompts)
            record(tag+'/hint','P2','完成测距后不提示选择不存在的第三点。',steps,q,'双原子模型提示继续点第三个原子。'if wrong else None)
        except Exception as err:
            if 'screenshot'not in d:snap(s,tag+'-failure',d)
            record(tag,phase,'仅测距且可清除。',steps,d,str(err)[:230])
def gpu():
    with Screen(e,engine='WebGL',size=(1366,768))as s:
        s.ctx.add_init_script(INSTRUMENT);s.ctx.add_init_script(TEXT)
        for tag,route,i,sync,zoom,ortho in [
         *[(k,k,0,'none',False,False)for k in ('H2O','NH3','CH4','CO2','C6H6')],
         ('double-left','H2O/NH3',0,'off',False,False),
         ('double-right','NH3/H2O',1,'on',False,False),
         ('mirror','lacticR/lacticS',0,'mirror',False,False),
         ('ortho-zoom','H2O',0,'none',True,True)]:
            if only(tag):check(s,tag,'lab/mol/'+route,i,sync,zoom,ortho,shots=(tag in ('H2O','CO2','double-right','ortho-zoom')))
        drag_case(s)
        diatomic(s)
def seed_data():
    seed_file=out/(o.seed+'.json')
    r=read(seed_file)
    assertw(r['versionAtFinish']==e.data['versionAtStart'] and r['input']['dist/app.js']==e.data['input']['dist/app.js'],'点击位置种子版本不一致')
    e.data['seedFile']=sha(seed_file)
    return {q['id']:q['actual']for q in r['cases'] if 'norm'in q['actual']}
def cpu():
    seeds=seed_data()
    with Screen(e,engine='Canvas',size=(1024,600))as s:
        s.ctx.add_init_script(TEXT)
        for w,h in ((1024,600),(1366,768),(1920,1080),(3840,2160),(960,500),(844,390),(640,360)):
            s.p.set_viewport_size({'width':w,'height':h})
            s.p.emulate_media(reduced_motion='reduce' if w in (3840,640)else 'no-preference')
            for key,k in (('H2O','H2O'),('double-left','H2O/NH3')):
                tag=f'{w}x{h}-{key}'
                if only(tag):check(s,tag,'lab/mol/'+k,seed=seeds[key],shots=(w in (3840,1024,844)))
        s.p.set_viewport_size({'width':1366,'height':768})
        for k in ('NH3','CH4','CO2','C6H6'):
            if only(k):check(s,k,'lab/mol/'+k,seed=seeds[k],shots=(k=='CO2'))
class Portal:
    def __init__(self,host,frame):
        self.host=host;self.frame=frame;self.offset=(0,0)
        if host!=frame:
            dom=frame.frame_element();rc=dom.bounding_box()
            self.offset=(rc['x']+dom.evaluate('e=>e.clientLeft'),rc['y']+dom.evaluate('e=>e.clientTop'))
    def __getattr__(self,n):return getattr(self.host if n in ('touchscreen','screenshot')else self.frame,n)
class FFScreen(Screen):
    def __init__(self,host,frame):self.p=Portal(host,frame)
def files_mode():
    from tempfile import TemporaryDirectory
    import zipfile
    seeds=seed_data()
    e.data['external']=[];e.data['errors']=[]
    book=DIST.parent/'output/ChemistryVision-Classroom.zip'
    e.data['classroomArchiveSHA256']=sha(book);e.data['zipFileSHA256']={}
    with sync_playwright()as pw,TemporaryDirectory(dir=o.root,prefix='unpack-')as tmp,zipfile.ZipFile(book)as z:
        b=pw.firefox.launch(headless=True);e.data.update(browser='Firefox '+b.version,offline=True)
        for tag,w,h,member,route,key,deck in [
          ('standalone',1366,768,'三维/ChemistryVision-3D.html','CH4','CH4',0),
          ('sidecar-V02',1024,600,'课件/V02.html','CH4','CH4',0),
          ('sidecar-V04',1366,768,'课件/V04.html','H2O/NH3','double-left',0),
          ('lesson-p4',1366,768,'课件/互动课件.html','CH4','CH4',4),
          ('lesson-p6',1024,600,'课件/互动课件.html','H2O/NH3','double-left',6)]:
            if not only(tag):continue
            f=Path(tmp)/Path(member).name
            if not f.exists():f.write_bytes(z.read(member))
            e.data['zipFileSHA256'][member]=sha(f)
            if tag=='standalone':assertw(sha(f)==sha(DIST.parent/'output/ChemistryVision-3D.html'),'三维库与课堂包不同')
            if deck:assertw(sha(f)==sha(DIST/'examples/polarity.html'),'随堂互动课件不同')
            ctx=b.new_context(offline=True,has_touch=True,viewport=dict(width=w,height=h),locale='zh-CN',service_workers='block')
            ctx.add_init_script(TRACE);ctx.add_init_script(TEXT)
            p=ctx.new_page();p.set_default_timeout(22000)
            p.on('pageerror',lambda err:e.data['errors'].append(str(err).replace(str(Path.cwd()),'.')[:200]))
            p.on('request',lambda req:e.data['external'].append(req.url[:120]) if req.url.startswith(('http:','https:'))else None)
            q={'entry':member,'paper':deck,'viewport':[w,h]}
            try:
                p.goto(f.as_uri()+('#p'+str(deck) if deck else ''),wait_until='load',timeout=48000)
                frame=p
                if deck:
                    p.wait_for_function('()=>!document.querySelector("#page").classList.contains("pageTurn")')
                    p.locator('#page [data-action="show"]').tap()
                    p.locator('#answer').wait_for(state='visible');q['answer']=p.locator('#answer').inner_text()
                    p.locator('nav [data-action="notes"]').tap();p.locator('#dialog').wait_for(state='visible')
                    q['notes']=p.locator('#dialogBody').inner_text()
                    p.locator('#done').tap();p.locator('#dialog').wait_for(state='hidden')
                    p.locator('#page [data-action="lab/'+('4'if deck==6 else '2')+'"]').tap()
                    frame=p.locator('#dialogBody iframe').first.element_handle().content_frame()
                frame.wait_for_selector('main[data-visual]',timeout=38000)
                q['visual']=frame.locator('main').get_attribute('data-visual')
                assertw(q['visual']=='lab/mol/'+route,'模型页面不符')
                check(FFScreen(p,frame),tag,q['visual'],seed=seeds[key],loaded=True,shots=True)
                if deck:
                    p.locator('#done').tap();p.locator('#dialog').wait_for(state='hidden')
                    q['hashAfter']=p.evaluate('location.hash')
                    assertw(q['hashAfter']=='#p'+str(deck),'未返回原页')
                    assertw(('104.5°'in q['answer']and '107.3°'in q['answer']and '106.7°'in q['notes'])if deck==6 else '109.5°'in q['answer'],'教材与参考值说明不符')
                record(tag+'/entry','P1','断网从解压文件进入正确模型，样课返回原页。',f'Firefox 断网打开 {member}，样课第 {deck} 页展开测量。'if deck else 'Firefox 断网打开 '+member,q)
            except Exception as err:
                snap(FFScreen(p,p),tag+'-failed-entry',q)
                record(tag+'/entry','P1','断网文件可操作。','由 '+member+' 打开。',q,str(err).replace(str(Path.cwd()),'.')[:320])
            finally:ctx.close()
        b.close()
def guidance():
    patterns={'../guides/使用指南.md':['空间角','转回','缩放和投影','两点看核间距','104.5°','沿轴','横看','正视','侧视'], 'references/visuals.md':['lab/mol/CH4','lab/mol/H2O/NH3','正视','侧视','转回','横看','沿轴','三点夹角','正交投影','二原子分子只能测距','GLB'],
        'references/html.md':['lab/mol/H2O','正视','侧视','转回','104.5°']}
    for key,want in patterns.items():
        f=(DIST/'skill'/key).resolve();key=f.relative_to(DIST).as_posix();lines=f.read_text().splitlines()
        got=[(i+1,t) for i,t in enumerate(lines) if any(x in t for x in want)]
        bad=[x for x in want if x not in f.read_text()]
        record('guidance/'+key,'P2','包含可核对的模型、观察操作和边界说明。','检索发行文件 '+key+'，对照本次页面操作。',dict(file=key,sha256=sha(f),phrases=want,lines=got),str(bad) if bad else None)
if __name__=='__main__':
    if o.part=='gpu':gpu();guidance()
    if o.part=='cpu':cpu()
    if o.part=='files':files_mode()
    e.save()
