"""MgO, 3C-SiC, orthorhombic iodine and black phosphorus, from deposited CIFs.
Positions are matched without assuming atom order. The independent geometry is
never generated from the product's displayed bond distances or site classes.
"""
from itertools import product,combinations
from collections import Counter
from math import dist
from functools import lru_cache
import json,subprocess
import numpy as np
from scipy.spatial.distance import pdist,squareform
from evidence import SRC,DIST,BASE,Evidence,cmdline,read,sha
from pair_basis import PAIRS,DATA
from crystals import compare
from checks import require,angle,xyz
BASIS=read(DATA/'pair-basis.json')
TEXT={
 'MgO':('MgO',102,'离子晶体',['24℃','1atm','210.55pm','282.005pm','205pm','276pm','平移','6']),
 'SiC':('SiC',105,'共价晶体',['3C','未列温压','4.348(5)Å','188.3pm','每个Si周围有4个C','每个C周围有4个Si']),
 'I2-crystal':('I2',106,'分子晶体',['未列温压','按分子中心均摊','0.73、0.48、0.98nm','C底心正交','Cmca','270.3pm']),
 'blackP':('P',109,'皱褶层状结构',['293K','295K','层内每个P连3个P','222.5、224.5pm','中面相距524.2pm','跨层','未对自由磷烯做结构弛豫'])}
CN={'MgO':6,'SiC':4,'I2-crystal':1,'blackP':3}
AXIS_NAMES=('body','face','edge','corner')
OFFSETS=np.array(list(product((-1,0,1),repeat=3)))
def cells(k):
    b=BASIS[k];L=np.asarray(b['cell'][:3])
    elements=[v[0]for v in b['fractional']]
    positions=np.asarray([v[1:]for v in b['fractional']])
    return elements,positions,L
@lru_cache(None)
def first_shell(k):
    """Use a full shell under translations. Choose the empty gap between shells."""
    sym,p,L=cells(k)
    images=(p[:,None,:]+OFFSETS).reshape((-1,3))
    names=np.repeat(sym,len(OFFSETS))
    ns=CN[k];shell={};bonded=[];outsiders=[];inter=[]
    for s,center in zip(sym,p):
        d=(images-center)*L;l=np.linalg.norm(d,axis=-1)
        ix=np.argsort(l)
        require(l[ix[0]]<1e-8 and l[ix[1]]>1,'周期位置重合')
        near=ix[1:ns+1];bonded.extend(l[near]);outsiders.append(l[ix[ns+1]])
        if k in ('MgO','SiC'):require(all(t!=s for t in names[near]),'异种近邻有误')
        if k=='blackP':
            diff=np.rint(images[:,1]*2)!=round(center[1]*2)
            require(not diff[near].any(),'磷原子最近三邻中有跨层者')
            inter.append(float(min(l[diff])))
        angles=sorted(round(angle(d[i],np.zeros(3),d[j]),6)for i,j in combinations(near,2))
        if k=='MgO':require(angles==[90.]*12+[180.]*3,'MgO 八面体有误')
        if k=='SiC':require(all(abs(t-109.47122)<1.e-5 for t in angles),'SiC 四面体有误')
        rec=dict(coordination=ns,lengths_A=sorted(round(float(l[x]),7)for x in near),angles_deg=angles)
        require(rec==shell.setdefault(s,rec),'等价位点配位不一致')
    require(min(outsiders)-max(bonded)>.5,'第一配位层界限不清')
    cutoff=float((min(outsiders)+max(bonded))/2)
    detail=dict(contacts=shell,next_A=float(min(outsiders)),threshold_A=cutoff)
    if k=='blackP':detail.update(layerCentreSpacing_A=float(L[1]/2),shortestAcrossLayers_A=min(inter))
    return detail

@lru_cache(None)
def motifs(k):
    sym,p,L=cells(k)
    if k=='MgO':return [({'Mg':'Mg²⁺','O':'O²⁻'}[s],(x+.5)%1,[np.zeros(3)])for s,x in zip(sym,p)]
    if k=='SiC':return [(s,x,[np.zeros(3)])for s,x in zip(sym,p)]
    # Bond iodine across the periodic boundary *before* filtering a centre.
    images=(p[:,None,:]+OFFSETS).reshape((-1,3))
    found={}
    for x in p:
        separation=np.linalg.norm((images-x)*L,axis=1)
        y=images[(separation>1.e-9)&(separation<first_shell(k)['threshold_A'])]
        require(len(y)==1,'碘分子未唯一配对')
        centre=tuple((np.round((x+y[0])/2,8)%1).tolist())
        found.setdefault(centre,[]).append((x-y[0])/2)
    require(len(found)==4 and all(len(g)==2 and np.linalg.norm(sum(g))<1.e-8 for g in found.values()),'晶胞 I₂ 配对错误')
    return [('I',np.asarray(x),g)for x,g in found.items()]

def actual_scale(k):
    return 1 if k=='blackP' else BASIS[k]['cell'][0]
