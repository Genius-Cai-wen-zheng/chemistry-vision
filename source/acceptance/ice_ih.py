"""Independent Ice Ih checks from the COD neutron refinement. No averaged H site is
treated as a fully occupied proton. The displayed ordered example must obey ice rules."""
from pathlib import Path
from itertools import combinations,product
from collections import Counter,defaultdict
from math import sqrt,dist
import json,subprocess,re
import numpy as np
from scipy.spatial.transform import Rotation
from scipy.spatial.distance import cdist,pdist
from checks import require,angle,xyz
from evidence import BASE,SRC,DIST,THIS,Evidence,cmdline,read,sha

KEY='lab/solid/ice-Ih'
CIF=THIS/'crystals/9015208.cif'
DIGEST='68f2f63a8b093520c519b5628614f3377aa4d5c7baac1d983c59cbab1d70d042'
A=4.497479;C=7.322382
BASIS=np.array([[A,-A/2,0],[0,A*sqrt(3)/2,0],[0,0,C]])
def reference():
    require(sha(CIF)==DIGEST,'未识别的 COD 文件')
    raw=CIF.read_text()
    data={line.split()[0]:line.split(maxsplit=1)[1]for line in raw.splitlines()if line.startswith('_')and len(line.split())>1}
    require('T = 100 K'in raw and data['_space_group_IT_number']=='194'and data['_cell_formula_units_Z']=='4','物相或温度不符')
    require(float(data['_cell_length_a'])==A and float(data['_cell_length_b'])==A and float(data['_cell_length_c'])==C and float(data['_cell_angle_gamma'])==120,'晶格常数不符')
    ops=raw.split('_space_group_symop_operation_xyz')[1].split('loop_')[0].strip().splitlines()
    labels=raw.split('_atom_site_occupancy')[1].split('loop_')[0].strip().splitlines()
    require(len(ops)==24 and len(labels)==3,'对称操作或原始位点数量错误')
    sites=defaultdict(list)
    for line in labels:
        atom,*coord=line.split();x,y,z,weight=map(float,coord)
        require(weight==(1 if atom=='O'else .5),'氢位占据率不符')
        # Expand the operation strings exactly on the printed CIF sites.
        # Merge special-position duplicates within 0.001 Å due to rounding.
        t={'x':x,'-x':-x,'y':y,'-y':-y,'z':z,'-z':-z,'x-y':x-y,'-x+y':y-x,'1/2+z':.5+z,'1/2-z':.5-z}
        for op in ops:
            f=np.array([t[p]%1 for p in op.split(',')])
            if all(np.linalg.norm(BASIS@(f-s-np.rint(f-s)))>.001 for s in sites[atom]):sites[atom].append(f)
    require({k:len(v)for k,v in sites.items()}=={'O':4,'H1':4,'H2':12},'分数位置展开异常')
    return sites

def periodic_sites(rows):
    # Cartesian data are in units of a. Reduce against the actual oblique lattice.
    ref=reference();hist=Counter();used=set();max_error=0.;keys=[]
    for sym,*point in rows:
        f=np.linalg.solve(BASIS,A*np.array(point))
        errs=[(np.linalg.norm(BASIS@(f-q-np.rint(f-q))),label,i) for label,group in ref.items()
              if label[0]==sym for i,q in enumerate(group)]
        err,label,i=min(errs);max_error=max(max_error,err)
        require(err<.001,'氧或氢位点偏离 100 K 衍射结构')
        used.add((label,i));hist[label]+=1;keys.append((label,i))
    return dict(maxSiteResidual_A=max_error,displayedSites=dict(hist),uniquePeriodicSites=dict(Counter(v[0]for v in used))),keys

