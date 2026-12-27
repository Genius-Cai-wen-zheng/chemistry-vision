"""Read raw assets, lesson metadata, delivered molecular JSON and binary GLBs independently."""
from collections import Counter, defaultdict
from itertools import combinations, product
from math import dist, sqrt, isfinite
import json, struct, re
import numpy as np
from rdkit import Chem,RDLogger
from scipy.spatial.transform import Rotation
from checks import BASIS, Rejected, require, geometry, angle, xyz, formula
from public_data import geometry_id
from fragments import validate as fragment,FRAGMENTS,DATA as CIF
from crystal_pairs import PAIRS,validate as validate_pair
from evidence import SRC,DIST,THIS,Evidence,cmdline,read,sha
RDLogger.DisableLog('rdApp.warning')
DATA = DIST/'data'
REF = THIS/'references.json'
FRESH=THIS/'public-conformers.json'

def fit_order(d):
    atoms = d['atoms']
    n=len(atoms); edges={};adj=[set() for _ in atoms]
    for i,j,b in d['bonds']:
        require(type(i)==type(j)==int and 0<=i<n and 0<=j<n and i!=j,'原子编号越界')
        key = tuple(sorted((i,j)))
        require(isinstance(b,(int,float)) and not isinstance(b,bool) and b in (1,1.5,2,3) and key not in edges,'连接重复或键级无效')
        r=dist(atoms[i][1:],atoms[j][1:])
        require(.55<r<3.2,'异常核间距 '+str(r))
        edges[key]=b
        adj[i].add(j);adj[j].add(i)
    require(all(adj),'孤立原子')
    for i,a in enumerate(atoms):
        val = sum(edges[tuple(sorted((i,j)))] for j in adj[i])
        if a[0]=='H': require(val==1,'H 价键数')
        if a[0]=='C' and d['id']!='CO': require(val==4, 'C 价键数')
    for r in d['rings']:
        require(len(set(r))==len(r)==6 and all(atoms[i][0]=='C' for i in r),'离域圆应位于六碳环')
        require(all(edges.get(tuple(sorted((i,j))))==1.5 for i,j in zip(r,r[1:]+r[:1])),'苯环未闭合或芳香标记错误')
    for mark in d['marks']:
        require(len(set(mark['atoms']))==len(mark['atoms'])>0 and all(0<=i<n for i in mark['atoms']), '标记原子越界')
    return edges,adj

def skeleton(symbols, edges):
    raw=Chem.RWMol()
    for a in symbols:
        x=Chem.Atom(a);x.SetNoImplicit(True);raw.AddAtom(x)
    for i,j in edges: raw.AddBond(i,j,Chem.BondType.SINGLE)
    return raw.GetMol()