def build(k,repeat=1,cut=False,kind='all'):
    sym,p,L=cells(k);result=[]
    if k=='blackP':
        # The local crop spans three a translations and four in-plane c periods.
        # It follows C centring, independent of product array order.
        layers={1:2,2:3,3:1}[repeat]
        images=(p[:,None,:]+list(product(range(-1,4),range(-1,3),range(-1,5)))).reshape((-1,3))
        for a in images:
            layer=round(2*a[1])
            if 0<=a[0]<3 and -.25<a[2]<3.75 and 0<=layer<layers:
                result.append(('P',a*L,'layer'+str(layer+1)))
        require(len(result)==layers*48,'黑磷片段截取范围不符')
        return result
    for symbol,t,vectors in motifs(k):
        site=AXIS_NAMES[sum(abs(q)<1.e-8 for q in t)]
        if kind not in ('all',site):continue
        for shift in product(range(repeat+1),repeat=3):
            centre=t+shift
            if max(centre)>repeat+1.e-8 or cut and centre[2]>repeat/2+1.e-8:continue
            for delta in vectors:result.append((symbol,(centre+delta)*L/L[0],site))
    return result

def graph(k,rows):
    xyz=np.asarray([x[1:]for x in rows],dtype=float).reshape(-1,3)*actual_scale(k)
    require(np.isfinite(xyz).all(),'原子坐标非有限')
    if len(rows)<2:return set()
    d=squareform(pdist(xyz))
    require(d[np.triu_indices(len(rows),1)].min()>1.,'粒子重合或尺度有误')
    return set(zip(*np.where(np.triu(d<first_shell(k)['threshold_A'],1))))
def verify(k,rows,sites,edges,d,repeat=1,cut=False,kind='all',links=True,exported=False):
    expected=build(k,repeat,cut,kind)
    d.update(atomCount=len(rows),components=dict(Counter(x[0]for x in rows)),links=len(edges),
             positionCounts=dict(Counter(sites)),unit='Å'if k=='blackP'else'a')
    require(len(rows)==len(sites),'位置标签与粒子数不符')
    d['maxError_A']=compare(expected,rows,sites)*actual_scale(k)
    require(d['maxError_A']<1.e-6,'晶体位点偏差超出预期')
    visible=graph(k,rows)
    q=int(exported)
    observed={(min(i,j)-q,max(i,j)-q)for i,j,t in edges}
    require(len(observed)==len(edges)and observed==(visible if links else set()),'缺键、重键、跨层连线或分子间误连')
    require(all(t==('近邻' if k=='MgO' and exported else 1)for i,j,t in edges),'近邻与共价键混淆')
    if k=='blackP':
        layers=len(rows)//48
        require(all(sites[i]==sites[j] for i,j in visible),'黑磷跨层成键')
        nd=Counter(int(i) for pair in visible for i in pair)
        d['degree']=dict(Counter(nd.values()))
        require(len(visible)==59*layers and d['degree']=={3:28*layers,2:14*layers,1:6*layers},'磷原子配位或边界有误')
    elif k=='I2-crystal':
        require(len(visible)*2==len(rows)==len({i for pair in visible for i in pair}),'碘分子筛选后被切割')
        d['molecules']=len(visible)
    if k!='blackP' and kind=='all' and not cut:
        by=Counter()
        # Site labels are local to a single cell. A supercell includes
        # internal planes, whose atoms belong wholly to the shown volume.
        ions=[(symbol,np.asarray(pos))for symbol,*pos in rows]
        if k=='I2-crystal':ions=[('I₂',(ions[i][1]+ions[j][1])/2)for i,j in visible]
        for symbol,pos in ions:
            q=pos*actual_scale(k)/BASIS[k]['cell'][:3]
            boundary=sum(int(abs(t)<1e-8 or abs(t-repeat)<1e-8)for t in q)
            by[symbol]+=2**(-boundary)
        d['conventionalCellTotals']=dict(by)
        require(all(v==4*repeat**3 for v in by.values()),'各常规单胞的均摊计数不等于 4')
def check_frame(k,n,lines):
    if k=='blackP':require(not lines,'层片不应显示晶胞边框');return
    scale=np.asarray(BASIS[k]['cell'][:3])/actual_scale(k)
    expected=set()
    for t in product(range(n+1),repeat=3):
        for i in range(3):
            if t[i]==n:continue
            upper=list(t);upper[i]+=1
            expected.add((t,tuple(upper)))
    observed=[]
    for segment in lines:
        a,b=[np.asarray(v)/scale for v in segment]
        require(np.allclose(a,np.rint(a)) and np.allclose(b,np.rint(b)),'边框位置不在各轴的晶胞整数处')
        p,q=sorted([tuple(np.rint(a).astype(int)),tuple(np.rint(b).astype(int))])
        require(sum(x!=y for x,y in zip(p,q))==1,'晶胞边框被拉斜')
        diff=np.subtract(q,p);inc=diff//sum(diff)
        for i in range(sum(diff)):observed.append((tuple(p+i*inc),tuple(p+(i+1)*inc)))
    require(len(expected)==len(observed) and expected==set(observed),'边框丢失或重叠')
