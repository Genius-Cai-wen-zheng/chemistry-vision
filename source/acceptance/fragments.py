"""Reconstruct the local ions and quartz network from independent COD site orbits.

These are diffraction averages in particular crystals. The check does not
assign localized bond orders to the rods of a polyatomic ion.
"""
from collections import Counter
from itertools import combinations,product
from math import dist
import numpy as np
from scipy.optimize import linear_sum_assignment
from scipy.spatial.distance import cdist
from crystal_data import DATA,FRAGMENTS
from evidence import THIS,DIST,SRC,read,sha,cmdline,Evidence
from checks import xyz,angle,require

# Center, coordination, full net charge, crystal, valence count of the central atom.
SPEC={
 'NO3-ion':('N',3,-1,'NaNO₃',5),
 'CO3-ion':('C',3,-2,'CaCO₃',4),
 'PO4-ion':('P',4,-3,'γ-Li₃PO₄',5),
 'SO4-ion':('S',4,-2,'BaSO₄',6),
 'ClO4-ion':('Cl',4,-1,'KClO₄',7),
 'SO3-ion':('S',3,-2,'Na₂SO₃·7H₂O',6),
 'ClO3-ion':('Cl',3,-1,'CsClO₃',7),
 'quartz':('Si',4,0,'SiO₂',4)}
CITES={'NO3-ion':'Paul','CO3-ion':'Markgraf','PO4-ion':'Bondareva','SO4-ion':'Paulsen','ClO4-ion':'Marabello',
 'SO3-ion':'Weil','ClO3-ion':'Wartchow','quartz':'Glinnemann'}
BASIS=read(DATA/'basis.json')
QDOI='10.1524/zkri.1992.198.14.177'

def reference(k,info):
    key=FRAGMENTS[k];r=BASIS[k]
    require(r['code']==key and sha(DATA/(key+'.cif'))==r['sha256'],'独立 CIF 与坐标展开引用不同')
    el,n,q,host,z=SPEC[k]
    center,=[t for t in r['sites']if t['element']==el]
    require(center['occupancy']==1 and all(t['occupancy']==1 for t in r['sites']if t['element']=='O'),'存在部分占据，需重新核验')
    origin=np.array(center['fractional'])
    matrix=np.array(r['orthogonalization_A'])
    info.update(cod=key,cifSha256=r['sha256'],center=center,sourceUrl=r['url'],spaceGroup=r['group'],
                crystalParameters=r['cell'],gemmi=r['gemmi'],T_K=r['temperatureK'],charge=q)
    def nearby(point,target,radius=1.92):
        pool=[]
        for sym,*frac in r['fractional']:
            if sym!=target:continue
            diff=np.array(frac)-origin
            diff-=np.round(diff)
            for move in product((-1,0,1),repeat=3):
                x=matrix@(diff+move)
                distance=dist(x,point)
                if distance<radius:pool.append(x)
        return pool
    zero=np.zeros(3)
    first=nearby(zero,'O')
    require(len(first)==n,'中心原子配位错误')
    elements=[el]+['O']*n
    coords=[zero,*first]
    edges=[(0,i)for i in range(1,n+1)]
    if k=='quartz':
        # Three steps through the network from a selected Si to the outer
        # oxygen shell, followed by one more to verify each truncated bridge.
        info['shiftFromStandard']=r['shiftFromStandard']
        require(r['number']==152 and len(r['symmetryAsPrinted'])==6 and r['pressure']=='0','石英文献出处或坐标设置错误')
        require(Counter(t[0]for t in r['fractional'])=={'Si':3,'O':6},'石英整胞计数或组成比有误')
        for index,t in enumerate(first,1):
            adjacent=nearby(t,'Si')
            require(len(adjacent)==2,'内层氧不是桥氧')
            neighbor,=[p for p in adjacent if np.linalg.norm(p)>1e-5]
            edges.append((len(coords),index));coords.append(neighbor);elements.append('Si')
        for index in range(5,9):
            ring=nearby(coords[index],'O')
            require(len(ring)==4,'相邻的硅没有四个氧近邻')
            for p in ring:
                if min(dist(t,p)for t in first)<1e-5:continue
                adjacent=nearby(p,'Si')
                require(len(adjacent)==2 and sum(min(dist(t,c)for c in coords)<1e-5 for t in adjacent)==1,
                       '截面外缺少第二硅或截面选择错误')
                edges.append((index,len(coords)));coords.append(p);elements.append('O')
        require(len(coords)==21 and len(edges)==20,'石英片段不是 5 个共顶点四面体')
        require(np.min(cdist(coords,coords)+np.eye(21)*3)>1,'重复粒子')
        info['outsideSiNeighbors']=len(coords)-9
    return elements,np.array(coords),edges

