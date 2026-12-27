"""Blender import and measurement audit for the supplied ChemView courseware.

No project renderer, exporter, JavaScript or project-supplied validators are used.
All scene measurements come from the Blender import, not the source metadata.
"""
from collections import Counter, defaultdict
from pathlib import Path
from hashlib import sha256
from math import degrees, acos
import sys
import json
import traceback

import bpy
import addon_utils
import io_scene_gltf2
import numpy as np

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit_common import arguments, inventory, write_json, require, import_glb


BASIS = np.array([[1.,0,0],[0,0,-1],[0,1,0]])  # glTF (x,y,z) -> Blender (x,-z,y)
SHAPES = {}
MATERIALS = {}
TOL = dict(world=2e-5, transform=1e-5, raw_normals=2e-6, normal_degrees=.05,
           linear_color=2e-6, weld_decimals=7, source_pm=.000501, source_degrees=.000501,
           blender_pm=.0015, blender_degrees=.002)
GUIDES = {'#557080':'aromatic', '#557190':'unit_cell', '#139889':'ice_h_bond'}


def maximum(a):
    return float(np.max(np.abs(a), initial=0))


def vectors(seq, attr, dtype, cols=3):
    raw = np.empty(len(seq)*cols, dtype=dtype)
    seq.foreach_get(attr, raw)
    return raw.reshape(-1,cols)


def decode(doc, binary, index):
    a = doc['accessors'][index]
    v = doc['bufferViews'][a['bufferView']]
    dtype = np.dtype({5126:'<f4', 5123:'<u2', 5125:'<u4'}[a['componentType']])
    cols = {'SCALAR':1,'VEC3':3}[a['type']]
    stride = dtype.itemsize*cols
    offset = a.get('byteOffset',0)
    require(v['buffer']==0 and v.get('byteStride',stride)==stride and 'sparse' not in a
            and offset+stride*a['count'] <= v['byteLength'], 'invalid/non-contiguous buffer range')
    result = np.frombuffer(binary, dtype=dtype, offset=v.get('byteOffset',0)+offset,
                           count=a['count']*cols).reshape(-1,cols)
    require(np.isfinite(result).all(), 'invalid attribute component')
    if 'min' in a:
        require(maximum(result.min(0)-a['min']) < 1e-6 and maximum(result.max(0)-a['max']) < 1e-6,
                'accessor bounds mismatch')
    return result


def edge_stats(tris):
    directed = tris[:,[[0,1],[1,2],[2,0]]].reshape(-1,2).astype(np.int64)
    span = int(directed.max())+1
    a,b = directed.T
    edge_id = np.minimum(a,b)*span + np.maximum(a,b)
    unique,counts = np.unique(edge_id,return_counts=True)
    return dict(edges=len(unique), boundary=int(np.sum(counts==1)), overfull=int(np.sum(counts>2)),
                repeated_direction=len(directed)-len(np.unique(a*span+b)))


def connected(tris):
    neighbors = defaultdict(set)
    for x,y,z in tris.tolist():
        neighbors[x].update((y,z))
        neighbors[y].update((z,x))
        neighbors[z].update((x,y))
    seen = set()
    todo = [next(iter(neighbors))]
    while todo:
        node = todo.pop()
        if node not in seen:
            seen.add(node)
            todo.extend(neighbors[node]-seen)
    return len(seen) == len(neighbors)


