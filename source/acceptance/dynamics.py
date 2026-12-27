"""Independent numerical and on-screen checks for actual demos and hydrogen orbital clouds."""
from pathlib import Path
import json,math,subprocess,itertools,os,re
import numpy as np
from scipy.optimize import brentq
from scipy.special import gammainc,gamma
from evidence import BASE,DIST,SRC,Evidence,read,cmdline,dump
from screen import Screen
from touch import case
from checks import equation,require

# NIST WebBook SRD 69 gas Shomate coefficients (Chase 1998). Taken from the
# 298–1400, 500–2000 and 298–1000 K intervals, respectively. A..G, SI.
SOURCES={
 '7664417':[19.99563,49.77119,-15.37599,1.921168,.189174,-53.30667,203.8591],
 '7727379':[19.50583,19.88705,-8.598535,1.369784,.527601,-4.935202,212.3900],
 '1333740':[33.066178,-11.363417,11.432816,-2.772874,-.158558,-9.980797,172.707974],
}
def kp(T):
    # Form the reaction polynomial first. Obtain standard Gibbs energy of
    # reaction at 1 bar from ΔH - TΔS, before solving the reaction extent.
    a,b,c,d,e,f,g=np.array([2,-1,-3])@np.array(list(SOURCES.values()))
    t=T*1e-3
    return math.exp(-(a*(1-math.log(t)) - b*t/2 - c*t*t/6 - d*t**3/12 - e/(2*t*t)+f/t-g)/8.31446261815324)
def eqstate(T,P,H,r=0):
    K=kp(T)
    def objective(x):
        a=2*x-r;v=4+(H-3)-2*x-r
        return a*a*v*v-K*P**2*(1-x)*(H-3*x)**3
    x=brentq(objective,r/2,min(1,H/3),xtol=1e-14)
    vals=[1-x,H-3*x,2*x-r]
    f=100*vals[2]/sum(vals)
    return dict(moles=vals,percent=[f,f,100*x],K=K)
def ammonia(s):
    k='demos/balance';s.route(k)
    def collect(reference):
        s.tap('eqEnd');s.settle()
        got=s.p.evaluate('''()=>[...document.querySelectorAll('.amounts small,.readouts b')].map(x=>[x.parentElement.parentElement.className,parseFloat(x.textContent)])''')
        vals={'percent':[x for n,x in got if 'readouts'in n],'moles':[x for n,x in got if 'amounts'in n]}
        return dict(calculated=reference,shown=vals)
    def check(row):
        for field,precision in [('moles',.000501),('percent',.00501)]:
            require(len(row['shown'][field])==3 and all(abs(x-y)<precision for x,y in zip(row['shown'][field],row['calculated'][field])),'氨平衡读数错误 '+field)
    for T,P,H in [(500,1,3),(500,30,3),(700,10,3),(700,10,1),(700,10,6),(900,1,3),(900,30,3)]:
        with case(s,k+f'/{T}-{P}-{H}','P0',f'设定 {T} K，{P} bar，H₂ {H} mol，点击到平衡。',
                 '以 NIST WebBook 各气体 Shomate 系数和理想气体分压反求平衡组成，数值在显示末位舍入误差内。',
                 'balance' if (T,P,H)==(700,10,3)else None)as d:
            s.tap('eqReset')
            for field,n in [('kt',T),('kp',P),('kh',H)]:s.scrub('#'+field,n)
            standard=eqstate(T,P,H);d['equilibrium']=collect(standard);check(d['equilibrium'])
            if (T,P,H)==(700,10,3):
                s.tap('catEq');d['catalyst']=collect(standard);check(d['catalyst'])
                s.tap('removeA');d['removed']=collect(eqstate(T,P,H,standard['moles'][2]/2));check(d['removed'])
                require(d['removed']['shown']['moles'][0]<d['equilibrium']['shown']['moles'][0],'移出氨后未继续正向')
    s.tap('eqReset');s.tap('eqNote')
    info=s.p.locator('#modal').inner_text();s.tap('close')
    s.e.record('balance/source','有标准态与理想气体边界。',info,'理想气体'in info and '1 bar'in info and '催化剂'in info)
