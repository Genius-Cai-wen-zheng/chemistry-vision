"""Reconstructed 38-case specification. Synthetic test data, never imported from src or dist."""
from math import sqrt, cos, sin, pi
import argparse, json
from pathlib import Path
from checks import Rejected, require, geometry, equation

def vector(k,r,z=0): return [r*cos(k*pi/3),r*sin(k*pi/3),z]

def fixtures():
    water = [['O',0,0,.1173],['H',0,.7572,-.4692],['H',0,-.7572,-.4692]]
    ammonia = [['N',0,0,0],['H',0,-.9377,-.3816],['H',.8121,.4689,-.3816],['H',-.8121,.4689,-.3816]]
    methane = [['C',0,0,0]] + [['H',*(t*1.087/sqrt(3) for t in signs)] for signs in
                             [(1,1,1),(-1,-1,1),(-1,1,-1),(1,-1,-1)]]
    co2 = [['C',0,0,0],['O',0,0,1.1621],['O',0,0,-1.1621]]
    ring = [['C',*vector(k,1.397)] for k in range(6)]
    benzene = ring + [['H',*vector(k,2.481)] for k in range(6)]
    rigid = lambda a:[[s,10-y,-5+x,3+z] for s,x,y,z in a]
    enlarge = lambda a:[[s,x*10,y*10,z*10] for s,x,y,z in a]
    def model(label,key,rows,expect='',*,bare=False,normal=False):
        return label,expect,lambda out:geometry(key,rows,'归一化' if normal else 'Å',ring_only=bare,output=out)
    for key,a in [('H2O',water),('NH3',ammonia),('CH4',methane),('CO2',co2),('C6H6',ring)]:
        desc = '独立六碳环' if a is ring else key
        yield model(desc,key,a,bare=a is ring)
        yield model(desc+' 旋转平移',key,rigid(a),bare=a is ring)
    yield model('水 ×10 归一化','H2O',enlarge(water),normal=True)
    yield model('苯 12 原子','C6H6',benzene)
    yield model('苯 12 原子旋转平移','C6H6',rigid(benzene))
    yield model('苯 12 原子 ×10 归一化','C6H6',enlarge(benzene),normal=True)
    yield model('直线形水','H2O',[['O',0,0,0],['H',0,.958,0],['H',0,-.958,0]],'键角')
    yield model('平面氨','NH3',[ammonia[0]]+[['H',*vector(i*2,1.012)] for i in range(3)],'平面')
    yield model('平面甲烷','CH4',[methane[0]]+[['H',*vector(i*1.5,1.087)] for i in range(4)],'平面')
    yield model('水 y×2 归一化','H2O',[[s,x,y*2,z] for s,x,y,z in water],'键角',normal=True)
    yield model('水 ×10 物理坐标','H2O',enlarge(water),'绝对键长')
    substitute = lambda a,i,v:a[:i]+[v]+a[i+1:]
    yield model('4 号碳离面 0.25 Å','C6H6',substitute(ring,3,['C',*vector(3,1.397,.25)]),'碳环不共面',bare=True)
    yield model('4 号碳径向 ×1.2','C6H6',substitute(ring,3,['C',*vector(3,1.397*1.2)]),'同类键长',bare=True,normal=True)
    yield model('碳环退化','C6H6',[['C',i,0,0] for i in range(6)],'退化',bare=True)
    yield model('重合原子','H2O',substitute(water,1,['H',0,0,.1173]),'重合')
    for bad in ('NaN','Infinity'):
        yield model('坐标 '+bad,'NH3',substitute(ammonia,1,['H',0,float(bad),0]),'非有限')
    yield model('一个氢朝内','C6H6',substitute(benzene,6,['H',*vector(0,1.397-1.084)]),'径向朝外')
    yield model('一个氢离面且键长不变','C6H6',substitute(benzene,6,['H',*vector(0,1.397+sqrt(1.084**2-.2**2),.2)]),'氢不共面')
    yield model('六氢径向键长均过大','C6H6',ring+[['H',*vector(k,2.80)] for k in range(6)],'长度比例',normal=True)
    yield model('缺一个氢','C6H6',benzene[:-1],'原子数')
    for eq,reason,changes in [
        ('H⁺ + OH⁻ → H₂O','',({},0)),
        ('Ag⁺ + Cl⁻ → AgCl↓','',({},0)),
        ('CaCO₃ + 2H⁺ → Ca²⁺ + CO₂↑ + H₂O','',({},0)),
        ('CaCO₃ + H⁺ → Ca²⁺ + CO₂↑ + H₂O','原子不守恒 电荷不守恒',({'H':1},1)),
        ('Ag⁺ + Cl⁻ → AgCl⁺','电荷不守恒',({},1)),
        ('H⁺ + OH⁻ → H₂O₂','原子不守恒',({'O':1},0)),
        ('H⁺ + OH⁻ + OH⁻ → H₂O','原子不守恒 电荷不守恒',({'H':-1,'O':-1},1)),
        ('0H⁺ + OH⁻ → H₂O','零或负系数',None),
        ('','空反应',None)]:
        def checker(out,eq=eq,changes=changes):
            try: equation(eq,output=out)
            finally:
                if changes is not None:
                    observed = (out.get('atomDelta'),out.get('chargeDelta'))
                    if observed!=changes: raise AssertionError((eq,changes,observed))
        yield eq or '空反应',reason,checker

def run(outdir):
    rows=[]
    for i,(name,why,fn) in enumerate(fixtures(),1):
        actual=''; values={}
        try: fn(values)
        except Rejected as ex: actual=str(ex)
        ok = (not actual if not why else why in actual)
        rows.append(dict(id=f'F{i:02}',case=name,expected=why or '接受',actual=actual or '接受',ok=ok,data=values))
    outdir.mkdir(parents=True, exist_ok=True)
    (outdir/'baseline.json').write_text(json.dumps(rows,ensure_ascii=False,indent=1,allow_nan=False))
    yes = sum(r['expected']=='接受' for r in rows)
    mismatches = [r for r in rows if not r['ok']]
    print(f'独立重建样例 {len(rows)}，预期接受 {yes}，预期拒绝 {len(rows)-yes}，符合 {len(rows)-len(mismatches)}')
    require(len(rows)==38 and yes==17 and not mismatches, repr(mismatches))
    return rows

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--out',type=Path,default=Path('work/seewo-audit/current'))
    run(p.parse_args().out)