def evaluate(rows,bonds,hlinks,n=6,visible=True):
    require(n in (6,18)and len(rows)==3*n and Counter(q[0]for q in rows)=={'H':2*n,'O':n},'水分子局部个数错误')
    p=xyz(rows)*A;O=[i for i,v in enumerate(rows) if v[0]=='O'];H=[i for i,v in enumerate(rows)if v[0]=='H']
    spatial,classes=periodic_sites(rows)
    require(len(bonds)==2*n and all(q[2]==1 for q in bonds),'O—H 共价键数量或键级错误')
    cov={tuple(sorted([j,h]))for j in O for h in H if dist(p[j],p[h])<1.13}
    require(cov=={tuple(sorted([i,j]))for i,j,_ in bonds},'近氢归属和 O—H 键表不同')
    donor={h:min(O,key=lambda i:dist(p[i],p[h]))for h in H}
    require(set(Counter(donor.values()).values())=={2}and len(set(donor.values()))==n,'每个氧必须恰有两个近氢')
    near={tuple(sorted([a,b]))for a,b in combinations(O,2)if dist(p[a],p[b])<3.02}
    pairs=[tuple(sorted([donor[h],j]))for h,j in hlinks]
    require(len(near)==n and len(hlinks)==(n if visible else 0),'邻接数量或虚线开关不符')
    require(not visible or set(pairs)==near and len({h for h,j in hlinks})==n,'相邻氧之间应只有一个供体氢')
    centers=O[:6]
    parent=[tuple(sorted([u,v]))for u,v in zip(centers,centers[1:]+centers[:1])]
    require(all(i in near for i in parent),'六元环不闭合')
    outOfPlane=p[centers,2]-np.mean(p[centers,2])
    require(min(abs(outOfPlane))>.35 and all(t*u<0 for t,u in zip(outOfPlane,np.roll(outOfPlane,1))),'默认六元环没有交替起伏')
    oh=[dist(p[h],p[donor[h]])for h in H]
    oo=[dist(p[u],p[v])for u,v in near]
    ho=[dist(p[h],p[j])for h,j in hlinks]
    angles=[angle(p[h],p[j],p[k])for j in O for h,k in combinations([h for h in H if donor[h]==j],2)]
    linear=[angle(p[donor[h]],p[h],p[o]) for h,o in hlinks]
    require(min(oh)>.96 and max(oh)<1 and min(oo)>2.7 and max(oo)<2.8,'最近邻距离不在晶体范围')
    require(min(angles)>105 and max(angles)<114,'晶态 H—O—H 的位点夹角不符')
    require(not visible or min(linear)>175 and min(ho)>1.7 and max(ho)<1.9,'O—H···O 的氢键方向或长度有误')
    outgoing=Counter(donor[h]for h,j in hlinks);incoming=Counter(j for h,j in hlinks)
    counts=[[outgoing[j],incoming[j]]for j in centers]
    if n==18:
        require(spatial['uniquePeriodicSites'].get('O')==4 and sum(spatial['uniquePeriodicSites'].values())==12,'所示氢排布不满足周期重复')
        require(not visible or counts==[[2,2]]*6,'中心水应各参与两给两受共四条氢键')
        # Verify the infinite periodic example, not only the visible cutout.
        census={classes[i]:np.linalg.solve(BASIS,p[i])%1 for i in range(len(rows))}
        o=[v for k,v in census.items() if k[0]=='O'];h=[v for k,v in census.items()if k[0]!='O']
        extO=[BASIS@(v+t)for v in o for t in product((-1,0,1),repeat=3)]
        extH=[BASIS@(v+t)for v in h for t in product((-1,0,1),repeat=3)]
        ring_data=[]
        for v in o:
            center=BASIS@v
            shell=[q for q in extO if .1<dist(q,center)<3.02]
            require(len(shell)==4,'周期展开后氧的配位数不为四')
            active=[q for q in extH if dist(q,center)<1.1]
            require(len(active)==2,'周期展开后氧的近氢数不为二')
            owners=[]
            for q in shell:
                shared=[r for r in extH if dist(r,center)+dist(r,q)<dist(q,center)+.03]
                require(len(shared)==1,'相邻氧之间氢占据不为一')
                owners.append(int(dist(shared[0],center)<1.1))
            require(sum(owners)==2,'周期展开后给受不平衡')
            ring_data.append([sum(owners),4-sum(owners)])
        spatial['periodicDonorAcceptor']=ring_data
    bounds=lambda t:[min(t),max(t)]if len(t) else []
    return dict(molecules=n,covalent=len(cov),hydrogenBonds=len(hlinks),ringHeight_A=bounds(outOfPlane),
        centralDonorAcceptor=counts,OH_A=bounds(oh),OO_A=bounds(oo),H_to_acceptor_A=bounds(ho),
        HOH_deg=bounds(angles),OHO_deg=bounds(linear),**spatial)