def geometry(mesh, primitive, doc, binary, shape):
    """Check the actual triangle corners and Blender split normals against input.

    Full numeric tests are memoized by SHA-256 of source AND imported geometry,
    including indices and normals. Every imported mesh is read back individually.
    """
    require(mesh.has_custom_normals and len(mesh.polygons)==len(mesh.loop_triangles)>0,
            'expected custom normals and triangles')
    pos = vectors(mesh.vertices,'co',np.float32)
    tri = vectors(mesh.loop_triangles,'vertices',np.int32)
    loops = vectors(mesh.loop_triangles,'loops',np.int32)
    normals = vectors(mesh.corner_normals,'vector',np.float32)[loops]
    source_pos = decode(doc,binary,primitive['attributes']['POSITION'])
    source_normals = decode(doc,binary,primitive['attributes']['NORMAL'])
    source_tri = decode(doc,binary,primitive['indices']).reshape(-1,3)
    h = sha256(shape.encode())
    for arr in (pos,tri,normals,source_pos,source_tri,source_normals):
        h.update(str((arr.shape, arr.dtype)).encode())
        h.update(arr.tobytes())
    key = h.hexdigest()
    if key in SHAPES:
        return key
    require(len(source_pos)==len(source_normals) and source_tri.max()<len(source_pos)
            and len(source_tri)==len(tri) and len(np.unique(tri))==len(pos), 'triangle/index count')
    p, n = pos.astype(float),normals.astype(float)
    pp = p[tri]
    require(maximum(pp - (source_pos @ BASIS.T)[source_tri]) < 1e-6, 'Blender triangle coordinates/order')
    require(maximum(np.linalg.norm(source_normals,axis=1)-1)<TOL['raw_normals'], 'raw normals not normalized')
    reference = (source_normals @ BASIS.T)[source_tri]
    normal_error = maximum(n-reference)
    # Blender's custom corner normals are quantized. Compare direction in degrees
    # independently from unit length, winding, and the original accessor values.
    deviation = np.arctan2(np.linalg.norm(np.cross(n,reference),axis=2),(n*reference).sum(2))
    angular_error = degrees(float(deviation.max()))
    require(angular_error<TOL['normal_degrees'] and maximum(np.linalg.norm(n,axis=2)-1)<2e-6,
            f'normal deviation {angular_error} degrees')
    a,b,c = pp.transpose(1,0,2)
    cross = np.cross(b-a,c-a)
    twice_area = np.linalg.norm(cross,axis=1)
    require(twice_area.min() > 1e-10, 'zero-area triangle')
    face = cross / twice_area[:,None]
    min_dot = float((n*face[:,None,:]).sum(2).min())
    volume = float((a*cross).sum()/6)
    require(min_dot > .98 and (a*face).sum(1).min() > 0 and volume > 0, 'normal/winding/volume failure')
    require(np.linalg.matrix_rank(p-p.mean(0))==3, 'flat geometry')
    if shape=='sphere':
        require(maximum(np.linalg.norm(p,axis=1)-1)<2e-6 and 4.13 < volume < 4.20,'non-spherical atom')
    else:
        radius = np.linalg.norm(p[:,:2],axis=1)
        require(maximum(np.abs(p[:,2])-.5)<1e-6 and maximum(np.minimum(radius,abs(radius-1)))<1e-6
                and 3.08 < volume < 3.15, 'non-cylindrical rod')
    # No edit or weld operator. Canonicalize coordinates in a separate NumPy array.
    unique,idx,inv = np.unique(p.round(TOL['weld_decimals']),axis=0,
                               return_index=True,return_inverse=True)
    inv = inv.reshape(-1)
    welded = inv[tri]
    seam_gap = maximum(p-p[idx][inv])
    raw = edge_stats(source_tri)
    imported = edge_stats(tri)
    merged = edge_stats(welded)
    chi = len(unique)-merged['edges']+len(welded)
    require(merged['boundary']==merged['overfull']==merged['repeated_direction']==0
            and seam_gap<1e-7 and chi==2 and connected(welded), 'open, folded, or disconnected shape')
    require(len(np.unique(np.sort(welded,axis=1),axis=0))==len(welded), 'coincident triangles')
    SHAPES[key] = dict(shape=shape, triangles=len(tri), source_vertices=len(source_pos),
                       source_unused_vertices=len(source_pos)-len(np.unique(source_tri)),
                       source_index_edges=raw, imported_vertices=len(p), imported_index_edges=imported,
                       geometric_vertices=len(unique), geometric_edges=merged, geometric_euler=chi,
                       seam_max_component=seam_gap, min_face_area=float(twice_area.min()/2),
                       local_signed_volume=volume, rank=3, min_normal_dot_face=min_dot,
                       max_import_normal_component_error=normal_error,
                       max_import_normal_degrees=angular_error)
    return key