def match_identity(d,edges,adj):
    names=[a[0] for a in d['atoms']]
    target=skeleton(names,edges)
    if d['id']=='C60':
        require(len(edges)==90 and all(len(q)==3 for q in adj) and
                Counter(map(len,Chem.GetSymmSSSR(target)))=={5:12,6:20}, 'C60 拓扑错误')
        actual=[dist(d['atoms'][i][1:],d['atoms'][j][1:]) for i,j in edges]
        require(Counter(round(v,3) for v in actual)=={1.458:60,1.401:30},'C60 气相拟合键长错误')
        return {'rings':{'5':12,'6':20},'sourceFit':'Hedberg 1991'}
    expected=Chem.AddHs(Chem.MolFromSmiles(d['smiles']))
    expectedKey=Chem.MolToInchiKey(expected)
    require(expectedKey==d['inchiKey'] and Chem.GetFormalCharge(expected)==0, '标识符或分子净电荷错误')
    require(len(Chem.GetMolFrags(expected))==1 and expected.GetNumAtoms()==len(names) and expected.GetNumBonds()==len(edges),'结构与 SMILES 数目不同')
    query=skeleton([a.GetSymbol() for a in expected.GetAtoms()],[(b.GetBeginAtomIdx(),b.GetEndAtomIdx())for b in expected.GetBonds()])
    mapping=target.GetSubstructMatch(query)
    require(len(mapping)==len(names),'SMILES 原子连接不同构')
    renumbered=Chem.RenumberAtoms(expected,list(np.argsort(mapping).astype(int).tolist()))
    raw=Chem.RWMol(renumbered)
    # Match actual orders, including aromatic markings, using sanitization to permit
    # valid alternating Kekulé drawings. Treat symmetric terminal nitro oxygens equally.
    for (i,j),order in edges.items():
        b=raw.GetBondBetweenAtoms(i,j)
        require(b is not None,'映射边丢失')
        if b.GetIsAromatic():
            require(order in (1.,1.5,2.),'芳香标记错误')
            b.SetBondType({1:Chem.BondType.SINGLE,1.5:Chem.BondType.AROMATIC,2:Chem.BondType.DOUBLE}[order])
            b.SetIsAromatic(order==1.5)
        elif b.GetBondTypeAsDouble()!=order:
            require(sorted([names[i],names[j]]) in (['N','O'],['O','O'],['O','S'],['O','P'])
               and d.get('bondStyle') in ('nitro','links'),'键级与 SMILES 不符 '+str((i,j,order)))
            # Check the complete local multiplicity instead of attaching it to one oxygen.
            root=max((i,j),key=lambda i:len(adj[i]))
            require(sorted(edges[tuple(sorted((root,k)))] for k in adj[root])==
                    sorted(b.GetBondTypeAsDouble() for b in renumbered.GetAtomWithIdx(root).GetBonds()),'连接标记与实际键级不符')
    raw=raw.GetMol()
    Chem.SanitizeMol(raw)
    require(Chem.MolToInchiKey(raw)==expectedKey,'键级或立体标识不符')
    cf=Chem.Conformer(len(names))
    for i,a in enumerate(d['atoms']):cf.SetAtomPosition(i,a[1:])
    cf.Set3D(True)
    raw.RemoveAllConformers();raw.AddConformer(cf)
    Chem.RemoveStereochemistry(raw)
    Chem.AssignStereochemistryFrom3D(raw)
    Chem.AssignStereochemistry(raw,force=True,cleanIt=True)
    fromXYZ=Chem.MolToInchiKey(raw)
    # Some names leave stereochemistry unspecified. Only declared stereochemistry
    # can be contradicted by the illustrated example.
    require(fromXYZ.split('-')[0]==expectedKey.split('-')[0], '三维连接标识不符')
    if expectedKey.split('-')[1]!='UHFFFAOYSA':
        require(fromXYZ==expectedKey,'三维立体结构不符 '+fromXYZ+' / '+expectedKey)
    return dict(identity=expectedKey,fromXYZ=fromXYZ,netCharge=0)