def validate(m,asset,d):
    k=m['id'];r=BASIS[k];f,page,s,terms=TEXT[k];cell=m['cell']
    d.update(cif=r,cell=cell,article=m['article'],note=m['note'],citation=m['citation'],
             page=asset['source'],reference=first_shell(k))
    if k=='blackP':
        d['temperatureNote']=dict(url='https://pubmed.ncbi.nlm.nih.gov/17439206/',doi='10.1021/ic062192q',
            abstract_K=295,cif_K=293,distinction='此处按 COD 晶格和位点复算，保留论文摘要另报温度。')
    require(sha(DATA/(PAIRS[k]+'.cif'))==r['sha256'],'独立参考 CIF 已变动')
    require(f==m['formula'] and s in m['structure'] and asset['source']=='B4-P'+str(page),'教材来源、晶体类别或化学式不符')
    require(cell['number']==r['number'] and cell['lengths']+cell['angles']==r['cell'],'晶胞或空间群错误')
    require(cell['lengthUnit']=='Å' and cell['angleUnit']=='°','晶胞数据未明示单位')
    require(m['unit']==('Å' if k=='blackP' else '晶格常数 a = 1'),'局部片段与归一化晶胞标尺混淆')
    require(r['code']in m['source'] and r['code']in m['url'],'来源与所用 COD 数据不符')
    require((r['doi']or r['code']).lower() in m['article'].lower(),'晶体论文或原始条目不符')
    text=''.join(''.join([m[x]for x in ('structure','note','guide','source','count')]).split())
    require(all(t in text for t in terms),'晶型、位点说明或条件缺失 '+str([t for t in terms if t not in text]))
    distance=min(next(iter(first_shell(k)['contacts'].values()))['lengths_A'])
    require(abs(m['nearest']*actual_scale(k)-distance)<1e-6,'最近邻标尺错误')
    verify(k,m['positions'],m['sites'],m['links'],d,exported=True)
def active():
    # Read the product's own construction function as the object under test.
    script="""const esbuild=require('esbuild'),path=require('path');
    const src=esbuild.buildSync({entryPoints:[process.argv[1]],bundle:true,platform:'node',format:'cjs',
       nodePaths:[path.resolve('node_modules')],write:false}).outputFiles[0].text
    const mod={exports:{}};new Function('module','exports','require',src)(mod,mod.exports,require)
    for(const a of mod.exports.crystals){
      if (!JSON.parse(process.argv[2]).includes(a.id))continue;
      const layer=a.id==='blackP'
      const kinds=layer?['all']:['all',...new Set(mod.exports.solidModel(a).types)]
      for(const repeat of layer?[1,2,3]:[1,2])for(const cut of layer?[false]:[false,true])
       for(const kind of kinds)for(const links of [true,false]){
         const p={repeat,cut,kind,links}
         const {atoms,types,bonds,lines}=mod.exports.solidModel(a,p)
         console.log(JSON.stringify({id:a.id,atoms,bonds,lines,types,...p}))
       }
    }"""
    r=subprocess.run(['node','-e',script,str(SRC/'solid.js'),json.dumps(list(PAIRS))],capture_output=True,text=True,cwd=BASE,check=True)
    return [json.loads(v)for v in r.stdout.splitlines()]
def run(o):
    base=DIST/'data';lib=base/'library.json';source=base/'models.json'
    e=Evidence('crystal-pairs',o.out,[lib,source,SRC/'solid.js',SRC/'crystalComparisons.js',DATA/'pair-basis.json',*[DATA/(t+'.cif')for t in PAIRS.values()]])
    e.data['scope']='独立展开 COD 常规晶胞和相邻周期平移，按第一配位层空隙分界，复查全部位置、标签、筛选和连线。黑磷为体相局部层片，单层也沿用体相坐标。'
    assets={a['id']:a for a in read(lib)['assets']};models=read(source)
    for k in PAIRS:
        name='lab/solid/'+k;d={}
        try:validate(models[name],assets[name],d);ok=True
        except Exception as ex:d['error']=str(ex);ok=False
        e.record(name,'几何、近邻关系、计数、化学式、物相和测量条件与衍射记录和教材相符。',d,ok)
    counts=Counter()
    for m in active():
        k=m['id'];args={q:m[q]for q in ('repeat','cut','kind','links')};d=dict(state=args)
        key='/'.join(['lab/solid',k,str(m['repeat']),'cut'if m['cut']else'full',m['kind'],'lines'if m['links']else'plain'])
        try:
            verify(k,m['atoms'],m['types'],m['bonds'],d,**args)
            check_frame(k,m['repeat'],m['lines']);d['frameSegments']=len(m['lines']);ok=True
        except Exception as ex:d['error']=str(ex);ok=False
        e.record(key,'按参考位点独立筛选，截面、近邻、层数或边框正确，碘保留完整定向分子，黑磷不跨层成键。',d,ok)
        counts[k]+=1
    e.record('crystal-pairs/coverage','单胞与扩胞、剖面、筛选、连接显隐和一至三层均覆盖。',dict(counts),counts=={'MgO':40,'SiC':32,'I2-crystal':24,'blackP':6})
    e.save()
if __name__=='__main__':run(cmdline().parse_args())
