"""Check the water/ice teaching note at B4-P77. Requires iapws==1.5.5 and scipy.
Computed, near 0°C at 101325 Pa, not an experimental hydrogen-bond fraction.
"""
from pathlib import Path
import json
import iapws
from iapws import IAPWS95
from iapws._iapws import _Ice
from scipy.optimize import minimize_scalar
P=.101325
def water(t):
 return IAPWS95(T=t+273.15,P=P)
def record():
 ice=_Ice(273.15,P)
 liquid=water(0)
 data={
  'page':'B4-P77',
  'method':'iapws '+iapws.__version__+' · IAPWS-95 and Ice Ih',
  'sources':['https://iapws.org/technical-guidance/release/Ice-2009',
             'https://iapws.org/technical-guidance/release/IAPWS-95'],
  'pressureMPa':P,'iceIh_kgm3_0C':ice['rho'],
  'liquid_kgm3_by_Celsius':{str(t):water(t).rho for t in (0,1,2,3,4,5,6,7,8,9,10,20)},
  'peak_temp_C':minimize_scalar(lambda t:-water(t).rho,bounds=(2,6),method='bounded').x,
  'deltaH_kJmol_0C':(liquid.h-ice['h'])*.01801528,
  'textbook_idealised_estimate':5.0/(18.8*2),
  'limits':'同压、0 ℃ 附近的物性计算。原页的简化估算不能直接给出液态水中氢键的实际比例。'}
 assert abs(data['deltaH_kJmol_0C']-6.01)<.01
 assert abs(data['peak_temp_C']-3.98)<.01
 assert round(data['iceIh_kgm3_0C'],1)==916.7
 assert [round(data['liquid_kgm3_by_Celsius'][str(i)],3)for i in [0,2,4,6,8]]==[999.843,999.943,999.975,999.943,999.851]
 doc=json.loads(Path('src/evidence.json').read_text())['B4-P77']
 for token in ['5.0','6.01','13%','简化估算']:assert token in doc['caution']
 return data
if __name__=='__main__':print(json.dumps(record(),ensure_ascii=False,indent=1))