def check_reference(d,refs):
    s=d['source']; key=d['id'];url=d['url']
    require(url.startswith('https://') and s,'缺少来源')
    if s.startswith('NIST'):
        cas=re.search(r'casno=(\d+)',url)[1]
        src=refs['NIST'][cas]
        require(src['url']==url,'来源链接错误')
        if key=='COCl2':
            require('重建' in s,'未说明重建')
            table={row[0]:float(row[1]) for row in src['internal']}
            o,c,l,r=xyz(d['atoms'])
            for label,x in [('rCO',dist(c,o)),('rCCl',dist(l,c)),('rCCl',dist(r,c)),('aClCCl',angle(l,c,r)),('aOCCl',angle(o,c,r))]:
                require(abs(x-table[label])<.0001,'光气内坐标核验失败 '+label)
            return dict(method='气相实验内坐标重建',sourceHash=src['sha256'])
        require(geometry_id(d['atoms'])==src['pairDigest'],'与 NIST 原始笛卡尔坐标核间距不符')
        return dict(method='NIST 气相参考坐标。参数可能含拟合或假定值',sourceHash=src['sha256'])
    if 'PubChem' in s:
        cid=s.split()[-1]; nominal=d.get('reflection',{}).get('identity',s).split()[-1]
        source=refs['PubChem'][cid]; expected=refs['PubChem'][nominal]['inchiKey']
        require(expected==d['inchiKey'] and '/compound/'+nominal+'#' in url,'PubChem CID 或结构标识错误')
        require(source['pairDigest']==geometry_id(d['atoms']),'与 PubChem 3D 原始 SDF 核间距不符')
        if 'reflection' in d:
            require(source['inchiKey']!=expected and expected.split('-')[0]==source['inchiKey'].split('-')[0],'镜像拓扑异常')
        original=refs['fresh'][cid]
        for actual in sorted({nominal,cid}):
            external=refs['fresh'][actual]
            require(external['sdfKey']==external['keyFromXYZ']==external['propertyKey']==refs['PubChem'][actual]['inchiKey'],
                 '直接下载的 PubChem 属性、去标后重建立体或标识不符')
            require(external['pairDigest']==refs['PubChem'][actual]['pairDigest'] and
                    external['sdfFormula']==external['formula'] and formula(external['formula'])==formula(d['formula']),'另取 PubChem 构象的核间距或分子式不同')
        return dict(independentCid=cid,conformer=original['conformer'],publicSdfBatch=original['sdf'],
                    directPropertyBatch=original['properties'],method='PubChem 3D 计算构象'+('的镜像' if 'reflection' in d else ''),sourceHash=source['sha256'])
    require(s.startswith(('RDKit','PySCF','气相衍射拟合')),'计算方法不明')
    return dict(method=s+'。核验结构和标注，未重做量化计算或衍射实验')

def check_export(d,export,adj):
    require(export['model']=='分子' and d['atoms']==export['positions'] and '单位 Å' in export['conventions'],'导出坐标、单位不符')
    for k,v in [('id','id'),('formula','formula'),('name','name'),('shape','shape'),('source','source'),('url','url'),('smiles','smiles'),('inchiKey','InChIKey'),('info','guide')]:
        require(d.get(k)==export.get(v),'导出字段不符 '+k)
    require((export.get('condensed') or '')==d['condensed'],'导出简式不符')
    p=xyz(d['atoms'])
    require(len(export['bonds'])==len(d['bonds']),'导出键数不符')
    for (i,j,m),(a,b,v,r) in zip(d['bonds'],export['bonds']):
        symbols={d['atoms'][q][0] for q in (i,j)}
        missing=d.get('bondStyle')=='links' or d.get('bondStyle')=='nitro' and symbols=={'N','O'}
        expected='连接' if missing else '芳香环连接' if m==1.5 else m
        require((i+1,j+1,expected)==(a,b,v) and abs(dist(p[i],p[j])*100-r)<.000501,'导出键表长度或键型不符')
    keys={(min(a,b),j,max(a,b)) for j,ns in enumerate(adj) for a,b in combinations(ns,2)}
    for a,b,c,value in export['angles']:
        i,j,k=a-1,b-1,c-1
        key=(min(i,k),j,max(i,k))
        require(key in keys and abs(angle(p[i],p[j],p[k])-value)<.000501, '导出键角值不符')
        keys.remove(key)
    require(not keys,'导出遗漏键角')

