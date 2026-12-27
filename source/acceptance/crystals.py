"""World coordinates for crystals, independently generated from the deposited sites.
Positions use a right-handed orthogonal frame, in units of the a lattice parameter.
"""
from collections import Counter,defaultdict
from itertools import product,combinations
from math import dist,sqrt
import json,csv,subprocess
import numpy as np
from scipy.optimize import linear_sum_assignment
from scipy.spatial.distance import cdist
from checks import require,formula,angle,Rejected
from evidence import BASE,SRC,DIST,cmdline,Evidence,read,sha
from crystal_data import DATA,CODES

VALENCE={'Ba':'Ba²⁺','Ti':'Ti⁴⁺','O':'O²⁻'}
FORMULAS={'Si':'Si','Mg':'Mg','BaTiO3':'BaTiO3','CO2-dry':'CO2'}
SITES={'Si':{'Si':8},'Mg':{'Mg':2},'BaTiO3':{'Ba²⁺':1,'Ti⁴⁺':1,'O²⁻':3},'CO2-dry':{'C':4,'O':8}}
REF=read(DATA/'basis.json')
def reference(key):
    v=REF[key]
    require(v['code']==CODES[key] and sha(DATA/(v['code']+'.cif'))==v['sha256'],'原始 CIF 与核验基准不符')
    basis=np.asarray(v['orthogonalization_A'])/v['cell'][0]
    # This is the only permitted origin change. The Mg source rounds a third
    # to 0.33333. The exact site symmetry fixes both fractional thirds.
    origin=np.asarray([2/3,1/3,.75]) if key=='Mg' else np.zeros(3)
    cell=[]
    for element,*s in v['fractional']:
        label=VALENCE[element] if key=='BaTiO3' else element
        f=(np.array(s)-origin)%1;f[np.abs(f-1)<1e-8]=0.;f[np.abs(f)<1e-8]=0.
        cell.append((label,f))
    require(Counter(s for s,_ in cell)==SITES[key],'CIF 等效位置数不符')
    return basis,cell

def whole(key,repeat=1,cut=False,kind='all'):
    basis,cell=reference(key);points=[]
    images=[(s,p+offset) for s,p in cell for offset in product((-1,0,1),repeat=3)]
    for label,p in cell:
        if key=='CO2-dry' and label=='O':continue
        # Only the molecular center is counted. Boundary molecules need both O atoms.
        oxygens=[]
        if key=='CO2-dry':
            oxygens=[q-p for s,q in images if s=='O' and dist(q,p)<.25]
            require(len(oxygens)==2,'干冰周围氧原子数错误')
        n=sum(abs(t)<1e-8 for t in p)
        site=('body','face','edge','corner')[n]
        if kind not in ('all',site):continue
        for shift in product(range(repeat+1),repeat=3):
            v=p+shift
            if np.max(v)>repeat+1e-8 or cut and v[2]>repeat*.5+1e-8:continue
            points.append((label,basis@v,site))
            for z in oxygens:points.append(('O',basis@(v+z),site))
    return points

def compare(pattern,rows,types=None):
    expected=Counter(s for s,_,_ in pattern);observed=Counter(q[0]for q in rows)
    require(expected==observed,'可见粒子或分子筛选数量不同 '+str(dict(observed))+' / '+str(dict(expected)))
    maxdiff=0
    for s in expected:
        indexes=[i for i,q in enumerate(rows) if q[0]==s]
        real=[rows[i][1:]for i in indexes]
        target=[(p,t)for label,p,t in pattern if label==s]
        D=cdist(real,[p for p,t in target]);a,b=linear_sum_assignment(D)
        maxdiff=max(maxdiff,float(max(D[a,b])))
        if types is not None:
            require(all(types[indexes[i]]==target[j][1]for i,j in zip(a,b)),'筛选位置标签不符 '+s)
    require(maxdiff<2e-5,'晶胞在 a 为单位的正交坐标中偏差过大 '+str(maxdiff))
    return maxdiff