def validate(m,a,d):
    key=m['id'];r=BASIS[key]
    symbol,n,q,host,z=SPEC[key]
    cell=m['cell'];source=m['source']
    require(a['id']=='lab/solid/'+key and a['kind']=='solid'and a['name']==m['name']and source==a['origin'],'目录与模型身份不同')
    require(a['source']==('B4-P104'if key=='quartz'else'B4-P54'),'课本页码不符')
    require(m['host']==cell['material']and host in source and host in m['host'],'晶体物质标注错误')
    require(m['model']==('晶体局部'if key=='quartz'else'晶体内多原子离子'),'分类错误')
    require(m['rawSHA256']==r['sha256']and 'COD '+r['code']in source and
            m['url'].endswith('/'+r['code']+'.html'),'原始 CIF 与模型记录不符')
    doi=QDOI if key=='quartz' else r['doi']
    require(CITES[key]in m['citation'] and m['article']==('https://doi.org/'+doi if doi else m['url']),'文献引注不符')
    if r['temperatureK']:require(r['temperatureK']+' K'in source,'测量温度不符')
    else:require(('室压' in source and '未列具体温度'in source)if key=='quartz'else'未列温压'in source,'给无温度记录补写了数据')
    require(m['unit']==cell['lengthUnit']=='Å'and cell['angleUnit']=='°','数据未用 Å 和 °')
    require(cell['lengths']+cell['angles']==r['cell']and cell['number']==r['number']and
           cell['spaceGroup'].replace(' ','')==r['group'].replace(' ',''),'晶格常数或空间群不符')
    symbols,coords,edges=reference(key,d)
    target=m['positions'];points=xyz(target)
    require(len(points)==len(coords)and m['centerLabel']==d['center']['label'],'中心标识或原子数不符')
    cost=cdist(coords,points)
    ids,matching=linear_sum_assignment(cost)
    residue=float(cost[ids,matching].max())
    d.update(maxCartesianResidual_A=residue,elementCounts=Counter(symbols))
    require(residue<1e-6 and [target[i][0]for i in matching]==symbols,'元素及实际晶体坐标不同')
    expected={(min(int(matching[i]),int(matching[j])),max(int(matching[i]),int(matching[j]))) for i,j in edges}
    links=m['links'];site=m['sites']
    require(len(site)==len(points)and len(links)==len(expected) and
            expected=={tuple(sorted((i-1,j-1)))for i,j,t in links},'实际结构连线错误')
    require(all(v==('连接'if q else 1)for i,j,v in links),'共价单键与仅表示相连的标记不符')
    bonds=sorted(dist(points[i],points[j])for i,j in expected)
    angles=sorted(angle(points[matching[i]],points[matching[0]],points[matching[j]])for i,j in combinations(range(1,n+1),2))
    d.update(lengths_A=bonds,angles_deg=angles,links=links,name=m['name'],reference=a['source'])
    require(abs(m['nearest']-bonds[0])<1e-6,'最近邻标记错误')
    if not q:
        bridges=[angle(points[matching[0]],points[matching[i]],points[matching[4+i]])for i in range(1,5)]
        d.update(bridgeAngles_deg=bridges)
        require(m['formula']=='SiO2'and '1∶2'in m['count'] and site.count('桥氧')==4,'石英化学计量、桥氧数错误')
        require([v for v in Counter(round(a,5)for a in bonds).values()]==[10,10] and
                 all(round(v,1)==144.2 for v in bridges),'Si—O 键距或桥角与注释不符')
        require(all(s in m['note']for s in ('144.2°','截面外','第二个硅','不能把片段当成一个分子')),'桥氧或局部模型说明错误')
        return
    electrons=z+6*n-q
    shape={24:'平面三角形',26:'三角锥形',32:'四面体形'}[electrons]
    d.update(valenceElectrons=electrons,shape=shape)
    require(m['formula']==symbol+'O'+str(n)+['','⁻','²⁻','³⁻'][-q]and m['charge']==q,'离子式或总电荷错误')
    require(m['structure']==shape and all(s in m['count']for s in [str(electrons),'AX'+'₀₁₂₃₄'[n],'−'+str(-q)]),'价电子、通式或电荷错误')
    require(all(s in m['note'] for s in ('晶体','整个离子','不能直接','水合离子'))and'不标键级'in m['guide'],'使用范围或键级说明不符')
    if n==3:
        h=coords[1:];normal=np.cross(h[1]-h[0],h[2]-h[0])
        height=abs(float(h[0]@normal))/np.linalg.norm(normal);d['planeDistance_A']=height
        if electrons==24:require(height<1e-6 and max(abs(v-120)for v in angles)<1e-4,'平面三角形不成立')
        else:require(height>.25 and 95<min(angles)<=max(angles)<115,'三角锥形不成立')
    else:
        bary=np.linalg.solve(np.vstack((coords[1:].T,np.ones(4))),[0,0,0,1])
        d['barycentric']=bary.tolist()
        require(min(bary)>.1 and min(angles)>100 and max(angles)<118,'晶体内四面体不成立')
