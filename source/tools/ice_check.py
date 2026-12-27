"""Recompute ice Ih geometry from public neutron data. Run after build.sh.
The two drawings are finite fragments, not independent gas molecules or a
measurement of proton ordering.  Requires Python >=3.10, Node and esbuild.
"""
from collections import Counter
from itertools import combinations
import sys, math, json, subprocess, tempfile, struct
from pathlib import Path

def read(p):
    return json.loads(Path(p).read_bytes())

def sub(a,b):
    return [x-y for x,y in zip(a,b,strict=True)]

def angle(x,y,z):
    v,w=sub(x,y),sub(z,y)
    d=math.hypot(*v)*math.hypot(*w)
    assert d>0 and math.isfinite(d)
    dot=sum(a*b for a,b in zip(v,w))/d
    return math.degrees(math.acos(max(-1,min(1,dot))))

def check(fragment,ref,count):
    a,b,c=ref['lattice_angstrom']
    def metric(p):
        u,v,w=p
        return [a*(u-v/2),b*math.sqrt(3)*v/2,c*w]
    possible=ref['candidate_directions']
    assert len(possible)==16
    assert fragment['cell']['lengths']==[a,b,c] and fragment['cell']['angles']==[90,90,120]
    assert fragment['cell']['number']==ref['SG']==194
    xyz=[[a*x for x in row[1:]] for row in fragment['atoms']]
    assert [x[0] for x in fragment['atoms']]==['O','H','H']*count
    assert all(math.isfinite(x) for row in xyz for x in row)
    assert min(math.dist(*pair)for pair in combinations(xyz,2))>.96
    oxygen=range(0,3*count,3)
    assert fragment['bonds']==[[o,o+j,1] for o in oxygen for j in (1,2)]
    assigned={}
    for o in oxygen:
        for h in (o+1,o+2):
            # Match a CIF symmetry-related site and the SAME cell translation
            # for the donor and hydrogen, including donors on the boundary.
            def residual(edge):
                cx,cy,cz=sub(xyz[o],metric(edge['O_frac']))
                v=cy/(b*math.sqrt(3)/2)
                shift=metric((round(cx/a+v/2),round(v),round(cz/c)))
                return max(math.dist(sub(xyz[i],shift),metric(edge[k]))
                           for i,k in [(o,'O_frac'),(h,'candidate_H_frac')])
            edge=min(possible,key=residual)
            assert residual(edge)<1e-6,(o,h,residual(edge))
            assigned[h]=edge
        assert 109.16<angle(xyz[o+1],xyz[o],xyz[o+2])<109.78
    neighbors={tuple(sorted((o,p))) for o,p in combinations(oxygen,2) if math.dist(xyz[o],xyz[p])<3}
    hbonds=fragment['hydrogenBonds']
    incoming,outgoing=Counter(),Counter()
    assert len(set(h for h,p in hbonds))==len(hbonds)==len(neighbors)==count
    for h,p in hbonds:
        o=h-h%3
        neighbors.remove(tuple(sorted((o,p))))
        e=assigned[h]
        assert abs(math.dist(xyz[o],xyz[p])-e['OO_A'])<1e-6
        assert abs(angle(xyz[o],xyz[h],xyz[p])-e['OHO_deg'])<1e-4
        incoming[p]+=1
        outgoing[o]+=1
    assert not neighbors
    if count==18:
        assert all(incoming[o]==outgoing[o]==2 for o in range(0,18,3))
    # Alternately above and below the mean ring plane.
    z=[xyz[o][2]-c/2 for o in range(0,18,3)]
    assert all(.449<abs(q)<.450 and q*z[i-1]<0 for i,q in enumerate(z))
    print('ice-Ih',count,'waters',len(assigned),'O-H',len(hbonds),'O-H···O')

def glb_check(m):
    d=Path('dist/data')
    meta=read(d/'models.json')['lab/solid/ice-Ih']
    assert m['atoms']==meta['positions']
    assert [[u+1,v+1,t]for u,v,t in m['bonds']]==meta['links']
    assert [[h+1,o+1]for h,o in m['hydrogenBonds']]==meta['hydrogenBonds']
    q=next(a['key']for a in read(d/'library.json')['assets']if a['id']=='lab/solid/ice-Ih')
    raw=(d/'media'/(q+'.glb')).read_bytes()
    doc=json.loads(raw[20:20+struct.unpack_from('<I',raw,12)[0]])
    nodes=doc['nodes'][1:]
    assert len(nodes)==18+12+24
    def pos(i):
        return sub(m['atoms'][i][1:],m['center'])
    for i,n in enumerate(nodes[:18]):
        assert math.dist(pos(i),n['translation'])<1e-7
    n=30
    for h,o in m['hydrogenBonds']:
        for j in range(4):
            part=nodes[n];n+=1
            k=doc['meshes'][part['mesh']]['primitives'][0]['material']
            assert doc['materials'][k]['name']=='#139889'
            p,q=pos(h),pos(o)
            r=.195+j*.136+.076/2
            center=[x+r*(y-x) for x,y in zip(p,q)]
            assert math.dist(center,part['translation'])<1e-7
            assert abs(part['scale'][1]-math.dist(p,q)*.076)<1e-7
            x,y,z,w=part['rotation']
            axis=[2*(x*y-z*w),1-2*(x*x+z*z),2*(y*z+x*w)]
            assert math.dist(axis,[v/math.dist(p,q)for v in sub(q,p)])<1e-7
    print('models.json / GLB positions, covalent links, 6 × 4 dashed segments OK')

if __name__=='__main__':
    assert __debug__, 'run without -O'
    subprocess.run([sys.executable,'tools/ice-data/check_ih.py'],stdout=subprocess.DEVNULL,check=True)
    data=read('tools/ice-data/derived-geometry.json')
    with tempfile.TemporaryDirectory() as tmp:
        js=str(Path(tmp)/'ice.cjs')
        subprocess.run(['node_modules/.bin/esbuild','src/ice.js','--bundle','--platform=node','--outfile='+js],check=True)
        code='const {iceModel:f}=require(process.argv[1]);console.log(JSON.stringify([f(),f({repeat:2}),f({links:false})]))'
        ring,shell,hidden=json.loads(subprocess.check_output(['node','-e',code,js]))
    check(ring,data,6)
    check(shell,data,18)
    assert hidden['atoms']==ring['atoms'] and not hidden['hydrogenBonds']
    glb_check(ring)
