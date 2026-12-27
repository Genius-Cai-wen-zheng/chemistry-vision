"""Check the public COD 9015208 coordinates, without running any CIF text.
This is a read-only geometry calculation. It never generates a local proton
configuration, optimizes coordinates or modifies the downloaded CIF files.
"""
from fractions import Fraction as F
from itertools import product,combinations
from math import acos,degrees,sqrt
from pathlib import Path
import json,re
from collections import Counter
base=Path(__file__).resolve().parent
raw=(base/'9015208.cif').read_text()
mirror=(base/'9015208-mirror.cif').read_text()
assert raw[raw.index('data_9015208'):]==mirror[mirror.index('data_9015208'):]
def field(key):
 return re.search('^'+key+r'\s+(.+)$',raw,re.M).group(1).strip().strip("'")
assert field('_space_group_IT_number')=='194'
assert field('_chemical_formula_sum')=='H2 O'
assert 'T = 100 K' in raw
a,b,c=[float(field('_cell_length_'+k))for k in 'abc']
assert a==b
assert [float(field('_cell_angle_'+k))for k in ['alpha','beta','gamma']]==[90,90,120]
ops=raw.split('_space_group_symop_operation_xyz\n')[1].split('loop_')[0].strip().splitlines()
assert len(ops)==24
def expression(exp,p):
 tokens=re.findall(r'[+-]?(?:1/2|x|y|z)',exp)
 assert ''.join(tokens)==exp
 values={**dict(zip('xyz',p)),'1/2':F(1,2)}
 return sum((-1 if t[0]=='-' else 1)*values[t.lstrip('+-')] for t in tokens)%1
def symmetry(p):
 return sorted(set(tuple(expression(f,p)for f in op.split(','))for op in ops))
rows=raw.split('_atom_site_occupancy\n')[1].split('loop_')[0].strip().splitlines()
sites={};occ={}
for row in rows:
 label,x,y,z,w=row.split()
 sites[label]=tuple(map(F,[x,y,z]))
 occ[label]=F(w)
# The two 4f sites have x=1/3 and y=2/3. In the basal plane, u²+v²−uv is
# the fractional metric. The closest point on the 12k line y=2x therefore
# has x=observed_y / 2. This tiny projection resolves a printed rounding
# mismatch. Raw observations and the projection are both reported below.
projected={
 'O': (F(1,3),F(2,3),sites['O'][2]),
 'H1':(F(1,3),F(2,3),sites['H1'][2]),
 'H2':(sites['H2'][1]/2,*sites['H2'][1:]),
}
def minus(p,q):return tuple(float(x)-float(y)for x,y in zip(p,q))
def shift(p,v):return tuple(x+y for x,y in zip(p,v))
def xyz(p):return (a*(p[0]-p[1]/2),a*sqrt(3)*p[1]/2,c*p[2])
def dot(p,q):return sum(x*y for x,y in zip(p,q))
def size(p):return sqrt(dot(p,p))
def length(p,q):return size(xyz(minus(p,q)))
def angle(a,m,b):
 v=xyz(minus(a,m));w=xyz(minus(b,m))
 return degrees(acos(max(-1,min(1,dot(v,w)/size(v)/size(w)))))
def coords(p):return [round(float(x),9) for x in p]
def nums(values,n=7):return [round(float(d),n)for d in values]
points={k:symmetry(p)for k,p in projected.items()}
assert list(map(len,points.values()))==[4,4,12]
assert sum(occ[k]*len(points[k])for k in ['H1','H2'])==8
assert int(field('_cell_formula_units_Z'))==len(points['O'])==4
def images(elements):
 for k in elements:
  for i,p in enumerate(points[k]):
   for v in product([-1,0,1],repeat=3): yield k,i,v,shift(p,v)
def closest(p,cloud):
 return sorted((length(q,p),k,i,s,q)for k,i,s,q in cloud if length(q,p)>1e-7)