def counts(key,rows,details):
    basis,cell=reference(key)
    frac=[(q[0],np.linalg.solve(basis,np.array(q[1:])))for q in rows]
    weights=Counter()
    for s,p in frac:
        if key=='CO2-dry' and s=='O':continue
        require(p.min()>-2e-5 and p.max()<1+2e-5,'晶胞位置越界')
        weights[s]+=2.0**-sum(abs(v)<2e-5 or abs(v-1)<2e-5 for v in p)
    if key=='CO2-dry':weights['O']=2*weights['C']
    require(weights==SITES[key],'晶胞均摊错误 '+str(weights))
    require(sum(formula(s)[1]*w for s,w in weights.items())==0,'晶体电荷未抵消')
    details.update(cellCounts=dict(weights),netCharge=0,siteCount=len(rows))
    if key=='CO2-dry':
        lengths=[];angles=[]
        for s,*p in rows:
            if s=='O':continue
            atoms=[t[1:]for t in rows if t[0]=='O'and dist(t[1:],p)<.25]
            require(len(atoms)==2,'干冰晶胞边界未保留完整分子')
            lengths.extend(dist(a,p)*REF[key]['cell'][0]for a in atoms)
            angles.append(angle(np.array(atoms[0]),np.array(p),np.array(atoms[1])))
        require(max(abs(x-1.1543148684) for x in lengths)<.001 and min(angles)>179.99,'干冰分子内几何不符')
        details.update(CO_A=[min(lengths),max(lengths)],OCO_deg=[min(angles),max(angles)],centers=len(angles))
    # Recover periodic positions from measured data; equivalent boundary sites
    # are deduplicated modulo the actual (non-orthogonal for Mg) lattice.
    unique=[]
    for s,p in frac:
        if key=='CO2-dry' and s=='O':continue
        pos=np.where(abs(p-1)<2e-5,0,p)
        if not any(s==t and dist(q,pos)<2e-5 for t,q in unique):unique.append((s,pos))
    candidate=[(s,basis@(p+shift)) for s,p in unique for shift in product((-1,0,1),repeat=3)]
    shells=defaultdict(list)
    for s,p in unique:
        a=basis@p
        selection={'Ba²⁺':'O²⁻','Ti⁴⁺':'O²⁻','O²⁻':'Ti⁴⁺'}.get(s,s)
        neighbors=sorted([(dist(a,b),j,b)for j,(t,b)in enumerate(candidate)if selection==t and dist(a,b)>1e-4])
        n={'Si':4,'Mg':12,'C':12,'Ba²⁺':12,'Ti⁴⁺':6,'O²⁻':2}[s]
        distances=[t[0]for t in neighbors[:n]]
        require(neighbors[n][0]>distances[-1]+.005,'配位壳判断失败')
        if s=='Mg':
            expected=sqrt(1/3+(5.2103/3.2093/2)**2)
            require(max(abs(d-expected)for d in distances[:6])<3e-5 and max(abs(d-1)for d in distances[6:])<3e-5,'镁的 6+6 近邻距离不符')
        else:
            expected={'C':sqrt(.5),'Si':sqrt(3)/4,'Ba²⁺':sqrt(.5),'Ti⁴⁺':.5,'O²⁻':.5}[s]
            require(max(abs(d-expected)for d in distances)<3e-5,'配位距离错误')
        if s in ('Si','Ti⁴⁺'):
            theta=[angle(i[2],a,j[2])for i,j in combinations(neighbors[:n],2)]
            if s=='Si':require(max(abs(q-109.47122)for q in theta)<.01,'硅非正四面体')
            if s=='Ti⁴⁺':require(Counter(round(q)for q in theta)=={90:12,180:3},'钛氧非正八面体')
        if s=='O²⁻':require(sum(t=='Ba²⁺'and abs(dist(a,b)-sqrt(.5))<3e-5 for t,b in candidate)==4,'氧近邻钡配位错误')
        shells[s].append([round(x,7)for x in distances])
    details.update(coordinationDistance_over_a=dict(shells))
    if key=='BaTiO3':details['oxygenOtherNeighbors']='另有 4 个 Ba²⁺，距离 a/√2'

def validate(key,v,asset,details):
    require(v['formula']==FORMULAS[key],'晶体化学式不符')
    details.update(reference=REF[key],structure=v['structure'],guide=v['guide'],meaning=v['meaning'],counts=v['count'])
    details['maxResidual_over_a']=compare(whole(key),v['positions'])
    counts(key,v['positions'],details)
    if key=='CO2-dry':require('分子晶体' in v['structure'],'干冰应为分子晶体')
    if key=='Si':require(any(t in v['structure'] for t in ('共价','金刚石型')),'硅应为共价晶体')
    if key=='BaTiO3':require('高温' in str(v),'钛酸钡理想立方模型应注明高温相')
    require(CODES[key] in str([v,asset]),'缺少可追溯的 COD 来源')

