"""Recalculate browser distance/angle labels from the archived world positions, without a projection.
Compute angle with atan2(cross-product norm, dot product) to cross-check acos-based probes."""
import argparse,csv,hashlib,io,json,math,re
from pathlib import Path
from collections import Counter
from page_assess import sha,load

sets=['fragment-touch','readouts','solid-readings']
modes=['auto','webgl']
def labels(row,group):
    k=row['id'];d=row['actual'];size='1024x600'
    if k.endswith('/numeric') and isinstance(d,list):
        for t in d:
            yield k.removesuffix('/numeric'),size,t['target'],t['gotLength'],t['gotAngle'],'按当前晶体或晶体内离子的几何解释'
    elif k.endswith('/numbers'):
        yield k.removesuffix('/numbers'),size,d['targets'],*d['got'],d['angleMeaning']
    elif k.endswith('/numeric') and k.startswith('lab/mol/H2O/NH3/'):
        _,__,___,____,model,sz,suffix=k.split('/')
        yield 'lab/mol/'+model,sz,['H·#2',('O'if model=='H2O'else'N')+'·#1','H·#3'],*d['got'],'双屏中单个分子，气相参考'
    elif group.startswith('readouts-') and k in ('lab/solid/quartz/bridge','lab/solid/quartz/labels'):
        order=['Si·#1','O·#4','Si·#8'] if k.endswith('/bridge')else ['Si·#1','O·#5','Si·#9']
        yield 'lab/solid/quartz',size,order,d['taps'][1]['result'],d['taps'][2]['result'],'石英桥氧处的 Si—O—Si 夹角'
def values(positions):
    assert all(len(p)==3 and all(map(math.isfinite,p))for p in positions)
    a,b,c=positions
    assert min(math.dist(a,b),math.dist(c,b),math.dist(a,c))>0
    left=[x-y for x,y in zip(a,b)]
    right=[x-y for x,y in zip(c,b)]
    cross=[left[i-2]*right[i-1]-left[i-1]*right[i-2] for i in range(3)]
    dot=math.fsum(x*y for x,y in zip(left,right))
    return math.dist(a,b)*100,math.degrees(math.atan2(math.hypot(*cross),dot))
def point(raw,index,unit):
    t,i=index.split('·#');n=int(i)
    assert 1<=n<=len(raw)
    el,*coords=raw[n-1]
    assert el==t,(el,t)
    return [float(z)*unit for z in coords]
def rx(value,unit):
    match=re.findall(r'(?<![#0-9.])([0-9]+[.][0-9])'+re.escape(unit),value)
    assert len(match)==1,(value,unit)
    return float(match[0])
def create(docs,catalog):
    lines=[];totals=Counter();index={}
    for family in sets:
        for mode in modes:
            group=family+'-'+mode
            if group not in docs:continue
            for no,x in enumerate(docs[group]['cases'],1):
                for nth,(asset,size,order,label,angle,note) in enumerate(labels(x,group),1):
                    key=(family,x['id'],nth)
                    who=' — '.join(order)
                    assert ' — '.join(order[:2]) in label and who in angle,(x['id'],who,angle)
                    if catalog:
                        m=catalog[asset];source=m.get('unit','Å')
                        assert source in ('Å','晶格常数 a = 1')
                        factor=1. if source=='Å'else float(m['cell']['lengths'][0])
                        assert source=='Å'or m['cell']['lengthUnit']=='Å'
                        world=[point(m['positions'],v,factor) for v in order]
                    else:raise ValueError('需要模型字典')
                    dist_pm,theta=values(world)
                    printed_pm=rx(label,' pm');printed=rx(angle,'°')
                    assert abs(printed_pm-dist_pm)<=.050001 and abs(printed-theta)<=.050001,(key,dist_pm,theta,label,angle)
                    numeric=(who,printed_pm,printed)
                    assert index.setdefault(key,numeric)==numeric,key
                    totals[group]+=1
                    coords=json.dumps(world,ensure_ascii=False,separators=(',',':'))
                    lines.append([asset,size,who,source,factor,coords,f'{dist_pm:.6f}',f'{printed_pm:.1f}',f'{theta:.6f}',f'{printed:.1f}',
                        note,group,no,x['id'],nth,label,angle,x['conclusion']])
    stream=io.StringIO(newline='')
    fields=['模型 ID','视口 CSS px','点选顺序','原始单位','统一乘数至 Å','世界坐标 Å','复算距离 pm','显示距离 pm',
      '复算角度 °','显示角度 °','解释范围','原始检查组','组内记录序号','记录 ID','第几组点','距离原文','角度原文','原项判定']
    w=csv.writer(stream);w.writerow(fields);w.writerows(lines)
    data=stream.getvalue().encode('utf-8-sig')
    stats=dict(measurements=len(lines),groups=totals,paired=len(index),sha256=hashlib.sha256(data).hexdigest())
    return data,stats
def audit(groups,models,output,strict):
    names={family+'-'+mode for family in sets for mode in modes}
    if strict:assert names<=set(groups)
    docs={k:groups[k]for k in names&set(groups)}
    if not docs:return None
    assert all(doc['input']['dist/data/models.json']==sha(models) for doc in docs.values())
    data,stats=create(docs,load(models))
    if strict:
        assert stats['measurements']==2*stats['paired']
        assert all(stats['groups'][k+'-auto']==stats['groups'][k+'-webgl']>0 for k in sets)
    if output:output.write_bytes(data)
    return dict(stats,modelSha256=sha(models))
def check_archive(doc,folder,src,project):
    file=folder/'measured.csv';assert doc['sha256']==sha(file)
    with file.open(encoding='utf-8-sig',newline='')as f:rows=list(csv.reader(f))[1:]
    assert len(rows)==doc['measurements']
    assert Counter(v[11]for v in rows)==doc['groups']
    gx={k:src('raw/'+k+'.json')for k in doc['groups']}
    for line in rows:
        g=gx[line[11]];row=g['cases'][int(line[12])-1]
        assert row['id']==line[13]and row['conclusion']==line[17]
        asset,size,order,label,angle,note=list(labels(row,line[11]))[int(line[14])-1]
        assert [asset,size,' — '.join(order)]==line[:3]
        assert line[10]==note and line[15:17]==[label,angle]
        assert line[3]in('Å','晶格常数 a = 1')and float(line[4])>0
        world=json.loads(line[5]);l,t=values(world)
        assert f'{l:.6f}'==line[6]and f'{t:.6f}'==line[8]
        assert float(line[7])==rx(label,' pm')and float(line[9])==rx(angle,'°')
        assert abs(float(line[7])-l)<=.050001 and abs(float(line[9])-t)<=.050001
    if project:
        model=project/'dist/data/models.json'
        assert sha(model)==doc['modelSha256'] and create(gx,load(model))[0]==file.read_bytes()
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--raw',type=Path,required=True);p.add_argument('--models',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True);p.add_argument('--partial',action='store_true');o=p.parse_args()
    assert not o.out.exists()
    docs={f.stem:load(f)for k in sets for f in o.raw.glob(k+'-*.json') if f.stem.rsplit('-',1)[-1]in modes}
    print(audit(docs,o.models,o.out,not o.partial))