def world(glb,model):
    from models import read_glb
    doc,balls,rods=read_glb(glb.read_bytes())
    metadata=doc['asset']['extras']
    rows=model['positions']
    require(metadata['cell']==model['cell'] and metadata['unit']=='a'and metadata['source']==model['source'],'GLB 缺晶胞参数或坐标单位不符')
    require([x[0]for x in balls]==[x[0]for x in rows]and len(rods)==36,'GLB 节点数异常')
    raw=xyz(rows);absolute=xyz(balls);rotation=Rotation.from_quat(doc['nodes'][0]['rotation'])
    delta=rotation.apply(raw)-absolute
    error=np.linalg.norm(delta-delta[0],axis=1).max()
    require(error<1e-6,'GLB 变形')
    points=rotation.inv().apply(absolute)
    sites=[(a-1,b-1)for a,b,_ in model['links']];dash=[(a-1,b-1)for a,b in model['hydrogenBonds']]
    found=Counter();ranges=defaultdict(list)
    for pos,length,quat in rods:
        half=Rotation.from_quat(quat).apply([0,length/2,0])
        ends=np.array([pos-half,pos+half])
        ok=False
        for i,(a,b) in enumerate(sites+dash):
            start,stop=points[a],points[b];axis=stop-start
            t=np.sort((ends-start)@axis/(axis@axis))
            if min(t)<-1e-6 or max(t)>1+1e-6:continue
            if np.max(np.linalg.norm(np.cross(ends-start,axis),axis=1))>1e-6:continue
            found[i]+=1;ok=True
            if i<len(sites):
                require(abs(min(t))<1e-6 and abs(max(t)-1)<1e-6,'共价连接未完整覆盖两原子')
            else:
                require(0<min(t)<max(t)<1,'氢键虚线越界')
                ranges[i].append(t.tolist())
            break
        require(ok,'导出图中出现无归属连线')
    require([found[i]for i in range(18)]==[1]*12+[4]*6,'氢键需独立绘制四段虚线')
    for lines in ranges.values():
        lines.sort()
        require(all(u[1]<v[0]for u,v in zip(lines,lines[1:])),'虚线段互相连接或重叠')
    return dict(file=glb.name,sha256=sha(glb),balls=len(balls),rods=len(rods),covalent=12,dashes=[len(v) for v in ranges.values()],
                maxWorldResidual=error,maxPairwiseResidual_A=A*max(abs(pdist(raw)-pdist(absolute))))
def validate_primary(model,entry,details):
    cell=model['cell']
    details.update(source=entry['source'],cell=cell,origin=model['source'],unit=model['unit'],reference='COD 9015208',doi='10.1063/1.1765099')
    require(entry['source']=='B4-P77'and set(entry['additional'])>={'B4-P76','B4-P79'} and '9015208'in model['source'],'教材定位和 COD 记录不同')
    require(cell['lengths']==[A,A,C]and cell['angles']==[90,90,120]and cell['number']==194 and cell['condition']=='100 K','晶格参数或温度不符')
    require('a = 1'in model['unit'] and 'Å'in model['meaning']and model['formula']=='H2O'and all(s in model['note']for s in ('½','示意','平均','不能由此断定','气态水')),'晶体与气相水、半占位与氢位示意未区分')
    details.update(evaluate(model['positions'],[[a-1,b-1,z]for a,b,z in model['links']],[[a-1,b-1]for a,b in model['hydrogenBonds']]))
    details['glb']=world(DIST/'data/media'/(entry['key']+'.glb'),model)
