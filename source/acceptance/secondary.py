"""Diffraction checks for six cubic crystals and an AB-stacked graphite fragment.
Raw CIFs were independently obtained from the public University of Granada COD mirror.
The reference positions are from Gemmi expansion, not the classroom model generator."""
from itertools import product,combinations
from collections import Counter
from math import sqrt,dist
import numpy as np
from checks import require,angle,formula
from evidence import DIST,SRC,Evidence,cmdline,sha,read
from crystals import DATA,REF,compare,from_js
from crystal_data import SECONDARY

ION={'Na':'Na⁺','Cl':'Cl⁻','Cs':'Cs⁺','Ca':'Ca²⁺','F':'F⁻'}
FORMULA={'NaCl':'NaCl','CsCl':'CsCl','CaF2':'CaF2','C':'C','Cu':'Cu','Fe':'Fe','graphite':'C'}
NO={'NaCl':225,'CsCl':221,'CaF2':225,'C':227,'Cu':225,'Fe':229,'graphite':194}
SHIFTS={'C':1/8,'NaCl':1/2,'CsCl':1/2}
NN={'NaCl':.5,'CsCl':sqrt(3)/2,'CaF2':sqrt(3)/4,'C':sqrt(3)/4,'Cu':1/sqrt(2),'Fe':sqrt(3)/2,'graphite':REF['graphite']['cell'][0]/sqrt(3)}
CN={'NaCl':{'Cl⁻':6,'Na⁺':6},'CsCl':{'Cl⁻':8,'Cs⁺':8},'CaF2':{'Ca²⁺':8,'F⁻':4},'C':{'C':4},'Cu':{'Cu':12},'Fe':{'Fe':8}}
Z={'NaCl':4,'CsCl':1,'CaF2':4,'C':8,'Cu':4,'Fe':2,'graphite':4}
TERMS={
 'NaCl':['25℃','0.0kbar','石盐','平移','½'],
 'CsCl':['25℃','NBS','未列温压','简单立方','½'],
 'CaF2':['298K','混合粉末','5.463209(47)'],
 'C':['293K','100kPa','中子衍射','原点选择2','⅛'],
 'Cu':['25℃','26℃','3.6150Å','未列温压','NBS','539'],
 'Fe':['298K','0.0GPa','加压实验前'],
 'graphite':['AB','a/√3','1.423Å','3.3555Å','0.142nm','0.335nm','中子衍射','未列温压']}
NBS={
 'CsCl':dict(volume=2,paper=44,pdf=48,panels='Swanson and Fuyat 1953，25 ℃。最后五条平均值 4.1230 Å。',sha256='ad69a84ba964e66caf2de506b7ac044531e0721e2b626ddcfce6d1f839652426',a=4.1230),
 'Cu':dict(volume=1,paper=15,pdf=19,panels='Swanson and Tatge 1953。正文 25 ℃ 参考值与下一页表 5 的 26 ℃ 测量条件不同。',sha256='003b872fbe7d403d38bbd1d752568ee92a96bdb010b6e381bdc82566929e2a6c',a=3.6150)}
def unit(k):
    # Transfer the crystallographic origin to the displayed ionic or carbon site.
    r=REF[k];return [(ION.get(s,s),(np.asarray(x)+SHIFTS.get(k,0))%1)for s,*x in r['fractional']]
def expanded(k,repeat=1,cut=False,kind='all'):
    result=[]
    for s,p in unit(k):
        kind0=('body','face','edge','corner')[sum(abs(x)<1e-8 for x in p)]
        if kind not in ('all',kind0):continue
        for shift in product(range(repeat+1),repeat=3):
            t=p+shift
            if max(t)>repeat+1e-8 or cut and t[2]>repeat/2+1e-8:continue
            result.append((s,t,kind0))
    return result