def read_glb(raw):
    magic,version,n,size,typ=struct.unpack_from('<4s4I',raw)
    require((magic,version,n,typ)==(b'glTF',2,len(raw),0x4e4f534a),'GLB 头错误')
    doc=json.loads(raw[20:20+size])
    binary_len,tag=struct.unpack_from('<II',raw,20+size)
    require(tag==0x004e4942 and 28+size+binary_len==n and all('uri' not in b for b in doc['buffers']),'GLB 含缺失或外部缓冲区')
    require(not doc.get('animations'),'分子模型出现未说明的动画')
    require(doc['scenes'][doc['scene']]['nodes']==[0],'根节点不唯一')
    root=doc['nodes'][0]
    require(sorted(root['children'])==list(range(1,len(doc['nodes']))),'GLB 存在无效节点')
    require(not set(root)&{'matrix','scale'} and abs(np.linalg.norm(root['rotation'])-1)<1e-6,'根变换包含非刚体缩放')
    rotation=Rotation.from_quat(root['rotation'])
    atoms=[];rods=[]
    for idx in root['children']:
        node=doc['nodes'][idx]
        require(not set(node)&{'matrix','children'},'GLB 子变换未核验')
        p=node['translation']; symbol=node['name'].split()[0]; scale=node['scale']
        require(all(isfinite(v) and v>0 for v in scale) and all(isfinite(v) for v in p),'GLB 非法比例或坐标')
        mesh=doc['meshes'][node['mesh']]['primitives'][0]
        v=doc['accessors'][mesh['attributes']['POSITION']]
        if symbol=='segment':
            require(abs(v['max'][1]-.5)<1e-5 and abs(v['min'][1]+.5)<1e-5,'棍状网格尺寸异常')
            rods.append((p,scale[1],node['rotation']))
        else:
            require(max(scale)-min(scale)<1e-7 and node['name']==f'{symbol} {len(atoms)+1}', 'GLB 元素球标识或比例异常')
            require(max(abs(abs(x)-1)for x in v['max']+v['min'])<1e-5,'球形网格边界异常')
            atoms.append([symbol,*rotation.apply(p)])
    return doc, atoms, rods

def solid_links(doc,rods,d,world,delta):
    """Match every GLB rod to an expected chemical/contact segment or cell edge."""
    from crystals import CODES,pairs,reference
    from scipy.optimize import linear_sum_assignment
    rows=d['atoms'];key=d['id'];rot=Rotation.from_quat(doc['nodes'][0]['rotation'])
    supposed=[]
    if key in FRAGMENTS or key in PAIRS:
        graph=[(i-1,j-1,1)for i,j,t in d['links']]
    elif key in CODES:
        graph=sorted(pairs(key,rows))
    else:
        length={'NaCl':.5,'CsCl':sqrt(3)/2,'CaF2':sqrt(3)/4,'C':sqrt(3)/4,'Cu':sqrt(.5),'Fe':sqrt(3)/2,'graphite':d.get('graphiteCC',1.42)}[key]
        graph=[(i,j,1)for i,j in combinations(range(len(rows)),2)if abs(dist(rows[i][1:],rows[j][1:])-length)<1e-6]
    for i,j,t in graph:
        supposed.extend([((world[i]+world[j])/2,world[i]-world[j],t,(i,j))]*t)
    frame=key not in ('graphite','blackP')and key not in FRAGMENTS
    if frame:
        basis=reference(key)[0] if key in CODES else np.eye(3)
        if key=='I2-crystal':basis=np.diag(np.array(d['cell']['lengths'])/d['cell']['lengths'][0])
        for axis in range(3):
            for a in product(range(2),repeat=3):
                if a[axis]:continue
                b=list(a);b[axis]=1
                v=rot.apply(basis@a)-delta;w=rot.apply(basis@b)-delta
                supposed.append(((v+w)/2,v-w,1,None))
    require(len(rods)==len(supposed),'晶体 GLB 连线数量不符')
    seen=[(rot.apply(mid),rot.apply(Rotation.from_quat(quat).apply([0,h,0])))for mid,h,quat in rods]
    C=np.array([p for p,x,t,k in supposed])[:,None,:]-np.array([p for p,x in seen])[None,:,:]
    D=np.asarray([x for p,x,t,k in supposed])[:,None,:];E=np.asarray([x for p,x in seen])[None,:,:]
    mismatch=np.minimum(np.linalg.norm(D-E,axis=-1),np.linalg.norm(D+E,axis=-1))
    indices,targets=linear_sum_assignment(np.linalg.norm(C,axis=-1)+mismatch)
    doubles=defaultdict(list)
    for i,j in zip(indices,targets):
        p,q,t,k=supposed[i]
        require(mismatch[i,j]<1e-5,'晶体 GLB 连线轴向或长度错误')
        if t==2:doubles[k].append(seen[j][0]-p)
        else:require(np.linalg.norm(C[i,j])<1e-5,'晶体 GLB 连线中心错误')
    for (i,j),(u,v) in doubles.items():
        require(np.linalg.norm(u+v)<1e-5 and np.linalg.norm(u-v)>.004 and abs(u@(world[j]-world[i]))<1e-5,'晶体分子双键重合或偏移')
    return dict(visibleConnections=len(graph),doublePairs=len(doubles),cellEdges=12 if frame else 0)

