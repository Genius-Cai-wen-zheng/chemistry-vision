"""Independent geometry and accounting. No imports from the product or build tools."""
from collections import Counter
from itertools import combinations
from math import acos, degrees, dist, isfinite
import re
import numpy as np

SYMBOLS = set("""H He Li Be B C N O F Ne Na Mg Al Si P S Cl Ar K Ca Sc Ti V Cr Mn Fe Co Ni Cu Zn
Ga Ge As Se Br Kr Rb Sr Y Zr Nb Mo Tc Ru Rh Pd Ag Cd In Sn Sb Te I Xe Cs Ba La Ce Pr Nd Pm Sm Eu Gd
Tb Dy Ho Er Tm Yb Lu Hf Ta W Re Os Ir Pt Au Hg Tl Pb Bi Po At Rn Fr Ra Ac Th Pa U Np Pu Am Cm Bk Cf
Es Fm Md No Lr Rf Db Sg Bh Hs Mt Ds Rg Cn Nh Fl Mc Lv Ts Og""".split())
# The tolerances are teaching checks specified for this project, not uncertainties.
BASIS = {
    'H2O': ('O', 'H', 2, 104.48, .958, '7732185'),
    'NH3': ('N', 'H', 3, 106.67, 1.012, '7664417'),
    'CH4': ('C', 'H', 4, 109.47, 1.087, '74828'),
    'CO2': ('C', 'O', 2, 180., 1.162, '124389'),
    'C6H6': ('C', 'H', 6, 120., 1.397, '71432')
}

class Rejected(ValueError):
    """A known validation fault, distinct from detector crashes."""

def require(condition, msg):
    if not condition:
        raise Rejected(msg)

def xyz(rows):
    require(len(rows) > 1, '空间数据为空或不完整')
    require(all(len(a) == 4 and a[0] in SYMBOLS for a in rows), '元素或维数无效')
    require(all(isinstance(z,(int,float,np.floating)) and not isinstance(z,bool) and isfinite(z)
                for a in rows for z in a[1:]), '坐标非有限数')
    p = np.asarray([a[1:] for a in rows], dtype=float)
    require(all(dist(a,b) > 1e-9 for a,b in combinations(p,2)), '原子重合')
    return p

def angle(a,b,c):
    x, y = a-b, c-b
    denom = float(np.linalg.norm(x)*np.linalg.norm(y))
    require(denom > 0 and isfinite(denom), '夹角含零向量或溢出')
    cosine = float(x@y) / denom
    require(isfinite(cosine), '夹角不是有限数')
    return degrees(acos(min(1.,max(-1.,cosine))))

def geometry(key, rows, unit='Å', *, ring_only=False, output=None):
    """Order of carbons is the edge walk. Each hydrogen follows its owner in the H list.
    Adapters must validate adjacency separately. The six-carbon fixture is explicitly opt-in.
    """
    require(key in BASIS and unit in ('Å','归一化'), '参考对象或单位未知')
    require(not ring_only or key == 'C6H6', '只有独立碳环基准可不含氢')
    p = xyz(rows)
    central, typ, k, target, length, cas = BASIS[key]
    ring = key == 'C6H6'
    units = Counter(a[0] for a in rows)
    expected = Counter({central:6 if ring else 1, typ:0 if ring_only else k})
    require(units == expected, '元素或原子数错误')
    center = p[[i for i,a in enumerate(rows) if a[0] == central]]
    ends = p[[i for i,a in enumerate(rows) if a[0] == typ]]
    require(len(center) == (6 if ring else 1), '中心原子数错误')
    report = output if output is not None else {}
    report.update(formula=key,unit=unit,referenceAngle=target,referenceLength_A=length)
    faults = []
    def test(ok, msg):
        if not ok: faults.append(msg)
    def lengths(label, values, reference):
        average = float(np.mean(values))
        deviation = max(abs(t/average - 1) for t in values)
        report[label] = dict(values=values,mean=average,maxRelativeDeviation=deviation,reference_A=reference)
        test(deviation<=.02+1e-10, label+'同类键长相对偏差超过 2%')
        if unit == 'Å': test(max(abs(t-reference) for t in values) <= .03+1e-10, label+'绝对键长偏差超过 0.03 Å')
        return average
    if ring:
        cc = lengths('C-C',[dist(c,center[(i+1)%6]) for i,c in enumerate(center)],length)
        angles = [angle(center[i-1],c,center[(i+1)%6]) for i,c in enumerate(center)]
        origin = center.mean(axis=0)
        _,sing,vt = np.linalg.svd(center-origin,full_matrices=False)
        require(sing[1] > 1e-8*cc, '碳环共线退化')
        normal = vt[-1]
        d = np.abs((center-origin) @ normal) / cc
        report['maxCarbonPlaneRatio'] = float(d.max())
        test(d.max() <= .02+1e-10,'碳环不共面')
        # A planar six-membered polygon with equal edge lengths should wind once.
        signed = [float(np.cross(c-origin,center[(i+1)%6]-origin) @ normal) for i,c in enumerate(center)]
        test(all(s>0 for s in signed) or all(s<0 for s in signed),'碳环折返')
        if not ring_only:
            ch = [dist(a,b) for a,b in zip(center,ends)]
            lengths('C-H',ch,1.084)
            offsets = np.abs((ends-origin) @ normal)/cc
            ratios = [q/cc for q in ch]
            deviations = [180-angle(origin,c,h) for c,h in zip(center,ends)]
            report.update(CH_over_CC=ratios,maxHydrogenPlaneRatio=float(offsets.max()),outwardDeviation_deg=deviations)
            test(offsets.max() <= .02+1e-10, '苯氢不共面')
            test(max(abs(x/(1.084/1.397)-1) for x in ratios)<=.02+1e-10, '苯 C-H / C-C 长度比例错误')
            test(max(deviations)<=2.+1e-9,'苯氢偏离径向朝外')
    else:
        lengths(central+'-'+typ, [dist(center[0],q) for q in ends], length)
        angles = [angle(a,center[0],b) for a,b in combinations(ends,2)]
        if key in ('NH3','CH4'):
            volume = abs(float(np.linalg.det(ends[:3]-center[0])))
            test(volume > 1e-7 * dist(center[0],ends[0])**3,'锥形或四面体退化为平面')
    report['angles_deg'] = angles
    test(max(abs(t-target) for t in angles)<=2.+1e-9, '键角偏差超过 2°')
    require(not faults,'、'.join(faults))
    return report

