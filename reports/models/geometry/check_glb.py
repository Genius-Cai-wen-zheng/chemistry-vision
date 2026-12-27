"""Validate distributed GLB triangle buffers, runtime geometry and per-bond rigid offsets."""
from geometry import *
import collections
from scipy.spatial.distance import pdist,cdist
d=json.loads((OUT/'runtime-snapshot.json').read_text())
m={k:v for k,v in MODELS.items() if '/cloud/' not in k}
totals=collections.Counter()
maxerr=collections.defaultdict(float)
issues=[]
files={}
focus=[]
def near(label,x,y,eps=1e-8):
    e=np.max(np.abs(np.asarray(x)-np.asarray(y)),initial=0.)
    maxerr[label]=max(maxerr[label],float(e))
    assert e<eps,(label,e)
def check_mesh(g,buf):
    assert not g.get('images') and not g.get('textures') and not g.get('animations')
    assert len(g['buffers'])==1 and 'uri' not in g['buffers'][0]
    seen=set()
    for mesh in g['meshes']:
        assert len(mesh['primitives'])==1
        p=mesh['primitives'][0]
        assert p.get('mode',4)==4
        i=p['attributes']['POSITION']
        if i in seen:continue
        seen.add(i)
        vertices=accessor(g,buf,i)
        normals=accessor(g,buf,p['attributes']['NORMAL'])
        indices=accessor(g,buf,p['indices'])
        assert np.isfinite(vertices).all() and np.isfinite(normals).all()
        assert len(vertices)==len(normals) and indices.max()<len(vertices) and len(indices)%3==0
        near('normal_len',np.linalg.norm(normals,axis=1),1,1e-6)
        near('accessor_min',vertices.min(0),g['accessors'][i]['min'],1e-7)
        near('accessor_max',vertices.max(0),g['accessors'][i]['max'],1e-7)
        faces=vertices[indices.reshape(-1,3)]
        areas=np.linalg.norm(np.cross(faces[:,1]-faces[:,0],faces[:,2]-faces[:,0]),axis=1)
        assert areas.min()>1e-9
        if mesh['name'].startswith('sphere'):
            near('sphere_len',np.linalg.norm(vertices,axis=1),1,1e-6)
        else:
            radii=np.linalg.norm(vertices[:,[0,2]],axis=1)
            near('rod_y',abs(vertices[:,1]),.5,1e-7)
            near('rod_rad',np.minimum(abs(radii-1),radii),0,1e-6)
        totals['unique_indexed_geometries']+=1
        totals['triangles_in_binary']+=len(faces)