ox=list(images(['O']))
hydrogen=list(images(['H1','H2']))
edges=[]; shell=[]; ooAngles=[];ohAngles=[]
for i,p in enumerate(points['O']):
 nearest=closest(p,ox)
 dists=[d for d,_,_,_,_ in nearest[:5]]
 assert dists[3]<2.80 and dists[4]>4.3
 shell.append(nums(dists))
 ooAngles.extend(angle(m[-1],p,n[-1])for m,n in combinations(nearest[:4],2))
 closeH=closest(p,hydrogen)[:4]
 assert all(.95<m[0]<1.02 for m in closeH)
 assert Counter(m[1]for m in closeH)=={'H1':1,'H2':3}
 ohAngles.extend(angle(m[-1],p,n[-1])for m,n in combinations(closeH,2))
 for d,k,j,s,q in nearest[:4]:
  # Each O···O segment should have precisely two alternative proton sites,
  # an H attached at either end. Only one can be used at a time.
  near=[u for u in closeH if length(u[-1],q)<1.90]
  far=[u for u in closest(q,hydrogen)[:4] if length(u[-1],p)<1.90]
  assert len(near)==len(far)==1
  h=near[0][-1];other=far[0][-1]
  edges.append(dict(donor_O=i,acceptor_O=j,acceptor_shift=list(s),type=near[0][1],
    O_frac=coords(p),other_O_frac=coords(q),candidate_H_frac=coords(h),
    reverse_H_frac=coords(other),OO_A=round(d,8),OH_A=round(length(p,h),8),
    H_acceptor_A=round(length(h,q),8),OHO_deg=round(angle(p,h,q),7),
    H_site_separation_A=round(length(h,other),8)))
assert len(edges)==16
for e in edges:
 i,j,s=e['donor_O'],e['acceptor_O'],e['acceptor_shift']
 back=[g for g in edges if g['donor_O']==j and g['acceptor_O']==i and g['acceptor_shift']==[-t for t in s]]
 assert len(back)==1
 assert length(back[0]['candidate_H_frac'],minus(e['reverse_H_frac'],s))<1e-7
volume=a*a*c*sqrt(3)/2
summary=dict(
 source='https://crystallography.net/cod/9015208.cif',doi='10.1063/1.1765099',
 COD='9015208',temperature_K=100,formula='H2O',SG=194,symbol='P 63/m m c',
 lattice_angstrom=[a,b,c],angles_degree=[90,90,120],
 volume_A3=volume,approx_density_g_cm3=4*18.01528/6.02214076e23/(volume*1e-24),
 cif_asymmetric_unit={k:dict(frac=coords(v),occupancy=float(occ[k]))for k,v in sites.items()},
 symmetry_adjusted_asymmetric_unit={k:dict(frac=coords(v),shift_angstrom=length(v,sites[k]))for k,v in projected.items()},
 derived_fractional_positions_after_rounding_adjustment={k:[coords(p)for p in ps] for k,ps in points.items()},
 O_O_first_four_and_fifth_distances_A=shell,
 O_O_O_angle_range_deg=nums([min(ooAngles),max(ooAngles)]),
 candidate_H_O_H_angle_range_deg=nums([min(ohAngles),max(ohAngles)]),
 interpretation='Each directed edge is a possible donor orientation, not a simultaneously occupied bond. Indices start at zero. A reverse edge is the other half-occupied site. Choose one orientation per undirected edge and two outgoing and two incoming edges per O for an illustrative ice-rule configuration.',
 candidate_directions=edges
)
print(json.dumps({k:v for k,v in summary.items() if k not in ['candidate_directions','derived_fractional_positions_after_rounding_adjustment']},indent=2))
print('O positions',summary['derived_fractional_positions_after_rounding_adjustment']['O'])
for h in ['H1','H2']:
 ex=next(e for e in edges if e['type']==h)
 print(h,ex)
(base/'derived-geometry.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False)+'\n')