def verify_world(path,d):
    raw=path.read_bytes()
    doc,atoms,rods=read_glb(raw)
    names=[a[0]for a in d['atoms']]
    require(doc['nodes'][0]['name']==d['name'] and names==[a[0]for a in atoms],'GLB 原子数、顺序或名称异常')
    p=np.array([a[1:] for a in d['atoms']]); q=np.array([a[1:] for a in atoms])
    # Compare world coordinates after the recorded proper rotation and a translation.
    rotate=Rotation.from_quat(doc['nodes'][0]['rotation'])
    delta=rotate.apply(p)-q
    error=float(np.linalg.norm(delta-delta[0],axis=1).max())
    require(error<1e-6,'GLB 不是原模型的刚体变换')
    extras={}
    if d.get('solid'):
        extras=solid_links(doc,rods,d,q,delta[0])
    else:
        j=0
        for a,b,k in d['bonds']:
            if d.get('bondStyle')=='links' or d.get('bondStyle')=='nitro' and {names[a],names[b]}=={'N','O'}: k=1
            if k==1.5:k=1
            # Check count, direction, centers and separation, independent of symbol labels.
            expected=q[b]-q[a]
            mids = []
            for _ in range(int(k)):
                mid,h,quat=rods[j];j+=1
                observed=rotate.apply(Rotation.from_quat(quat).apply([0,h,0]))
                require(np.linalg.norm(observed-expected)<1e-5,'GLB 杆长度或方向与键不同')
                mids.append(rotate.apply(mid))
            require(np.linalg.norm(np.mean(mids,axis=0)-(q[a]+q[b])/2)<1e-6,'GLB 杆未对齐原子中心')
            if len(mids)>1: require(min(dist(x,y) for x,y in combinations(mids,2))>.04,'多重键重叠')
        require(len(rods)-j==60*len(d['rings']),'GLB 离域圆或棍数不符')
        for r in d['rings']:
            c=q[r].mean(axis=0)
            rads=[dist(c,rotate.apply(rods[t][0])) for t in range(j,j+60)]
            require(max(rads)-min(rads)<1e-5 and .5<min(rads)<.95,'环内标记半径不符')
            j+=60
    return atoms,dict(file=path.name,sha256=sha(path),maxWorldResidual=error,rodCount=len(rods),**extras)

def validate_molecule(d, exported, asset, refs, summary):
    key=d['id']
    summary.update(name=d['name'],formula=d['formula'],atoms=len(d['atoms']),bonds=len(d['bonds']),
                   source=d['source'],url=d['url'],page=asset['source'],unit='Å')
    xyz(d['atoms'])
    counts=Counter(a[0]for a in d['atoms'])
    require(formula(d['formula'])==(counts,0),'分子式与坐标不符')
    if d.get('condensed'):require(formula(d['condensed'])==(counts,0),'简式与分子式不符')
    require(d['formula'] in asset['name'] and d['name'] in asset['name'] and
            asset['origin']==d['source'] and asset['ref']==d['ref'],'目录名称、化学式或来源不符')
    require(asset['source']=='B%d-P%d'%(d['ref'][0]+1,d['ref'][1]),'册页映射错误')
    edges,adj=fit_order(d)
    summary.update(match_identity(d,edges,adj))
    check_export(d,exported,adj)
    summary.update(check_reference(d,refs))
    world,glb=verify_world(DATA/'media'/(asset['key']+'.glb'),d)
    summary.update(glb=glb)
    if key in BASIS:
        require(refs['NIST'][BASIS[key][-1]]['url']==d['url'],'参考物质 CAS 不符')
        if key=='C6H6':
            require(len(d['rings'])==1 and len(edges)==12 and '离域' in d['info'],'苯环离域说明缺失')
            ring=d['rings'][0]
            hs=[[q for q in adj[i] if d['atoms'][q][0]=='H'] for i in ring]
            require(all(len(h)==1 for h in hs),'苯环并非每个碳连一个氢')
            indices=ring+[h[0]for h in hs]
        else:
            require(all(o==(2 if key=='CO2' else 1)for o in edges.values()),'标准分子键级错误')
            indices=list(range(len(world)))
        summary['referenceSource']=geometry(key,[d['atoms'][i]for i in indices])
        summary['measuredWorld']=geometry(key,[world[i]for i in indices])