def check(key):
    model=m[key];run=d[key]
    g,buf=parse(key)
    files[key]=hashlib.sha256(glb_path(key).read_bytes()).hexdigest()
    check_mesh(g,buf)
    a,b,R=geometry(key)
    nodes=g['nodes']
    assert g['scenes'][g['scene']]['nodes']==[0] and nodes[0]['children']==list(range(1,len(nodes)))
    assert len(a)+len(b)+1==len(nodes)
    assert 'translation' not in nodes[0] and 'scale' not in nodes[0]
    for idx,n in enumerate(nodes[1:]):
        assert min(n['scale'])>0 and 'matrix' not in n
        if 'rotation' in n:near('rotation_len',np.linalg.norm(n['rotation']),1)
        if idx<len(a):
            assert n['name']==run['atomNames'][idx]+' '+str(idx+1)
            assert g['meshes'][n['mesh']]['name'].startswith('sphere')
            near('sphere_uniform_scale',n['scale'],a[idx,3])
        else:
            assert g['meshes'][n['mesh']]['name'].startswith('rod')
            near('cyl_uniform_radius',n['scale'][0],n['scale'][2])
    positions=np.array([item[1:]for item in model['positions']],dtype=float)
    near('pairwise_centres',pdist(positions),pdist(a[:,:3]))
    near('atom_r',run['a'],a)
    near('runtime_root_R',Rotation.from_quat(run['R']).as_matrix(),R)
    nr=len(run['B'])
    assert len(b)==nr+len(run['lines'])
    near('rod_endpoint_and_radius',np.array(run['B']).reshape(-1,7),b[:nr])
    near('line_endpoints',np.array(run['lines']).reshape(-1,6),b[nr:,:6])
    near('view_radius',run['maxr'],view(a)[0]/3.65)
    totals['molecules' if '/mol/' in key else 'solids']+=1
    totals['atoms']+=len(a);totals['rods']+=nr;totals['guides']+=len(b)-nr
    # Geometric checks independent of the viewer/application layout.
    step=0;counts=collections.Counter()
    for row in model.get('bonds',model.get('links')):
        i,j=int(row[0])-1,int(row[1])-1
        order=row[2] if row[2] in (2,3) else 1
        counts[order]+=1
        if '/mol/'in key:totals[f'bond_{order}']+=1
        rods=b[step:step+order];step+=order
        if len(row)==4:near('json_rounding_pm',np.linalg.norm(a[j,:3]-a[i,:3])*100,row[3],.00051)
        axis=a[j,:3]-a[i,:3]
        starts=rods[:,:3];ends=rods[:,3:6]
        shift=starts-a[i,:3]
        near('rod_parallel',ends-starts,axis)
        near('rod_perp',shift@axis,0)
        near('rod_centred',shift.mean(0),0)
        assert np.all(np.linalg.norm(shift,axis=1)+rods[:,6]<min(a[i,3],a[j,3]))
        if order>1:assert np.all(pdist(starts)>2*rods[0,6])
        # The centreline's closest point to an unrelated sphere. Require radius clearance too.
        other=np.delete(a,[i,j],axis=0)
        if len(other):
            along=(other[:,None,:3]-starts)@axis/(axis@axis)
            closest=starts+np.clip(along,0,1)[:,:,None]*axis
            gap=np.linalg.norm(other[:,None,:3]-closest,axis=2)-rods[None,:,6]-other[:,None,3]
            if np.any(gap < -1e-8):issues.append(dict(id=key,type='third_atom',bond=row,gap=float(gap.min())))
    assert step+len(run['rings'])*60+len(model.get('hydrogenBonds',[]))*4==nr
    for ring in run['rings']:
        carbon=a[ring,:3];center=carbon.mean(0)
        ringrods=b[step:step+60]
        n=np.linalg.svd(carbon-center)[2][-1]
        near('ring_closure',ringrods[:,:3],np.roll(ringrods[:,3:6],1,axis=0))
        near('ring_centre',ringrods[:,:3].mean(0),center)
        if key.endswith('/C6H6'):
            near('benzene_plane',np.r_[a[:,:3]-center,ringrods[:,:3]-center]@n,0)
        step+=60;totals['inner_circles']+=1
    sep=cdist(a[:,:3],a[:,:3])-a[:,3,None]-a[None,:,3]
    np.fill_diagonal(sep,np.inf)
    if sep.min()<-1e-8:issues.append(dict(id=key,type='atom_overlap',gap=float(sep.min())))
    if key.rsplit('/',1)[-1] in ['C2H4','C2H2','C6H6','acrylonitrile','C60','dichloroetheneZ','dichloroetheneE','halogenS','halogenR','lacticS','lacticR','CO2-dry','ice-Ih','NaCl','graphite','quartz']:
        focus.append(dict(id=key,atoms=len(a),rods=nr,lines=len(b)-nr,links_by_degree=dict(counts)))
def stereo():
    ez={};rs={};mirror={}
    for label in ['dichloroetheneE','dichloroetheneZ','dibromoetheneE','dibromoetheneZ']:
        a,_,R=geometry(label);p=a[:,:3]@R.T
        axis=p[3]-p[2];u=p[0]-p[2];v=p[1]-p[3]
        x=np.cross(axis,u);y=np.cross(axis,v);cos=float(x@y/(np.linalg.norm(x)*np.linalg.norm(y)))
        assert cos*(-1 if label.endswith('E') else 1)>.999
        ez[label]=cos
    for base,cip in [('halogen',[0,1,2,4]),('lactic',[0,5,4,6])]:
        for suffix in ('S','R'):
            label=base+suffix
            a,_,R=geometry(label);p=a[cip,:3]@R.T
            det=float(np.linalg.det(p[:3]-p[-1]))
            assert det*(-1 if suffix=='R' else 1)>0
            rs[label]=det
    for k in sorted(m):
        if not k.endswith('R') or not k[:-1]+'S'in m:continue
        a,b,R=geometry(k);a2,b2,R2=geometry(k[:-1]+'S')
        a,b=transform(a,b,R);a2,b2=transform(a2,b2,R2)
        a2[:,0]*=-1;b2[:,[0,3]]*=-1
        err=max(abs(a-a2).max(),max(cdist(b,b2).min(1).max(),cdist(b,b2).min(0).max()))
        mirror[k]=float(err)
        assert err<1e-5,(k,err)
    return dict(ez_normal_cos=ez,cip_det=rs,mirrored_pairs=mirror)
if __name__=='__main__':
    assert set(m)==set(d)
    for k in m:
        try:check(k)
        except Exception as e:
            print('failure',k,repr(e),flush=True);raise
    conf=stereo()
    report=dict(totals=dict(totals),maxerr=dict(maxerr),issues=issues,focus=focus,stereo=conf)
    (OUT/'glb-results.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
    (OUT/'glb-digests.json').write_text(json.dumps(files,ensure_ascii=False,indent=1))
    print(totals,maxerr,'issues',len(issues),issues[:10],conf)

    assert not issues,issues[:5]
