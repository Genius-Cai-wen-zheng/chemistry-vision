"""Turn the independent per-model table and a frozen 3D shelf into an offline
inspection report. Never synthesize data for unmeasured assets.

python tools/measure_atlas.py --audit ../reports/models/distance/independent
"""
import argparse,base64,csv,hashlib,io,json,math,subprocess
from pathlib import Path

def sha(b):
    return hashlib.sha256(b).hexdigest()

def space(pts):
    a,b,c=pts
    u,v=[[x-y for x,y in zip(p,b,strict=True)] for p in (a,c)]
    prod=math.hypot(*u)*math.hypot(*v)
    assert prod>1e-12
    cross=[u[k]*v[(k+1)%3]-v[k]*u[(k+1)%3] for k in range(3)]
    return math.degrees(math.atan2(math.hypot(*cross),math.fsum(x*y for x,y in zip(u,v,strict=True))))

def parse(row,data,library,tail):
    key='lab/'+row['模型 ID']
    a=library[key]
    obj=data['geometries'][key]
    g=data['catalog'][key]
    assert a['key']+'.glb'==row['源 GLB'] and key in library
    binary=base64.b64decode(g['prefix'],validate=True)+tail
    assert sha(binary)==row['源 SHA-256']==g['sha256']
    assert binary==Path('dist/data/media',row['源 GLB']).read_bytes()
    j=json.loads(binary[20:20+int.from_bytes(binary[12:16],'little')])
    order=list(map(int,row['点序'].split('-')))
    positions=obj['positions']
    total=int(row['粒子数'])
    assert total==len(positions) and len(order)==min(total,3) and len(set(order))==len(order)
    assert all(len(v)==4 and all(math.isfinite(e) for e in v[1:])for v in positions)
    assert min(order)>=1 and max(order)<=total
    # The root is a proper rotation plus optional translation. Validate the
    # coordinate convention before using distances in its local frame.
    root=j['nodes'][0]
    assert j['scenes'][j['scene']]['nodes']==[0]
    assert 'matrix' not in root and root.get('scale',[1,1,1])==[1,1,1]
    assert abs(math.hypot(*root['rotation'])-1)<1e-7
    assert set(root['children'])==set(range(1,len(j['nodes'])))
    meshpoints=[]
    for i,site in enumerate(positions,1):
        node=j['nodes'][i]
        assert j['meshes'][node['mesh']]['name'].startswith('sphere#')
        assert 'matrix' not in node and len(node['translation'])==3
        meshpoints.append(node['translation'])
    # All relative coordinates must agree up to a single change of origin.
    shifts=[[a-b for a,b in zip(p[1:],q,strict=True)]for p,q in zip(positions,meshpoints,strict=True)]
    assert max(math.dist(v,shifts[0])for v in shifts)<1e-7,(key,shifts[:3])
    rodcount=len(j['nodes'])-total-1
    assert all(j['meshes'][q['mesh']]['name'].startswith('rod#')for q in j['nodes'][total+1:])
    unit=obj.get('unit','Å')
    assert unit in ('Å','晶格常数 a = 1')
    factor=1 if unit=='Å' else obj['cell']['lengths'][0]
    if unit!='Å':assert obj['cell']['lengthUnit']=='Å' and factor>0
    sample=[meshpoints[k-1]for k in order]
    distance=math.dist(*sample[:2])*factor*100
    assert distance>0 and math.isfinite(distance)
    ref=float(row['距离源 pm'])
    seen=float(row['距离实读 pm'])
    assert abs(distance-ref)<1e-5 and abs(distance-seen)<.050001,(key,distance,ref,seen)
    angle=None
    if len(sample)==3:
        a0=space(sample)
        a1=float(row['空间角源 °'])
        a2=float(row['实读 °'])
        assert abs(a0-a1)<1e-5 and abs(a0-a2)<.050001,(key,a0,a1,a2)
        assert row['转回 RGBA SHA 相同']=='1'
        assert row['初始 RGBA SHA-256']==row['转回 RGBA SHA-256'] and len(row['转回 RGBA SHA-256'])==64
        angle={'computed':a0,'shown':a2,'linear':row['测角']=='横看／沿轴',
               'restored':True,'centresVisible':bool(row['正视三标记角误差 °'])}
    else:
        assert obj['model']=='分子' and not row['实读 °'] and not row['转回 RGBA SHA 相同']
    return dict(id=key,file=a['key']+'.glb',model=row['模型'],pmPerUnit=100*factor,
        order=order,centres=total,rods=rodcount,distancePm={'computed':distance,'shown':seen},
        angleDeg=angle,raw=row)