def linear(hex_rgb):
    x = np.array(list(bytes.fromhex(hex_rgb[1:])), dtype=float)/255
    return np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4)


def material(mesh, model, primitive, doc):
    require(len(mesh.materials)==1, 'material slots')
    mat = mesh.materials[0]
    info = doc['materials'][primitive['material']]
    pbr = info['pbrMetallicRoughness']
    name = info['name'].lower()
    require(mat.name.lower()==name and len(name)==7 and name.startswith('#'), 'material/shape mismatch')
    require(mat.use_nodes and info.get('alphaMode','OPAQUE')=='OPAQUE', 'non-opaque material')
    nodes = mat.node_tree.nodes
    bsdf, = (n for n in nodes if n.type=='BSDF_PRINCIPLED')
    output, = (n for n in nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output)
    require(len(nodes)==2 and output.inputs['Surface'].links[0].from_node == bsdf and
            not any(s.is_linked for s in bsdf.inputs), 'texture or non-PBR shader')
    rgba = np.array(bsdf.inputs['Base Color'].default_value)
    rough = float(bsdf.inputs['Roughness'].default_value)
    metal = float(bsdf.inputs['Metallic'].default_value)
    err = max(maximum(rgba-pbr['baseColorFactor']),maximum(rgba[:3]-linear(name)),
              abs(metal-pbr['metallicFactor']),abs(rough-pbr['roughnessFactor']))
    require(err<TOL['linear_color'] and 0<=metal<=1 and 0<=rough<=1 and rgba[3]==1
            and bsdf.inputs['Alpha'].default_value==1,'PBR/color discrepancy')
    facts = dict(linear_rgba=rgba.tolist(), metallic=metal, roughness=rough, max_error=err)
    require(MATERIALS.setdefault(name,facts)==facts,'material definitions disagree')
    return name


def gltf_matrix(node):
    """Independent glTF TRS to Blender-space transform (column vectors)."""
    x,y,z,w = node.get('rotation',[0.,0.,0.,1.])
    t = node.get('translation',[0.,0.,0.])
    s = node.get('scale',[1.,1.,1.])
    require('matrix' not in node and abs(x*x+y*y+z*z+w*w-1)<1e-8 and np.min(s)>0,
            'invalid rotation or non-positive scale')
    rot = np.eye(3)+2*np.array([[-y*y-z*z,x*y-w*z,x*z+w*y],
                               [x*y+w*z,-x*x-z*z,y*z-w*x],
                               [x*z-w*y,y*z+w*x,-x*x-y*y]])
    m = np.eye(4)
    m[:3,:3] = BASIS @ (rot * np.array(s)) @ BASIS.T
    m[:3,3] = BASIS @ t
    require(np.isfinite(m).all(), 'nonfinite input transform')
    return m