SUB = str.maketrans('₀₁₂₃₄₅₆₇₈₉ₙ','0123456789n')
SUP = str.maketrans('⁰¹²³⁴⁵⁶⁷⁸⁹','0123456789')
def formula(s, n=3):
    """Counts explicit atoms, nested groups and marked oxygen. Charge is a separate total."""
    require(isinstance(s,str) and 0<len(s)<400, '化学式为空或过长')
    s = re.sub(r'^(?:顺-|反-|环-|邻-|间-|对-)+|（[^（）]*）$', '', s)
    s = re.sub(r'(?:↑|↓|\((?:s|l|g|aq)\))$', '', s)
    charge = 0
    if s.startswith('⁺'):
        charge += 1
        s = s[1:]
    ion = re.search('([⁰¹²³⁴⁵⁶⁷⁸⁹]*)([⁺⁻])$',s)
    if ion:
        mag = int(ion[1].translate(SUP) or '1')
        require(mag>0,'电荷为零')
        charge += (1 if ion[2]=='⁺' else -1)*mag
        s = s[:ion.start()]
    s = re.sub('[≡=—]','',s.translate(SUB))
    if s == 'e' and charge == -1: return Counter(),charge
    token = re.compile(r'¹⁸O|[A-Z][a-z]?|[0-9]+|n|[()\[\]]')
    items = token.findall(s)
    require(''.join(items)==s,'未知符号 '+s)
    stack = [('',Counter())]
    i = 0
    while i<len(items):
        t = items[i];i+=1
        if t in ('(','['):
            stack.append((t,Counter()))
            continue
        if t in (')',']'):
            require(len(stack)>1,'孤立括号')
            op, group = stack.pop()
            require(group and op+t in ('()','[]'),'括号错误')
        else:
            require(t in SYMBOLS or t=='¹⁸O','错误元素或系数 '+t)
            group = Counter({t:1})
        m = 1
        if i<len(items) and (items[i].isdigit() or items[i]=='n'):
            require(not items[i].startswith('0'),'零下标')
            m = n if items[i]=='n' else int(items[i])
            i+=1
        stack[-1][1].update({k:m*v for k,v in group.items()})
    require(len(stack)==1 and stack[0][1], '空化学式或未闭合')
    return stack[0][1],charge

def algebra(x,n):
    x = x.strip('()').replace('−','-')
    if re.fullmatch(r'-?[0-9]+',x): return int(x)
    m = re.fullmatch(r'([0-9]*)n([+-]\d+)?',x)
    require(m, '计量表达式不支持 '+x)
    return int(m[1] or 1)*n+int(m[2] or 0)

def equation(raw,n=3,output=None):
    """Consume printed coefficients as written. Never silently rebalance."""
    require(isinstance(raw,str) and raw.strip(),'空反应')
    sides = re.split('[→⇌]',raw)
    require(len(sides)==2 and all(z.strip() for z in sides),'缺少反应物或生成物')
    totals=[]
    for side in sides:
        atoms = Counter(); q = 0
        for term in re.split(r'\s*\+\s*',side.strip()):
            prefix = re.match(r'^(\(\d*n[−-]\d+\)|\d+|n)?(.*)$',term)
            scale = algebra(prefix[1] or '1',n)
            require(scale>0,'零或负系数')
            ft,qt = formula(prefix[2],n)
            atoms.update({t:c*scale for t,c in ft.items()}); q+=qt*scale
        totals.append({'atoms':dict(atoms),'q':q})
    left,right = totals
    delta = {e:right['atoms'].get(e,0)-left['atoms'].get(e,0) for e in sorted(left['atoms'].keys()|right['atoms'].keys())}
    diff = {e:c for e,c in delta.items() if c}
    dq = right['q']-left['q']
    report = output if output is not None else {}
    report.update(equation=raw,n=n,left=left,right=right,atomDelta=diff,chargeDelta=dq)
    require(not diff and not dq,('原子不守恒 ' if diff else '')+('电荷不守恒' if dq else ''))
    return report