def verify_metadata(key,v):
    c=v['cell'];r=REF[key]
    require(c['lengths']+c['angles']==r['cell'] and c['lengthUnit']=='Å'and c['angleUnit']=='°','晶格参数或单位错误')
    label=c['spaceGroup'].replace('−','-').replace('₃','3')
    require(label==r['group'].split(':')[0].replace(' ','') and c['number']==r['number'],'空间群错误')
    if r['temperatureK']:require(c['condition']==r['temperatureK']+' K','温度错误')
    else:require(c['condition']=='高温立方相','原始条目未注明温度，不应补写具体数值')
    require(v['unit']=='晶格常数 a = 1' and r['code'] in v['source'] and r['code'] in v['url'],'单位或来源错误')
    terms={
        'Si':['正四面体','晶胞'],'Mg':['120°','分数坐标','近邻'],
        'CO2-dry':['气相','1.162','1.154','低压相','6.06','不能直接得到干冰'],
        'BaTiO3':['正八面体','高温','室温','压电性','形式']
    }
    require(all(t in v['note']+v['guide']for t in terms[key]),'实验或课堂适用条件不完整')

def pairs(key,rows):
    near={'Mg':(sqrt(1/3+(.5*5.2103/3.2093)**2),1.),'BaTiO3':(.5,),'Si':(sqrt(3)/4,),'CO2-dry':(.1185*sqrt(3),)}[key]
    result=set()
    for i,j in combinations(range(len(rows)),2):
        a,b=rows[i],rows[j]
        if key=='CO2-dry' and {a[0],b[0]}!={'C','O'}:continue
        if key=='BaTiO3' and {a[0],b[0]}!={'Ti⁴⁺','O²⁻'}:continue
        if any(abs(dist(a[1:],b[1:])-d)<2e-5 for d in near):
            result.add((i,j,2 if key=='CO2-dry' else 1))
    return result

def verify_links(key,rows,bonds,exported=False,visible=True):
    expected=pairs(key,rows)if visible else set()
    if exported:
        require(all(t in ([1,2] if key in ('CO2-dry','Si')else ['近邻'])for _,_,t in bonds),'共价键与近邻标记混淆')
        bonds=[[i-1,j-1,k if k!='近邻' else 1]for i,j,k in bonds]
    seen={(min(i,j),max(i,j),t)for i,j,t in bonds}
    require(len(bonds)==len(seen)and seen==expected,'连接顺序、键级或近邻不符')

def from_js(keys=None):
    script="""const esbuild=require('esbuild'),path=require('path');
    const src=esbuild.buildSync({entryPoints:[process.argv[1]],bundle:true,platform:'node',format:'cjs',
       nodePaths:[path.resolve('node_modules')],write:false}).outputFiles[0].text
    const mod={exports:{}};new Function('module','exports','require',src)(mod,mod.exports,require)
    for(const specimen of mod.exports.crystals){
      // The local hydrogen-bonded ring has a separate model, controls and
      // coordinate validator in ice_ih.py. It has no unit cell cut plane.
      if (!specimen.cell || !JSON.parse(process.argv[2]).includes(specimen.id))continue
      const opts=mod.exports.solidModel(specimen)
      for(const repeat of [1,2])for(const cut of (specimen.id==='graphite'?[false]:[false,true]))
        for(const kind of new Set(['all',...opts.types]))for(const links of (kind==='all'?[true,false]:[true])){
          const p={repeat,cut,links,kind}
          const {atoms,bonds,lines,radii,types}=mod.exports.solidModel(specimen,p)
          console.log(JSON.stringify({id:specimen.id,atoms,bonds,lines,radii,types,...p}))
        }
    }"""
    lines=subprocess.run(['node','-e',script,str(SRC/'solid.js'),json.dumps(list(keys or CODES))],capture_output=True,text=True,cwd=BASE,check=True).stdout.splitlines()
    return list(map(json.loads,lines))