def validate_solid(v,asset,summary):
    key=v['id']; ps=v['positions'];names=[a[0] for a in ps]
    summary.update(name=v['name'],formula=v['formula'],unit=v['unit'],page=asset['source'],source=asset['origin'])
    if key in PAIRS:
        validate_pair(v,asset,summary)
        _,summary['glb']=verify_world(DATA/'media'/(asset['key']+'.glb'),dict(name=v['name'],atoms=ps,solid=True,id=key,links=v['links'],cell=v['cell']))
        return
    if key in FRAGMENTS:
        fragment(v,asset,summary)
        _,summary['glb']=verify_world(DATA/'media'/(asset['key']+'.glb'),dict(name=v['name'],atoms=ps,solid=True,id=key,links=v['links']))
        return
    require(v['model']=='晶体' and asset['kind']=='solid' and len(set(map(tuple,ps)))==len(ps),'晶体分类或晶胞重复')
    if key=='ice-Ih':
        from ice_ih import validate_primary
        validate_primary(v,asset,summary)
        return
    cc=1.42;gap=3.35
    if key=='graphite' and v.get('cell'):
        from crystals import REF
        a,b,c=REF[key]['cell'][:3];cc=a/sqrt(3);gap=c/2
    world,glb=verify_world(DATA/'media'/(asset['key']+'.glb'),dict(name=v['name'],atoms=ps,solid=True,id=key,graphiteCC=cc))
    summary.update(glb=glb)
    if key in {'Si','Mg','BaTiO3','CO2-dry'}:
        from crystals import validate
        validate(key,v,asset,summary)
        return
    if key=='graphite':
        require(v['unit']=='Å' and len({p[3]for p in ps})==2,'石墨层数')
        first,second=sorted({p[3]for p in ps})
        require(abs(second-first-gap)<1e-5,'石墨层间距')
        p=np.array([a[1:]for a in ps])
        adj=[[j for j,b in enumerate(p) if abs(dist(a,b)-cc)<1e-6] for a in p]
        require(max(map(len,adj))==3 and all(abs(angle(p[a],p[i],p[b])-120.)<1e-5 for i,lst in enumerate(adj) for a,b in combinations(lst,2)),'石墨层内键角或配位')
        summary.update(layerSpacing_A=second-first,CC_A=cc,coordination=3)
        return
    expected={
        'NaCl':({'Cl⁻':4,'Na⁺':4},{'Cl⁻':6,'Na⁺':6}),
        'CsCl':({'Cs⁺':1,'Cl⁻':1},{'Cs⁺':8,'Cl⁻':8}),
        'CaF2':({'Ca²⁺':4,'F⁻':8},{'Ca²⁺':8,'F⁻':4}),
        'C':({'C':8},{'C':4}),
        'Fe':({'Fe':2},{'Fe':8}),
        'Cu':({'Cu':4},{'Cu':12})}
    require(v['unit']==('晶格常数 a = 1' if v.get('cell')else'晶胞边长 = 1'),'晶胞单位错误')
    counts,cn=expected[key]
    pts={}; weight=Counter()
    for typ,*p in ps:
        require(all(0<=q<=1 for q in p),'晶胞坐标越界')
        weight[typ]+=2**-sum(q in (0,1) for q in p)
        pos=tuple(q%1 for q in p)
        require(pts.get(pos,typ)==typ,'周期镜像种类不符')
        pts[pos]=typ
    require(weight==counts==Counter(pts.values()),'晶胞均摊计数不符')
    require(sum(formula(t)[1]*c for t,c in counts.items())==0,'晶胞电荷未抵消')
    if len(counts)>1:require(v['structure']=='离子晶体','误作单分子')
    periodic=[(s,np.array(p)+shift) for p,s in pts.items() for shift in product((-1,0,1),repeat=3)]
    for a,typ in pts.items():
        ds=[(dist(a,b),t)for t,b in periodic if dist(a,b)>1e-9]
        nearest=min(d for d,t in ds)
        neighbors=[t for d,t in ds if abs(d-nearest)<1e-6]
        require(abs(nearest-v['nearest'])<.000501 and len(neighbors)==cn[typ] and (len(counts)==1 or typ not in neighbors),'配位数或最近邻错误')
    summary.update(fractionalCounts=dict(weight),coordination=cn,netCharge=0)