def check_guides(aux, model, atoms, edges, labels):
    """Exclude visual guides from the chemical graph; verify their geometry separately."""
    aromatic = {p for p,t in labels.items() if t=='芳香环连接'}
    # Some records (e.g. benzenesulfonic acid) encode every edge simply as
    # "connection", describing the circle in the guide instead. Require an actual
    # carbon six-cycle for any such annotation, not just a guide keyword.
    graph = defaultdict(set)
    for (i,j),t in labels.items():
        if t=='芳香环连接' or (t=='连接' and '环内圆' in model.get('guide','') and
                           model['positions'][i][0]==model['positions'][j][0]=='C'):
            graph[i].add(j)
            graph[j].add(i)
    cycles = set()
    def visit(path):
        if len(path)==6:
            if path[0] in graph[path[-1]]:
                cycles.add(frozenset(path))
            return
        for neighbor in graph[path[-1]]:
            if neighbor not in path and neighbor>path[0]:
                visit(path+[neighbor])
    for atom in graph:
        visit([atom])
    rings = aux.get('aromatic', [])
    require(len(rings)==60*len(cycles), 'aromatic guide count')
    mapped = set()
    for r in np.asarray(rings).reshape(-1,60,2,3):
        # Each 60-segment circle must close and be centered inside six aromatic sites.
        center = r.mean(axis=(0,1))
        nearest = set(np.argsort(np.linalg.norm(atoms-center,axis=1))[:6].tolist())
        off = r.reshape(-1,3)-center
        require(maximum(np.roll(r[:,0],-1,axis=0)-r[:,1])<TOL['world']
                and np.linalg.svd(off, compute_uv=False)[-1]<TOL['world']
                and np.ptp(np.linalg.norm(off,axis=1))<TOL['world']
                and maximum(atoms[sorted(nearest)].mean(0)-center)<TOL['world'],
                'broken/non-planar/misplaced aromatic circle')
        require(frozenset(nearest) in cycles, 'circle not centered on a six-cycle')
        cycles.remove(frozenset(nearest))
        bonds = {p for p in labels if set(p)<=nearest}
        require(len(bonds)==6 and all(v==2 for v in Counter(i for p in bonds for i in p).values()),
                'aromatic ring does not trace an aromatic six-cycle')
        mapped.update(bonds)
    require(not cycles and aromatic <= mapped, 'unmatched aromatic edges')

    frame = aux.get('unit_cell', [])
    if model.get('unit')=='晶格常数 a = 1' and model['id']!='ice-Ih':
        require(len(frame)==12, 'missing unit cell')
    if frame:
        require(len(frame)==12, 'unit cell edge count')
        points = np.array(frame)
        corner, ids = [], []
        for x in points.reshape(-1,3):
            k = next((i for i,p in enumerate(corner) if maximum(p-x)<TOL['world']),len(corner))
            if k==len(corner):
                corner.append(x)
            ids.append(k)
        cell_edges = {tuple(sorted(p)) for p in zip(ids[::2],ids[1::2])}
        require(len(corner)==8 and len(cell_edges)==12 and set(Counter(ids).values())=={3},
                'unit cell connectivity')
        lengths = np.array(model['cell']['lengths'])
        targets = np.repeat(np.sort(lengths/lengths[0]),4)
        actual = np.sort(np.linalg.norm(points[:,0]-points[:,1],axis=1))
        require(maximum(actual-targets)<TOL['world'], 'unit cell side lengths')
        # The same lattice can be drawn from acute or obtuse opposite corners.
        cosines = np.sort(abs(np.cos(np.deg2rad(model['cell']['angles']))))
        for i,p in enumerate(corner):
            v = [corner[b if a==i else a]-p for a,b in cell_edges if i in (a,b)]
            axes = np.array(v)/np.linalg.norm(v,axis=1)[:,None]
            actual = np.sort(abs((axes@axes.T)[np.triu_indices(3,1)]))
            require(maximum(cosines-actual)<TOL['world'], 'unit cell interaxial angles')

    dashed = aux.get('ice_h_bond', [])
    require(len(dashed)==(24 if model['id']=='ice-Ih' else 0), 'unexpected ice guide count')
    ice_pairs = set()
    for segments in np.asarray(dashed).reshape(-1,4,2,3):
        center = segments.mean(axis=(0,1))
        pair = tuple(sorted(np.argsort(np.linalg.norm(atoms-center,axis=1))[:2].tolist()))
        require(pair not in edges and pair not in ice_pairs and
                {model['positions'][i][0] for i in pair}=={'O','H'}, 'ice guide in covalent graph')
        ice_pairs.add(pair)
        x,y = atoms[list(pair)]
        v = y-x
        w = segments.reshape(-1,3)-x
        q = w@v/(v@v)
        require(q.min()>0 and q.max()<1 and maximum(w-q[:,None]*v)<TOL['world'], 'ice guide alignment')
    return {k:len(v) for k,v in aux.items()}


def distances(xyz):
    return np.linalg.norm(xyz[:,None,:]-xyz[None,:,:],axis=2)


def angle(xyz,i,j,k):
    u,v = xyz[i]-xyz[j],xyz[k]-xyz[j]
    return degrees(acos(max(-1.,min(1.,float((u@v)/(np.linalg.norm(u)*np.linalg.norm(v)))))))