def run(o):
    from screen import Screen
    from touch import case,same,capture
    model=read(DIST/'data/models.json')[KEY]
    entry=next(x for x in read(DIST/'data/library.json')['assets'] if x['id']==KEY)
    glb=DIST/'data/media'/(entry['key']+'.glb')
    e=Evidence('ice-ih',o.out,[SRC/'ice.js',CIF,DIST/'data/library.json',DIST/'data/models.json',DIST/'app.js',DIST/'app.css',glb])
    e.data['scope']='晶体平均结构取自 Fortes 等，J. Chem. Phys. 120 (2004), 11376–11379，DOI 10.1063/1.1765099。验 100 K 平均氧位、半占据氢位和一种满足冰规则的周期示例，不宣称宏观氢有序。'
    data={}
    try:validate_primary(model,entry,data);ok=True
    except Exception as err:ok=False;data['error']=str(err)
    e.record(KEY,'默认六元环含六个完整水分子、12 个 O—H 和六条 H···O。GLB 每条氢键单独绘成四段。',data,ok)
    script="""const build=require('esbuild');const m=build.buildSync({entryPoints:[process.argv[1]],bundle:true,platform:'node',format:'cjs',write:false});const data={};new Function('module','exports',m.outputFiles[0].text)(data,{});let result=[];for(let n of [1,2])for(let q of [true,false])result.push(data.exports.iceModel({repeat:n,links:q}));console.log(JSON.stringify(result));"""
    values=json.loads(subprocess.check_output(['node','-e',script,str(SRC/'ice.js')],cwd=BASE))
    for index,x in enumerate(values):
        n,show=(6 if index<2 else 18),index%2==0
        obs=dict(size=n,links=show,source='src/ice.js / iceModel')
        try:
            obs.update(evaluate(x['atoms'],x['bonds'],x['hydrogenBonds'],n,show))
            require(x['atoms'][:18]==model['positions'],'六元环与导出数据位置不符')
            if index==0:
                require([[a+1,b+1]for a,b in x['hydrogenBonds']]==model['hydrogenBonds'],'氢键表未同步')
            ok=True
        except Exception as err:ok=False;obs['error']=str(err)
        e.record(KEY+('/ring'if n==6 else'/shell')+('/on'if show else'/off'),
          '起伏六元环保留原子位置。显示近邻时中心六水均两给两受，晶格周期展开满足冰规则。隐藏氢键后共价连接保持。',obs,ok)
    with Screen(e,size=(1024,600))as s:
        with case(s,KEY+'/controls','P1','冰模型依次加近邻，隐藏、显示氢键，切回六元环，微调旋转后复位。','按钮响应正确，切换后保留完整水分子，复位还原。','reset')as d:
            s.route(KEY);s.settle()
            first=capture(s,d,'first')
            d['initialText']=s.body();d['firstImage']=s.snapshot('ring')
            s.tap('repeat:2');b=capture(s,d,'near')
            d['nearText']=s.body();d['nearImage']=s.snapshot('shell')
            require('六元环'in d['initialText']and '加近邻'in d['initialText'] and '18'in d['nearText'] and not same(first,b),'扩展不生效')
            s.tap('mv:links');hide=capture(s,d,'noLinks')
            require(not same(b,hide),'氢键开关无效')
            s.tap('mv:links');s.tap('repeat:1');s.tap('mv:fine');s.tap('rotateStep:0:left')
            require(not same(first,capture(s,d,'rotated')),'微调无变化')
            s.tap('mv:reset');require(same(first,capture(s,d,'restored')),'未回初态')
        with case(s,KEY+'/source','P0','点击资料来源，浏览坐标说明与晶格参数。','标明 100 K、统计占据率、氢位示意及气相与固态的适用范围。','source')as d:
            s.tap('sources')
            text=s.p.locator('#modal[open]').inner_text()
            d['text']=text
            require(all(k in text for k in ('100 K','9015208','4.497479','7.322382','½','氢','有序','气态水')),'资料说明缺项')
            compact=''.join(text.split())
            require('a=b=4.497479Å' in compact and 'c=7.322382Å'in compact and 'γ=120°'in compact and 'a=b=c='not in compact,'误标为立方等边轴或缺六方夹角')
        e.record('ice-ih/network','运行中无脚本异常和网络错误。',dict(errors=s.errors,failed=s.failed,external=s.external),not(s.errors or s.failed or s.external))
    e.save()
if __name__=='__main__':run(cmdline().parse_args())