def build(audit,shelf,target,folder):
    folder.mkdir(exist_ok=True,parents=True)
    target.parent.mkdir(exist_ok=True,parents=True)
    raw=shelf.read_bytes()
    report=(audit/'全库逐件核对.csv').read_bytes()
    summary=json.loads((audit/'coverage-summary.json').read_bytes())
    assert summary['digest']==sha(raw)
    s=raw.decode('utf-8')
    assert s.count('id="native-data"')==1
    d=json.loads(s.split('<script type="application/json" id="native-data">')[1].split('</script>')[0])
    library={v['id']:v for v in json.loads(Path('dist/data/library.json').read_bytes())['assets']}
    assert d['geometries']==json.loads(Path('dist/data/models.json').read_bytes())
    tail=base64.b64decode(d['mesh'],validate=True)
    rows=[parse(r,d,library,tail)for r in csv.DictReader(io.StringIO(report.decode('utf-8-sig')))]
    assert len(rows)==len({r['id']for r in rows})==438
    assert {r['id'] for r in rows}=={k for k,v in d['catalog'].items()if v.get('file')}
    facts=dict(models=len(rows),sites=sum(r['centres']for r in rows),rods=sum(r['rods']for r in rows),
        angleModels=sum(r['angleDeg']is not None for r in rows),angleSitesClear=sum(bool(r['angleDeg'] and r['angleDeg']['centresVisible'])for r in rows),
        distanceMaxPm=max(abs(q['computed']-q['shown'])for q in (r['distancePm'] for r in rows)),
        angleMaxDeg=max(abs(q['computed']-q['shown'])for q in (r['angleDeg']for r in rows) if q))
    assert facts['sites']==6981 and facts['angleModels']==424
    meta=dict(source=sha(raw),table=sha(report),version=d['stamp'],observations=facts)
    artifact=dict(meta=meta,rows=rows)
    (folder/'measurements.json').write_text(json.dumps(artifact,ensure_ascii=False,indent=1)+'\n')
    artifact['base']={'mesh':d['mesh'],'licenses':d['licenses']}
    for k in ('geometries','catalog'):artifact['base'][k]={q['id']:d[k][q['id']] for q in rows}
    bundle=folder/'atlas.js'
    subprocess.run(['node','tools/measure_atlas.mjs',str(bundle)],check=True)
    html=Path('tools/measure_atlas.html').read_text()
    script=bundle.read_text().replace('</script','<\\/script')
    css=Path('tools/measure_atlas.css').read_text()
    if bundle.with_name('atlas.js.LEGAL.txt').exists():artifact['base']['licenses']+='\n'+bundle.with_name('atlas.js.LEGAL.txt').read_text()
    body=json.dumps(artifact,ensure_ascii=False,separators=(',',':'),allow_nan=False).replace('<','\\u003c')
    assert all(html.count(m)==1 for m in ('{{style}}','{{payload}}','{{script}}'))
    assert '</style' not in css.lower() and '</script' not in script.lower()
    compiled=html.replace('{{style}}',css).replace('{{script}}',script).replace('{{payload}}',body)
    assert compiled.lower().count('<script')==2 and compiled.lower().count('</script>')==2
    target.write_text(compiled)
    meta['output']=sha(target.read_bytes())
    (folder/'metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=1)+'\n')
    print(facts)
    print(target,target.stat().st_size,meta['output'])

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--audit',type=Path,required=True)
    parser.add_argument('--page',type=Path,default=Path('output/ChemistryVision-3D.html'))
    parser.add_argument('--target',type=Path,default=Path('output/Measure-Review.html'))
    parser.add_argument('--work',type=Path,default=Path('work/measure-atlas'))
    opt=parser.parse_args()
    build(opt.audit,opt.page,opt.target,opt.work)