def coord(k):
    u=unit(k);entries={}
    for symbol,center in u:
        adjacent=[(z,x+shift)for z,x in u for shift in product((-1,0,1),repeat=3)
                 if abs(dist(center,x+shift)-NN[k])<1e-7]
        require(len(adjacent)==CN[k][symbol],'周期近邻计数错误')
        if symbol in ION.values():require(all(s!=symbol for s,_ in adjacent),'离子近邻电性错误')
        if k=='C':
            for (_,p),(_,q)in combinations(adjacent,2):
                require(abs(angle(p,center,q)-109.47122)<1e-4,'金刚石四面体角度错误')
        entries[symbol]=len(adjacent)
    return entries
def graphite(rows,repeat):
    # Rotate a to +y and b to 210 degrees. The first layer is z/c=1/4.
    # Moving x by a/sqrt(3) puts the two projected sublattices on the
    # demonstrated origin. A and B must share only one of the two sublattices.
    a,_,c=REF['graphite']['cell'][:3];cc=a/sqrt(3)
    B=np.array([[0,-sqrt(3)*a/2,0],[a,-a/2,0],[0,0,c]])
    ideal=[]
    for s,x,y,z in REF['graphite']['fractional']:
        for i,j,h in product(range(-8,9),range(-8,9),range(2)):
            r=B@np.array([x+i,y+j,z+h-.25])+np.array([cc,0,0])
            if abs(r[0])<2.2*(repeat+1) and abs(r[1])<1.96*(repeat+1) and r[2]<repeat*c/2+1e-8:
                ideal.append((s,r,'all'))
    residual=compare(ideal,rows)
    groups=[{(round(x,7),round(y,7))for _,x,y,z in rows if abs(z-c*layer/2)<1e-7}for layer in range(repeat+1)]
    shared=len(groups[0]&groups[1])
    require(shared and shared<min(map(len,groups))and (repeat==1 or groups[0]==groups[2]),'石墨层错位或 ABA 复现错误')
    coordinates=[np.asarray(x[1:])for x in rows];neighbors=[]
    for p in coordinates:
        adj=[q for q in coordinates if abs(dist(p,q)-cc)<1e-6];neighbors.append(len(adj))
        require(all(abs(angle(q,p,r)-120)<1e-5 for q,r in combinations(adj,2)),'石墨层内键角错误')
    require(max(neighbors)==3 and min(neighbors)>=1,'石墨层内配位不符')
    return dict(layers=list(map(len,groups)),coincidentProjection=shared,CC_A=cc,spacing_A=c/2,maxResidual_A=residual,numberOfNeighbours=dict(Counter(neighbors)))
def links(k,rows,bonds,exported=False,visible=True):
    pairs=set()
    if visible:
        for i,j in combinations(range(len(rows)),2):
            if abs(dist(rows[i][1:],rows[j][1:])-NN[k])<1e-6:pairs.add((i,j))
    if exported:
        kind=1 if k=='C'else'层内连接'if k=='graphite'else'近邻'
        require(all(t==kind for _,_,t in bonds),'把近邻、层内连接或共价键读混')
    else:require(all(t==1 for _,_,t in bonds),'出现重复或异常键')
    off=int(exported)
    actual={(min(i,j)-off,max(i,j)-off)for i,j,t in bonds}
    require(actual==pairs and len(actual)==len(bonds),'连线与实际相邻位置不符')