def chemistry(model, atoms, radii, rods, aux, root_rotation):
    original = np.array([p[1:] for p in model['positions']],dtype=float)
    n_atoms = len(atoms)
    source = original-original.mean(0)
    target = atoms-atoms.mean(0)
    # Independent proper rigid fit. Correct the last singular axis to reject reflections.
    u,_,vt = np.linalg.svd(source.T@target)
    u[:,-1] *= np.sign(np.linalg.det(u@vt))
    rotation = u@vt
    residuals = np.linalg.norm(source@rotation-target,axis=1)
    source_d, target_d = distances(original),distances(atoms)
    pair_delta = maximum(source_d-target_d)
    require(abs(np.linalg.det(rotation)-1)<1e-9 and residuals.max()<TOL['world']
            and maximum(source@BASIS.T@root_rotation.T-target)<TOL['world']
            and pair_delta<TOL['world'] and np.min(target_d[np.triu_indices(n_atoms,1)])>1e-5,
            'non-rigid, reflected or collapsed atom set')
    pairs = model.get('bonds',model.get('links'))
    expected, labels = {}, {}
    pm_errors, deg_errors = [0.],[0.]
    for i,j,t,*value in pairs:
        key = tuple(sorted((i-1,j-1)))
        require(key not in expected and 0<=key[0]<key[1]<n_atoms, 'invalid source link')
        expected[key] = t if t in (1,2,3) else 1
        labels[key] = t
        if value:
            require(abs(100*source_d[key]-value[0])<TOL['source_pm'], 'source length table')
            pm_errors.append(abs(float(100*target_d[key]-value[0])))
    for i,j,k,value in model.get('angles',[]):
        indices = i-1,j-1,k-1
        require(tuple(sorted(indices[:2])) in expected and tuple(sorted(indices[1:])) in expected,
                'source angle references nonexistent bond')
        require(abs(angle(original,*indices)-value)<TOL['source_degrees'], 'source angle table')
        deg_errors.append(abs(angle(atoms,*indices)-value))
    require(max(pm_errors)<TOL['blender_pm'] and max(deg_errors)<TOL['blender_degrees'],
            f'length/angle errors {max(pm_errors)} pm, {max(deg_errors)} degrees')
    # Recover rod endpoints from imported world matrices; no use of segment names or input edge order.
    ends = np.stack([p for p,_ in rods])
    near = np.linalg.norm(ends[:,:,None,:]-atoms[None,None,:,:],axis=3)
    nearest = near.argmin(axis=2)
    distances_to_spheres = near.min(axis=2)
    require((distances_to_spheres+np.array([r for _,r in rods])[:,None] < radii[nearest]).all(),
            'a rod end is outside its atom sphere')
    measured = defaultdict(list)
    for endpoints,(a,b) in zip(ends,nearest.tolist()):
        if a>b:
            a,b = b,a
            endpoints = endpoints[::-1,:]
        measured[a,b].append(endpoints)
    require({k:len(v) for k,v in measured.items()}==expected, 'connectivity or bond multiplicity discrepancy')
    endpoint_errors = []
    for key, items in measured.items():
        points = np.array(items)
        ends = atoms[list(key)]
        axis = ends[1]-ends[0]
        offsets = points-ends
        # Parallel, symmetric double/triple rods; mean endpoints meet the two nuclei.
        err = max(maximum(offsets.mean(axis=0)), maximum(offsets[:,0]-offsets[:,1]),
                  maximum(offsets@axis/np.linalg.norm(axis)))
        if len(points)>1:
            centers = points.mean(1)
            require(np.min(distances(centers)[np.triu_indices(len(centers),1)])>TOL['world'],
                    'duplicate multi-bond rods')
        require(err<TOL['world'],f'rod endpoint error {key}: {err}')
        endpoint_errors.append(err)
    return dict(atoms=n_atoms, center_rank=int(np.linalg.matrix_rank(source,tol=1e-7)),
                all_pair_distances=n_atoms*(n_atoms-1)//2, rigid_fit_rms=float(np.sqrt(np.mean(residuals**2))),
                max_rigid_fit=float(residuals.max()), max_distance_error=pair_delta,
                connections=len(expected), connection_rods=len(rods),
                link_types=dict(Counter(str(t) for t in labels.values())),
                max_rod_component_error=max(endpoint_errors), guides=check_guides(aux,model,atoms,expected,labels),
                lengths_pm=len(pm_errors)-1, angles_deg=len(deg_errors)-1,
                max_length_table_error_pm=max(pm_errors), max_angle_table_error_deg=max(deg_errors))



