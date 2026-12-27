"""Rebuild the local-environment models directly from the bundled COD records.

Python 3.11+, gemmi, numpy. Run from the project root with --write to
regenerate src/localSites.json. By default compare without changing files.
Use the symops in each CIF, including its original origin and setting.
The basis is a Cartesian orthogonalization, never an axis-wise display fit.
"""
import json,itertools,hashlib,math,sys
from pathlib import Path
import gemmi
import numpy as np
data=Path('tools/site-data')
# Cod, centre label, reference for each material. Ion charges are formal
# group charges assigned from chemistry, not refined atomic charges.
specs=[
 ('quartz',9011493,'Si',4,'SiO2',0),
 ('SO4-ion',8107510,'S1',4,'SO4',-2),
 ('PO4-ion',9011924,'P',4,'PO4',-3),
 ('ClO4-ion',9011079,'Cl',4,'ClO4',-1),
 ('SO3-ion',2022090,'S1',3,'SO3',-2),
 ('ClO3-ion',3000228,'Cl',3,'ClO3',-1),
 ('CO3-ion',9000965,'C',3,'CO3',-2),
 ('NO3-ion',9007554,'N',3,'NO3',-1),
]
def basis(lengths,angles):
    a,b,c=lengths
    al,be,ga=np.deg2rad(angles)
    x=np.cos(be);y=(np.cos(al)-x*np.cos(ga))/np.sin(ga)
    return np.array([[a,0.,0.],[b*np.cos(ga),b*np.sin(ga),0.],[c*x,c*y,c*np.sqrt(1-x*x-y*y)]])
def sites(key,cod,label,count,formula,charge):
    file=data/f'{cod}.cif'
    block=gemmi.cif.read_file(str(file)).sole_block()
    assert block.name==str(cod)
    s=gemmi.make_small_structure_from_block(block)
    center=next(v for v in s.sites if v.label==label)
    element=center.element.name
    assert center.occ==1 and formula.startswith(element)
    lens,ang=s.cell.parameters[:3],s.cell.parameters[3:]
    B=basis(lens,ang)
    assert np.max(abs(B-np.array(s.cell.orth.mat.tolist()).T))<1e-9
    assert np.linalg.det(B)>0
    cf=np.array(center.fract.tolist())
    # 5x5x5 translated neighbours. Deduplicate special positions, not atoms
    # of different species. Each entry keeps a witness in fractional space.
    def cloud(symbol):
        found={}
        for v in s.sites:
            if v.element.name!=symbol:continue
            assert v.occ==1
            for operation in s.symops:
                frac=gemmi.Op(operation).apply_to_xyz(v.fract.tolist())
                base=np.array(frac)-cf
                base-=np.rint(base)
                for delta in itertools.product(range(-2,3),repeat=3):
                    q=base+delta
                    r=q@B
                    if np.linalg.norm(r)<8:
                        key=tuple(np.rint(r*1e7).astype(int))
                        found.setdefault(key,r)
        return np.array(list(found.values()))
    oxygen=cloud('O')
    def nearest(points,origin,n):
        d=np.linalg.norm(points-origin,axis=1)
        ids=sorted(range(len(points)),key=lambda i:(round(d[i],8),*np.round(points[i],8)))
        assert d[ids[n]]>2.35
        assert all(1.1<d[i]<1.7 for i in ids[:n]),(key,d[ids[:n]])
        return points[ids[:n]]
    X=np.zeros(3)
    first=nearest(oxygen,X,count)
    d=np.linalg.norm(first,axis=1)
    uv=first/d[:,None]
    angles=[math.degrees(math.acos(float(np.clip(a@b,-1,1))))for a,b in itertools.combinations(uv,2)]
    result=[[element,X]]+[['O',p]for p in first]
    edges=[[0,i]for i in range(1,count+1)]
    if not charge:
        si=cloud('Si')
        outer=[]
        for i,o in enumerate(first,1):
            pair=nearest(si,o,2)
            x=next(z for z in pair if np.linalg.norm(z)>1)
            vi=len(result)
            result.append(['Si',x]);edges.append([vi,i])
            for extra in nearest(oxygen,x,4):
                if np.linalg.norm(extra-o)>1e-5:outer.append((vi,extra))
        for vi,extra in outer:
            edges.append([vi,len(result)])
            result.append(['O',extra])
        assert len(result)==21 and len(edges)==20
        for i,j in edges:assert 1.6054<np.linalg.norm(result[i][1]-result[j][1])<1.6134
        assert all(np.linalg.norm(a[1]-b[1])>1.60 for a,b in itertools.combinations(result,2))
        assert all(sum(i in e for e in edges)==4 for i in [0,5,6,7,8])
        assert all(sum(i in e for e in edges)==2 for i in [1,2,3,4])
    else:
        assert formula==element+'O'+str(count)
        assert {'NO3':-1,'CO3':-2,'PO4':-3,'SO4':-2,'ClO4':-1,'ClO3':-1,'SO3':-2}[formula]==charge
        if count==4:
            assert min(angles)>106 and max(angles)<114
            weights=np.linalg.solve(np.vstack([first.T,np.ones(4)]),np.array([0,0,0,1]))
            assert min(weights)>.22
        else:
            normal=np.cross(first[1]-first[0],first[2]-first[0])
            height=abs(normal@first[0])/np.linalg.norm(normal)
            if formula in ('NO3','CO3'):assert height<1e-7 and max(abs(x-120)for x in angles)<.01
            else:assert .45<height<.65 and 104<min(angles)<=max(angles)<108
    for e in edges:e.append(1)
    atoms=[[symbol,*[round(float(v),10)if abs(v)>1e-9 else 0 for v in r]]for symbol,r in result]
    print('%-12s COD %d  r %.6f–%.6f Å  angle %.4f–%.4f°  %d centres'%
          (key,cod,min(d),max(d),min(angles),max(angles),len(atoms)))
    sg=block.find_value('_space_group_IT_number')or block.find_value('_symmetry_Int_Tables_number')
    return dict(id=key,cod=cod,a=lens[0],formula=formula,charge=charge,positions=atoms,edges=edges,
                rawSHA256=hashlib.sha256(file.read_bytes()).hexdigest(),
                centerLabel=label,cell=dict(lengths=list(lens),angles=list(ang),lengthUnit='Å',angleUnit='°',
                spaceGroup=s.spacegroup_hm,number=int(sg)if sg else gemmi.find_spacegroup_by_name(s.spacegroup_hm).number))
if __name__=='__main__':
    models=[sites(*s)for s in specs]
    path=Path('src/localSites.json')
    if '--write'in sys.argv:path.write_text(json.dumps(models,indent=1,ensure_ascii=False)+'\n')
    assert json.loads(path.read_bytes())==models