def titration(s):
    s.route('demos/ph')
    for preset,acid in [('book',.094),('standard',.1)]:
        s.tap('phPreset:'+preset)
        for ml in [0,10,23.49,23.50,23.51,24.99,25,25.01,50]:
            with case(s,f'demos/ph/{preset}/{ml}','P0',f'选择 {preset}，加入 0.100 mol/L NaOH {ml} mL。',
                   '强酸强碱按 25 ℃ 电荷守恒解 pH，显示体积、过量物种与读数一致。','ph-'+preset if ml==round(250*acid,2) else None)as d:
                s.scrub('#pHAmount',ml)
                # Solve the water dissociation / charge neutrality equation in
                # pH directly, avoiding the app's quadratic implementation.
                acid_excess=(25*acid-ml*.1)/(25+ml)
                ph=brentq(lambda p:10**(-p)-10**(p-14)-acid_excess,-2,16)
                observed=s.p.locator('.readouts b').all_text_contents()
                excess='恰好中和' if abs(acid_excess)<1e-10 else '盐酸' if acid_excess>0 else 'NaOH'
                d.update(acidMolar=acid,volume=ml,pH=ph,excess=excess,shown=observed)
                require(abs(float(observed[0].split()[0])-ml)<1e-5 and abs(float(observed[1])-ph)<.005001 and observed[2]==excess,'酸碱读数错误')
        s.tap('phReset')
        s.e.record('ph/reset/'+preset,'复原后滴入体积为零。',s.p.locator('#pHAmount').input_value(),s.p.locator('#pHAmount').input_value()=='0')
def cell(s):
    for electrolysis,k in enumerate(('demos/cell','demos/cell/electrolysis')):
        s.route(k)
        with case(s,k,'P0','开路、闭路，铜锌电池另移除盐桥。选择多个进度点并核对半反应。','电极半反应与迁移方向正确，断路时不推进，按转移电子量计算产物和质量变化。','electrolysis' if electrolysis else 'galvanic')as d:
            expected=['2Cl⁻ → Cl₂↑ + 2e⁻','2Na⁺ + 2e⁻ → 2Na'] if electrolysis else ['Zn → Zn²⁺ + 2e⁻','Cu²⁺ + 2e⁻ → Cu']
            d['half']=s.p.locator('.halfEq p').all_text_contents()
            require(d['half']==expected,'半反应式错误')
            for eq in d['half']:equation(eq)
            labels=['阳极','阴极','石墨（+）','铁（−）','没有水参与','熔融']if electrolysis else ['Zn（−）','Cu（+）','阴离子移向锌','阳离子移向铜']
            require(all(t in s.body() for t in labels) and '微观示意'in s.body(),'正负极、方向或适用范围错误')
            d['circuit']={}
            for op in (['switchCell'] if electrolysis else ['switchCell','bridge']):
                s.tap(op);d['circuit'][op]=[s.p.locator(sel).is_disabled() for sel in ['#cellProgress','[data-act=cellPlay]']]
                require(all(d['circuit'][op]),'断路仍可播放')
                s.tap(op)
            d['progress']=[]
            for t in [0,1,100,500,999,1000]:
                s.scrub('#cellProgress',t)
                numbers=s.p.locator('#progressC b').all_text_contents()
                n=.04*t/1000
                reference=[n,n/2,n] if electrolysis else[n,n*65.38/2,n*63.55/2]
                units=['mol']*3 if electrolysis else ['mol','g','g']
                d['progress'].append(dict(step=t,shown=numbers,fromElectrons=reference))
                require(len(numbers)==3 and all(u.split()[-1]==unit and abs(float(u.split()[0])-v)<(.00000501 if unit=='mol' else .000501)
                        for u,v,unit in zip(numbers,reference,units)),'法拉第计量关系错误')
        s.tap('cellReset')