def audit_item(row, asset, model, doc, binary):
    extras = doc['asset']['extras']
    require(all(extras.get(k)==v for k,v in {
        'label':model['name'], 'formula':model['formula'], 'source':model['source'],
        'url':model.get('url'), 'textbook':asset['source']}.items()), 'source metadata mismatch')
    objects = {o.name:o for o in bpy.context.scene.objects}
    require(len(objects)==len(doc['nodes']) and len(bpy.data.meshes)==len(doc['meshes'])
            and len(bpy.data.materials)==len(doc['materials']), 'scene inventory disagrees with GLB')
    root_info = doc['nodes'][0]
    root = objects[root_info['name']]
    world = np.array(root.matrix_world)
    max_transform = maximum(world-gltf_matrix(root_info))
    require(root.type=='EMPTY' and root.parent is None and not root.hide_render and
            maximum(world[:3,:3].T@world[:3,:3]-np.eye(3))<TOL['transform']
            and np.linalg.det(world[:3,:3])>0, 'root must be a proper rigid transformation')
    entries = {}
    for idx, desc in enumerate(doc['meshes']):
        mesh = bpy.data.meshes[desc['name']]
        primitive = desc['primitives'][0]
        shape = desc['name'].split('#')[0]
        require(shape in ('sphere','rod'),'unexpected primitive')
        h = geometry(mesh,primitive,doc,binary,shape)
        col = material(mesh,model,primitive,doc)
        require(desc['name'].lower()==shape+col, 'mesh/material color mismatch')
        entries[idx] = (mesh,shape,h,col)

    atom_names = {f'{a[0]} {i+1}':i for i,a in enumerate(model['positions'])}
    atoms, radii = np.full((len(atom_names),3),np.nan), np.full(len(atom_names),np.nan)
    rods,aux = [],defaultdict(list)
    triangles = 0
    min_volume = float('inf')
    expected_root = gltf_matrix(root_info)
    for node in doc['nodes'][1:]:
        obj = objects[node['name']]
        mesh,shape,h,col = entries[node['mesh']]
        require(obj.data==mesh and obj.type=='MESH' and obj.parent==root and
                not obj.hide_render and not obj.hide_viewport and obj.visible_get() and
                len(obj.modifiers)==0 and obj.active_material==mesh.materials[0],'mislinked or hidden mesh')
        w = np.array(obj.matrix_world)
        local = gltf_matrix(node)
        max_transform = max(max_transform,maximum(w-expected_root@local),
                            maximum(np.array(obj.matrix_local)-local))
        basis = w[:3,:3]
        scales = np.linalg.norm(basis,axis=0)
        det = float(np.linalg.det(basis))
        require(np.isfinite(w).all() and det>0 and maximum((basis/scales).T@(basis/scales)-np.eye(3))
                < TOL['transform'], 'singular/reflected/skewed world transform')
        min_volume = min(min_volume,det*SHAPES[h]['local_signed_volume'])
        triangles += SHAPES[h]['triangles']
        if shape=='sphere':
            i = atom_names[obj.name]
            label = model['positions'][i][0]
            require(col==model['legend'][label][1].lower() and np.ptp(scales)<TOL['world'],
                    'element color or spherical scale')
            atoms[i],radii[i] = w[:3,3],float(scales.mean())
        else:
            require(abs(scales[0]-scales[1])<TOL['world'], 'elliptical rod')
            # Cylinder cap centers in Blender space are z = +/- 1/2, verified by geometry().
            ends = w[:3,3]+np.array([[-.5],[.5]])*basis[:,2]
            if col in GUIDES:
                aux[GUIDES[col]].append(ends)
            else:
                require(col==('#abb9c9' if asset['kind']=='mol' else '#97a9b8'), 'unclassified rod')
                rods.append((ends,float(scales[0])))
    require(np.isfinite(atoms).all() and np.isfinite(radii).all() and max_transform<TOL['transform'],
            f'atom count or TRS discrepancy: {max_transform}')
    return dict(name=model['name'], formula=model['formula'], model=model['model'],
                unit=model.get('unit','Å'), meshes=len(entries), mesh_objects=len(objects)-1,
                material_names=sorted({v[3] for v in entries.values()}),
                shape_hashes=sorted({v[2] for v in entries.values()}), triangles_instanced=triangles,
                smallest_instance_signed_volume=min_volume, max_transform_error=max_transform,
                **chemistry(model, atoms, radii, rods, aux, world[:3,:3]))


