"""Read actual triangle indices and positions of every export.
Certify each distinct binary surface and its instances, including orientation.
"""
from replay import read,write
from geom import *
from collections import Counter

def triangular(v,n,ix,kind):
    assert np.isfinite(v).all() and np.isfinite(n).all()
    assert n.shape==v.shape and ix.min()>=0 and ix.max()<len(v)
    assert abs(np.linalg.norm(n,axis=1)-1).max()<1e-6
    if kind=='sphere':
        assert abs(np.linalg.norm(v,axis=1)-1).max()<1e-6
    else:
        assert kind=='rod'
        assert abs(abs(v[:,1])-.5).max()<1e-6
        radius=np.linalg.norm(v[:,[0,2]],axis=1)
        assert np.minimum(radius,abs(radius-1)).max()<1e-6
    tri=v[ix]
    signed=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
    dot=(signed*tri.mean(1)).sum(1)
    assert dot.min()>1e-9
    # At UV seams and rim splits the same position may be encoded several times.
    # Merge equal coordinates at 1 part per million of the reference radius.
    points,remap=np.unique(v.round(6),axis=0,return_inverse=True)
    faces=remap.reshape(-1)[ix]
    directed=faces[:,[0,1,1,2,2,0]].reshape((-1,2))
    assert not np.any(directed[:,0]==directed[:,1])
    assert len(np.unique(directed,axis=0))==len(directed)
    undirected,pairs=np.unique(np.sort(directed,axis=1),axis=0,return_counts=True)
    assert np.all(pairs==2)
    euler=len(points)-len(undirected)+len(tri)
    assert euler==2
    return dict(kind=kind,triangles=len(tri),vertices=len(v),weldedVertices=len(points),edges=len(undirected),
                euler=euler,minOrientation=float(dot.min()))

def verify(path,known):
    model=MODELS[path]
    g,b=parse(path)
    assert len(g['buffers'])==1 and 'uri' not in g['buffers'][0]
    assert not g.get('images') and not g.get('textures') and not g.get('animations')
    assert g['scenes'][g['scene']]['nodes']==[0]
    root=g['nodes'][0]
    assert root['children']==list(range(1,len(g['nodes'])))
    assert not ({'matrix','translation','scale'}&root.keys())
    assert abs(np.linalg.norm(root['rotation'])-1)<1e-8
    assigned=[];seen={}
    for mesh in g['meshes']:
        p,=mesh['primitives']
        assert p.get('mode',4)==4
        kind=mesh['name'].split('#')[0]
        idx=(p['attributes']['POSITION'],p['attributes']['NORMAL'],p['indices'])
        if idx not in seen:
            arrays=[accessor(g,b,i) for i in idx]
            key=hashlib.sha256(b''.join(x.tobytes()for x in arrays)).hexdigest()
            if key not in known:
                v,n,ix=arrays
                known[key]=triangular(v.astype(float),n.astype(float),ix.reshape((-1,3)),kind)
            seen[idx]=key
        key=seen[idx]
        assert known[key]['kind']==kind
        assigned.append(key)
    bytype=Counter()
    ntri=0;offsets=[]
    for j,node in enumerate(g['nodes'][1:]):
        key=assigned[node['mesh']]
        kind=known[key]['kind']
        ntri+=known[key]['triangles'];bytype[kind]+=1
        assert 'matrix' not in node and not node.get('children')
        x,y,z=node['scale']
        assert min(x,y,z)>0 and abs(x-z)<1e-9
        if j<len(model['positions']):
            symbol,*xyz=model['positions'][j]
            assert node['name']==f'{symbol} {j+1}'
            assert kind=='sphere' and abs(x-y)<1e-9 and 'rotation' not in node
            offsets.append(np.array(node['translation'])-xyz)
        else:
            assert kind=='rod' and node['name'].startswith('segment ')
            assert abs(np.linalg.norm(node['rotation'])-1)<1e-8
    assert len(offsets)==len(model['positions'])
    spread=float(np.ptp(offsets,axis=0).max())
    assert spread<1e-8,(path,spread)
    return dict(id=path,geometryIds=sorted(set(assigned)),instances=dict(bytype),
                trianglesInstanced=ntri,maxTranslationSpread=spread)
def run():
    inputs=read(OUT/'inputs.json')
    known={};listings=[]
    for path,expected in inputs['geometry'].items():
        assert hashlib.sha256(glb_path(path).read_bytes()).hexdigest()==expected
        try:listings.append(verify(path,known))
        except Exception:print('surface failure',path,flush=True);raise
    summary=dict(checked=len(listings),distinctBuffers=len(known),
                 trianglesInstanced=sum(l['trianglesInstanced']for l in listings),
                 maxTranslationSpread=max(l['maxTranslationSpread']for l in listings))
    digest={k:hashlib.sha256((ROOT/k).read_bytes()).hexdigest() for k in ('src/render3d.js','src/raycast.js') if (ROOT/k).is_file()}
    write(OUT/'surface-results.json',dict(summary=summary,templates=known,sourceFiles=digest,records=listings))
    print(summary)
if __name__=='__main__':
    if os.getpriority(os.PRIO_PROCESS,0)<7:os.nice(7-os.getpriority(os.PRIO_PROCESS,0))
    run()