ION_SERIES=r"""([ag,cl])=>{
  const set=(id,v)=>{const el=document.querySelector('#'+id);el.value=v;el.dispatchEvent(new Event('input',{bubbles:true}))}
  set('ag',ag);set('cl',cl)
  let series=[]
  for(let i=0;i<=100;i++){
    set('mixProgress',i)
    const pts=[...document.querySelectorAll('#particlesI g[transform]')].map(g=>{
      const {e:x,f:y}=g.transform.baseVal.getItem(0).matrix
      return [x,y,g.querySelector('text').textContent]})
    const counts=[...document.querySelectorAll('.ionTally b')].map(b=>+b.textContent.match(/\d+/)[0])
    series.push([counts,pts])
  }
  return series
}"""
def precipitation(s):
    s.route('demos/ions')
    for a,c in itertools.product(range(1,6),repeat=2):
        with case(s,f'demos/ions/{a}-{c}','P0',f'设定硝酸银 {a} 份和氯化钠 {c} 份。进度 0% 至 100%，每隔 1% 取样。','每帧保持各离子总数和电荷，结晶份数非递减，终态晶格交替，无分步跳位。',
                  'agcl-'+str(a)+'-'+str(c) if (a,c)in ((1,5),(4,4),(5,1))else None)as d:
            from collections import Counter
            expected=Counter({'Ag⁺':a,'NO₃⁻':a,'Na⁺':c,'Cl⁻':c})
            series=s.p.evaluate(ION_SERIES,[a,c])
            d.update(samples=len(series),first=series[0],last=series[-1])
            prev=None;settled=0;maxjump=0
            for n,(counts,pts)in enumerate(series):
                require(Counter(x[2] for x in pts)==expected,'离子总数错误')
                require(settled<=counts[-1]<=min(a,c),'结晶份数倒退或超过限量')
                settled=counts[-1]
                require(counts==[a-settled,a,c,c-settled,settled] and counts[0]+counts[2]-counts[1]-counts[3]==0,'离子计数或电荷错误')
                p=np.array([[x,y]for x,y,name in pts])
                require(np.isfinite(p).all() and p[:,0].min()>45 and p[:,0].max()<745 and p[:,1].min()>60 and p[:,1].max()<378,'粒子越出容器')
                if prev is not None:maxjump=max(maxjump,float(np.linalg.norm(p-prev,axis=1).max()))
                prev=p
            d['maxStepIn790WideSvg']=maxjump
            require(maxjump<22,'相邻 1% 帧单粒子位移超过一球半径')
            lattice=sorted([(x,y,t)for x,y,t in series[-1][1] if y>275])
            require(settled==min(a,c) and len(lattice)==2*settled,'沉淀未达到限量')
            for i,(x,y,t) in enumerate(lattice):
                near=[u for b,d0,u in lattice if abs(math.hypot(b-x,d0-y)-49)<.1]
                require(near and all(u!=t for u in near),'固体交错晶格错误')
    s.tap('precipHelp');desc=s.p.locator('#modal').inner_text();s.tap('close')
    s.e.record('ions/limit','说明晶格、溶度积、近似与非实测运动。',desc,all(t in desc for t in ('溶度积','晶格','轨迹','不代表')))