def summarize(records):
    rows = [r for r in records if r['status']=='pass']
    results = dict(files=len(records), passed=len(rows), failed=len(records)-len(rows),
                   bytes=sum(r['bytes'] for r in records))
    if not rows:
        return results
    for k in ('meshes','mesh_objects','triangles_instanced','atoms','all_pair_distances','connections',
              'connection_rods','lengths_pm','angles_deg'):
        results[k] = sum(r[k] for r in rows)
    for k in ('max_transform_error','max_rigid_fit','max_distance_error','max_rod_component_error',
              'max_length_table_error_pm','max_angle_table_error_deg'):
        results[k] = max(r[k] for r in rows)
    results['smallest_instance_signed_volume'] = min(r['smallest_instance_signed_volume'] for r in rows)
    for k in ('link_types','guides'):
        totals = Counter()
        for r in rows:
            totals.update(r[k])
        results[k] = dict(totals)
    results['center_ranks'] = dict(Counter(str(r['center_rank']) for r in rows))
    return results


def main():
    data, deck, out = arguments()
    tasks, assets, models, meta = inventory(data,deck)
    require(addon_utils.check('io_scene_gltf2')[1] and bpy.ops.import_scene.gltf.get_rna_type().identifier
            == 'IMPORT_SCENE_OT_gltf', 'missing built-in glTF importer')
    bpy.ops.wm.read_factory_settings(use_empty=True)
    report = dict(blender=bpy.app.version_string, importer='io_scene_gltf2',
                  importer_version='.'.join(map(str,io_scene_gltf2.bl_info['version'])),
                  python=sys.version.split()[0], numpy=np.__version__,
                  threads=bpy.context.scene.render.threads, import_shading='NORMALS', merge_vertices=False,
                  tolerance=TOL, inventory=meta, shapes=SHAPES, colors=MATERIALS, records=[])
    records = report['records']
    print('AUDIT: starting',len(tasks),'individual Blender imports',flush=True)
    failures = 0
    for i,row in enumerate(tasks,1):
        try:
            doc, binary = import_glb(row,data,deck)
            result = audit_item(row,assets[row['id']],models[row['id']],doc,binary)
            records.append(dict(**row,status='pass',**result))
        except Exception as exc:
            failures += 1
            records.append(dict(**row,status='fail',error=f'{type(exc).__name__}: {exc}'))
            print('AUDIT: failure',row['file'],row['id'],str(exc),flush=True)
            if failures<=3:
                traceback.print_exc()
        if i%25==0 or i==len(tasks):
            print(f'AUDIT: {i}/{len(tasks)} imported and checked, {failures} failures',flush=True)
    require(inventory(data,deck)[0::3]==(tasks,meta),'input data changed before completing validation')
    for key in ('library','pptx'):
        report[key] = summarize([r for r in records if r['origin']==key])
    report['passed'] = not failures
    write_json(out/'audit.json',report)
    print('AUDIT:',json.dumps(report['library']),json.dumps(report['pptx']),flush=True)
    require(not failures, f'{failures} failed imports or geometric checks')


if __name__=='__main__':
    main()