def validate(k,m,d):
    r=REF[k];cell=m['cell']
    d.update(metadata=cell,source=m['url'],reference=r,note=m['note'],article=m['article'],citation=m['citation'],units=m['unit'])
    require(r['code']==SECONDARY[k]and r['sha256']==sha(DATA/(r['code']+'.cif')),'CIF 摘要有变化')
    require(cell['lengths']+cell['angles']==r['cell'] and cell['lengthUnit']=='Å'and cell['angleUnit']=='°','晶格常数、角度和单位错误')
    require(cell['number']==r['number']==NO[k]and r['code']in m['source']and r['code']in m['url'],'空间群或来源不符')
    require(m['formula']==FORMULA[k]and abs(m['nearest']-NN[k])<1e-7,'化学式或近邻尺度错误')
    require(m['unit']==('Å'if k=='graphite'else'晶格常数 a = 1'),'单位错误')
    terms=''.join((cell['condition']+m['citation']+m['note']).split())
    require(all(t in terms for t in TERMS[k]),'来源、条件或原点说明错误')
    if k in NBS:
        n=d['NBS']=NBS[k]
        require(m['article']==f"https://nvlpubs.nist.gov/nistpubs/Legacy/circ/nbscircular539v{n['volume']}.pdf#page={n['pdf']}"and n['a']==r['cell'][0],'NBS 来源或参考温度错误')
    else:require((r['doi']or'10.2138/am-2004-0124').lower()in m['article'].lower(),'原始论文 DOI 不符')
    atoms,_=formula(m['formula'])
    require(Counter(s for s,*_ in r['fractional'])=={s:q*Z[k]for s,q in atoms.items()},'单胞化学组成或 Z 错误')
    points=m['positions']
    if k=='graphite':d.update(graphite(points,1))
    else:
        d.update(maxResidual_over_a=compare(expanded(k),points,m['sites']),coordination=coord(k),originShift=[SHIFTS.get(k,0)]*3,
                 nearest_A=NN[k]*r['cell'][0],Z=Z[k])
        require(sum(formula(sym)[1]for sym,_ in unit(k))==0,'晶胞净电荷不为零')
    links(k,points,m['links'],True)
def run(o):
    data=DIST/'data/models.json'
    e=Evidence('secondary',o.out,[data,SRC/'solid.js',SRC/'lattices.js',DATA/'basis.json',*[DATA/(n+'.cif')for n in SECONDARY.values()]])
    e.data['scope']='从 COD 原始 CIF 的等效位置独立展开六种常规晶胞和两至三层石墨。比较单胞、扩展、剖切、位置筛选和近邻开关。NBS 数字据下载的原刊指定页人工校读，保留校验值。'
    models=read(data);states=from_js(SECONDARY)
    for k in SECONDARY:
        key='lab/solid/'+k;d={}
        try:
            validate(k,models[key],d)
            require(any(s['id']==k for s in states),'没有动态晶体结果')
            ok=True
        except Exception as ex:ok=False;d['error']=str(ex)
        e.record(key,'CIF、适用条件、晶格参数和来源一致，周期近邻、化学组成、坐标及连接正确。',d,ok)
    for s in states:
        k=s['id'];n=s['repeat'];key='lab/solid/'+k+'/'+str(n)+'/'+('half'if s['cut']else'whole')+'/'+s['kind']+('/on'if s['links']else'/off')
        d=dict(visible=len(s['atoms']),connections=len(s['bonds']),edges=len(s['lines']))
        try:
            rows=s['atoms']
            if k=='graphite':
                d.update(graphite(rows,n))
                require(not s['lines'],'石墨片段不应画常规立方晶胞边界')
            else:
                d['maxResidual_over_a']=compare(expanded(k,n,s['cut'],s['kind']),rows,s['types'])
                expected={tuple([*p,*[x+n*(i==ax)for i,x in enumerate(p)]])for p in product(range(n+1),repeat=3)for ax in range(3)if p[ax]==0}
                require(len(expected)==len(s['lines'])and expected=={tuple(v+w)for v,w in s['lines']},'晶胞边线或扩展尺度错误')
            links(k,rows,s['bonds'],visible=s['links'])
            ok=True
        except Exception as ex:ok=False;d['error']=str(ex)
        e.record(key,'切换范围、剖切、筛选和连线后，实际粒子坐标、种类、连线与 CIF 展开相符。',d,ok)
    e.save()
if __name__=='__main__':run(cmdline().parse_args())