TRACE=r"""()=>{
 const el=document.querySelector('#trajAt');let rows=[]
 for(let i=0;i<=Number(el.max);i++){
  el.value=i;el.dispatchEvent(new Event('input',{bubbles:true}))
  const get=id=>document.querySelector('#'+id).textContent
  rows.push([parseFloat(get('distH')),parseFloat(get('distCl')),parseFloat(get('potE')),
             parseFloat(get('kinE')),parseFloat(get('allE')),parseFloat(get('trajClock').match(/\d+\.\d+/)[0])])
 }
 return {phase:getPhase(),rows}
 function getPhase(){return document.querySelector('#trajState').innerText}
}"""
def motion(s):
    r=read(SRC/'paths.json')
    masses=np.array([34.968852682,1.00782503223,1.00782503223])
    desired=[(50,0,0,True),(50,55,0,True),(50,90,0,False),(20,0,0,False),(50,0,1.35,False)]
    s.e.record('motion/scenes','五组初始条件，按氯-35、氢-1 同位素原子质量。',dict(masses=r['masses'],count=len(r['modes'])),
              len(r['modes'])==5 and bool(np.allclose(r['masses'],masses,atol=1e-9,rtol=0)))
    for i,m in enumerate(r['modes']):
        k='demos/motion'+('/'+str(i)if i else '')
        with case(s,k,'P0','沿进度条逐帧读取显示值，与 paths.json 世界坐标、独立有限差分动能和能量和对照。','Cl 与 H₂ 体系质心、总能量稳定，核间距、时间及反应/散射方向相符。','motion-'+str(i))as d:
            s.route(k);e,tilt,b,react=desired[i]
            f=np.array(m['frames'],dtype=float);n=len(f);pos=f[:,:6].reshape(n,3,2)
            lengths=lambda i,j:np.linalg.norm(pos[:,i]-pos[:,j],axis=1)
            hh=lengths(1,2);cl=lengths(0,1);cl2=lengths(0,2)
            velocity=(pos[:-4]-8*pos[1:-3]+8*pos[3:-1]-pos[4:])/(12*.2)
            kinetic=.5*np.sum(masses[None,:,None]*velocity**2,axis=(1,2))*10000
            drift=float(np.abs((f[:,6]+f[:,7])-(f[0,6]+f[0,7])).max())
            center=float(np.linalg.norm(np.average(pos,axis=1,weights=masses),axis=1).max())
            kin_error=float(np.abs(f[2:-2,7]-kinetic).max())
            angle=math.degrees(math.acos((pos[0,1,0]-pos[0,2,0])/hh[0]))
            offset=pos[0,0]-pos[0,1:].mean(axis=0)
            d.update(nFrames=n,initialE=f[0,7],totalDriftKJmol=drift,maxCOM_A=center,maxKineticResidualKJmol=kin_error,
                initialTiltDeg=angle,initialOffset_A=offset.tolist(),minPair_A=float(min(hh.min(),cl.min(),cl2.min())),end_HH_A=hh[-1],end_HCl_A=cl[-1])
            require(n>400 and m['step']==.2 and np.isfinite(f).all() and d['minPair_A']>.35,'异常坐标或时间')
            require(abs(f[0,7]-e)<.00001 and abs(angle-tilt)<.0001 and abs(offset[0]-4.9)<.00001 and abs(abs(offset[1])-b)<.00001,'初始入射条件错误')
            require(drift<1e-5 and center<1e-6 and kin_error<.015,'总能量、质心或动能不符')
            require(react==m['react'] and ((react and hh[-1]>3 and 1.1<cl[-1]<1.55)or
                    (not react and hh[-1]<.8 and min(cl[-1],cl2[-1])>3)),'终态与交换/散射标识冲突')
            x=s.p.evaluate(TRACE)
            expected=np.column_stack([100*hh,100*cl,f[:,6],f[:,7],f[:,6]+f[:,7],.2*np.arange(n)])
            delta=np.abs(np.array(x['rows'])-expected).max(axis=0)
            d['endPhase']=x['phase'];d['maxDisplayedRounding']=delta.tolist();d['pivotData']=x['rows'][m['pivot']]
            require(np.all(delta<np.array([.050001,.050001,.005001,.005001,.005001,.000001])),'显示测量值偏离轨迹')
            require(('HCl + H·' if react else 'H₂ + Cl·')in x['phase'],'结束标签错误')
            require('微观示意'in s.body() and '模拟时间'in s.body(),'标注缺失')
            s.tap('trajPivot');require(int(s.p.locator('#trajAt').input_value())==m['pivot'],'焦点帧不同')
            s.tap('motionHelp');note=s.p.locator('#modal').inner_text();s.tap('close')
            require('G3'in note and 'POTLIB'in note and '隧穿'in note and '不代表所有碰撞'in note,'近似或依据未标')