def gasstate(e):
    source='https://webbook.nist.gov/cgi/fluid.cgi?T={T}&PLow=60.6&PHigh=60.7&PInc=0.1&Applet=on&Digits=6&ID=C124389&Action=Data&Wide=on&Type=IsoTherm&RefState=DEF&TUnit=K&PUnit=bar&DUnit=mol%2Fl&HUnit=kJ%2Fmol&WUnit=m%2Fs&VisUnit=uPa*s&STUnit=N%2Fm'
    for t,state in [('293.15','liquid'),('298.15','vapor')]:
        f=DATA/('CO2-'+t+'.tsv')
        with f.open()as handle:row=next(csv.DictReader(handle,delimiter='\t'))
        e.record('B4-P106/CO2/'+t,'6.06 MPa 时的物态为 '+state+'。不能将常温下仅加压至该压力解释为直接制干冰。',dict(row=row,url=source.format(T=t),sha256=sha(f)),
            float(row['Temperature (K)'])==float(t)and float(row['Pressure (bar)'])==60.6 and row['Phase']==state,
            steps='对照 B4-P106 和 #lab/solid/CO2-dry 的来源说明，核 NIST Thermophysical Properties 的 60.6 bar 行。')

def run(o):
    e=Evidence('crystals',o.out,[SRC/'solid.js',SRC/'cells.js',DIST/'data/models.json',DATA/'basis.json',*sorted(DATA.glob('*.cif')),*sorted(DATA.glob('*.tsv'))])
    e.data['scope']='从原始 CIF 等效展开后独立取晶胞，验证 4 种新增晶体单胞及扩展、剖切、全视图、位置筛选与连线。检查晶体模型生成程序的输出，真实浏览器与 GLB 在其他项分别检验。'
    gasstate(e)
    models=read(DIST/'data/models.json');series=from_js()
    for key in CODES:
        k='lab/solid/'+key;v=models.get(k,{})
        d=dict(reference=REF[key],source=v.get('source'),cell=v.get('cell'),condition=v.get('note'),links=v.get('links'))
        try:
            verify_metadata(key,v);verify_links(key,v['positions'],v['links'],True)
            d['maxResidual_over_a']=compare(whole(key),v['positions'],v['sites'])
            counts(key,v['positions'],d)
            require(any(x['id']==key for x in series),'模型生成器缺失')
            ok=True
        except Exception as exc:ok=False;d['error']=str(exc)
        e.record(k,'核对 COD 晶胞、温度、空间群、化学计量、配位、键与近邻含义。',d,ok)
    for s in series:
        key=s['id'];kind=s['kind'];repeat=s['repeat'];cut=s['cut'];links=s['links']
        name='lab/solid/'+key+f'/{repeat}/'+('half'if cut else 'whole')+'/'+kind+('/links'if links else '/unlinked')
        d=dict(visible=len(s['atoms']),labels=dict(Counter(r[0]for r in s['atoms'])),bonds=len(s['bonds']),edges=len(s['lines']))
        try:
            expected=whole(key,repeat,cut,kind)
            d['maxResidual_over_a']=compare(expected,s['atoms'],s['types'])
            verify_links(key,s['atoms'],s['bonds'],visible=links)
            require(len(s['radii'])==len(s['atoms']) and min(s['radii'])>0,'球大小或位置不符')
            basis,_=reference(key)
            actual_edges=[(np.linalg.solve(basis,a),np.linalg.solve(basis,b))for a,b in s['lines']]
            wanted={tuple([*a,*[x+repeat*(i==axis)for i,x in enumerate(a)]])for a in product(range(repeat+1),repeat=3)for axis in range(3)if a[axis]==0}
            measured={tuple(np.round(np.concatenate((a,b)),6))for a,b in actual_edges}
            require(measured==wanted and len(measured)==len(actual_edges),'晶胞边向量错误')
            ok=True
        except Exception as exc:ok=False;d['error']=str(exc)
        e.record(name,'晶胞变换后各可见粒子、筛选类别、棱边和近邻连接与独立展开一致。',d,ok,steps='进入 #lab/solid/'+key+f'。设置重复数 {repeat}、剖切 {cut}、晶胞位置 {kind}、连线 {links}。')
    e.save()
if __name__=='__main__':run(cmdline().parse_args())