def run(out):
    report=Evidence('models',out,[SRC/'models.json',DATA/'models.json',DATA/'library.json',REF,FRESH,
          SRC/'localSites.json',SRC/'localStructure.js',CIF/'basis.json',CIF/'pair-basis.json',*[CIF/(v+'.cif') for v in [*FRAGMENTS.values(),*PAIRS.values()]]])
    raw=read(SRC/'models.json')
    exported=read(DATA/'models.json')
    refs=read(REF);fresh=read(FRESH)
    require(not fresh['variations'] and set(fresh['byCid'])==set(refs['PubChem']),'独立 PubChem 数据与项目参考表不一致')
    refs['fresh']=fresh['byCid']
    report.data.update(publicBatches=fresh['batches'])
    library={a['id']:a for a in read(DATA/'library.json')['assets']}
    report.record('models/index','所有标准模型都有唯一 ID，且源库与交付库一致',{'molecules':len(raw),'exports':len(exported)},
                  len(raw)==len(set(d['id'] for d in raw)) and set(BASIS).issubset({d['id']for d in raw})
                  and set('lab/mol/'+d['id'] for d in raw)=={a for a in exported if a.startswith('lab/mol/')})
    for d in raw:
        k='lab/mol/'+d['id'];details={}
        try:
            validate_molecule(d,exported[k],library[k],refs,details)
            ok=True
        except (Rejected,ValueError,IndexError,KeyError,OSError) as e:
            ok=False;details['error']=str(e)
        report.record(k,'化学式、元素、连接、键级、立体标识、原子数、来源与导出坐标一致。GLB 保持刚体几何。五种标准物质另核参考值',details,ok)
    for k,v in exported.items():
        if not k.startswith('lab/solid/'):continue
        details={}
        try:validate_solid(v,library[k],details);ok=True
        except (Rejected,ValueError,IndexError,KeyError,OSError) as e:
            ok=False;details['error']=str(e)
        target='晶体类别、周期配位、计数、电荷与导出姿态相符。石墨检查层间距、层数和层内几何'
        if v['id']in PAIRS:target='按 CIF 位点与第一配位层独立复算单胞或层片，GLB 球心、连接及边框与真实几何相符。'
        if v['id']in FRAGMENTS:
            target='按 COD 晶体最近邻独立复算局部结构，逐点对照世界坐标和导出球棍。石英核桥氧及截面外配位，离子核电子数、总电荷、构型及连接说明。'
        report.record(k,target,details,ok)
    for k,a in library.items():
        if a['kind']!='compare':continue
        parts=['lab/mol/'+x for x in k.split('/')[2:]]
        ok=(len(parts)==len(set(parts))==2 and parts==a['parts'] and
            all(x in exported and exported[x]['model']=='分子'for x in parts))
        report.record(k,'比较双方均对应已核验分子，导出两个模型的引用顺序相同',dict(parts=parts,source=a['source'],tip=a['tip']),ok)
    report.save()

if __name__=='__main__':run(cmdline().parse_args().out)