def orbitals(e):
    # Read the implementation output only. Check against analytic hydrogenic
    # radial moments and angular second moments evaluated independently below.
    script="""const esbuild=require('esbuild'),path=require('path');
    const src=esbuild.buildSync({entryPoints:[process.argv[1]],bundle:true,platform:'node',format:'cjs',
       nodePaths:[path.resolve('node_modules')],write:false}).outputFiles[0].text
    const mod={exports:{}};new Function('module','exports','require',src)(mod,mod.exports,require)
    for(const m of mod.exports.orbitals){for(const cut of [false,true]){
       const {points,rmax}=mod.exports.sampleCloud(m.id,cut)
       console.log(JSON.stringify({id:m.id,points,rmax,cut}))
    }}"""
    proc=subprocess.run(['node','-e',script,str(SRC/'solid.js')],capture_output=True,text=True,cwd=BASE,check=True)
    source=read(DIST/'data/models.json')
    observed=set()
    for line in proc.stdout.splitlines():
        x=json.loads(line);name=x['id'];cut=x['cut'];observed.add(name)
        p=np.array(x['points']);r=np.linalg.norm(p[:,:3],axis=1);u=p[:,:3]/r[:,None];X,Y,Z=u.T
        sign={'1s':np.ones(len(p)),'2s':2-r,'2p_x':X,'2p_y':Y,'2p_z':Z,'3d_xy':X*Y,'3d_z²':2*Z*Z-X*X-Y*Y}[name]
        # Integral of r^m exp(-a r), truncated at actual sampler radius.
        n=int(name[0]);a=2/n
        moment=lambda m:gamma(m+1)*gammainc(m+1,a*x['rmax'])/a**(m+1)
        mean=lambda m:4*moment(2+m)-4*moment(3+m)+moment(4+m) if name=='2s'else moment(2*n+m)
        predicted=mean(1)/mean(0)
        axes={'1s':[1/3]*3,'2s':[1/3]*3,'2p_x':[.6,.2,.2],'2p_y':[.2,.6,.2],
              '2p_z':[.2,.2,.6],'3d_xy':[3/7,3/7,1/7],'3d_z²':[5/21,5/21,11/21]}[name]
        key='lab/cloud/'+name;angular=(u*u).mean(axis=0)
        errors=int(np.sum((sign>=0)!=p[:,3].astype(bool)))
        d=dict(count=len(p),meanR_a0=float(r.mean()),expectedR_a0=predicted,maxR_a0=x['rmax'],phaseErrors=errors,
            secondDirectionalMoments=angular.tolist(),expected=axes,formula='氢原子轨道 |ψ|²，距离以 a₀ 为单位，积分按抽样截断半径修正',
            reference=source[key]['guide'])
        ok=(abs(r.mean()/predicted-1)<.025 and np.abs(angular-axes).max()<.025 and errors==0 and
            (15000<len(p)<17000 and X.max()<=0 if cut else len(p)==32000)and source[key]['model']=='氢原子轨道')
        e.record(key+('/cut'if cut else '/whole'),'角分布二阶矩绝对误差和平均半径相对误差均小于 0.025，逐点相位、剖面正确。',d,bool(ok),
            steps='从 src/solid.js 采样程序提取坐标，对照氢原子轨道解析解。')
    e.record('cloud/count','七种轨道均有采样记录。',sorted(observed),len(observed)==7)

def run(o):
    e=Evidence('dynamics',o.out,[DIST/'app.js',DIST/'app.css',DIST/'data/models.json',SRC/'solid.js',SRC/'paths.json'])
    e.data['sources']={'Shomate':{'https://webbook.nist.gov/cgi/cbook.cgi?ID=C'+k+'&Units=SI&Mask=1#Thermo-Gas':v for k,v in SOURCES.items()},
        'motion':'B3-P78，Allison et al. J. Phys. Chem. 100 (1996), 13575–13587，G3 基态势能面。检查现有轨迹与屏幕值，未从头重算势能面。',
        'balance':'B3-P84，理想气体，标准态 1 bar。催化剂不改变平衡组成。',
        'ph':'B3-P135，25 ℃，强酸强碱，忽略活度和指示剂，体积可加。',
        'ions':'B1-P61，超过溶度积，按限量近似，不作真实粒子动力学。',
        'cell':'B3-P14，B3-P24。100% 电流效率，忽略瞬态与副反应。'}
    orbitals(e)
    with Screen(e)as s:
        motion(s);ammonia(s);titration(s);precipitation(s);cell(s)
        e.record('dynamics/network','无脚本错误、外部请求或资源失败。',dict(errors=s.errors,external=s.external,failed=s.failed),not(s.errors or s.external or s.failed))
    e.save()
if __name__=='__main__':run(cmdline().parse_args())
