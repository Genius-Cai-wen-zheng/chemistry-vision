"""Chemistry and direction audits independent from JS formula implementations."""
import math,json,itertools
from pathlib import Path
from decode import folder, data
from collections import Counter
def close(a,b,tol=1e-6):
 assert abs(a-b)<=tol,(a,b,tol)
def number(s):return float(s.split()[0].replace('%',''))
def circular(x,y):
 close((x-y+.5)%1-.5,0,1e-5)
def ammonia():
 # Combine the NIST Shomate functions for the full reaction first and
 # solve Q=K for the special 1:3 feed analytically instead of binary search.
 nh=(19.99563,49.77119,-15.37599,1.921168,.189174,-53.30667,203.8591)
 n=(19.50583,19.88705,-8.598535,1.369784,.527601,-4.935202,212.39)
 h=(33.066178,-11.363417,11.432816,-2.772874,-.158558,-9.980797,172.707974)
 p=[2*a-b-3*c for a,b,c in zip(nh,n,h)]
 T=700;P=10;R=8.314462618;t=T/1000
 sh=[t,t*t/2,t**3/3,t**4/4,-1/t,1,0]
 ss=[math.log(t),t,t*t/2,t**3/3,-.5/(t*t),0,1]
 delta=1000*sum(a*b for a,b in zip(sh,p))-T*sum(a*b for a,b in zip(ss,p))
 K=math.exp(-delta/(R*T))
 # Let u be the fraction of unreacted nitrogen. sqrt(K)=(4/sqrt(27))*(1/u²-1)/P.
 xi=1-(1+P*math.sqrt(27*K)/4)**-.5
 return K,xi
def verify(key,states):
 count=len(states)
 if key=='balance':
  K,eq=ammonia()
  assert count==241
  for i,record in enumerate(states):
   time=i/24
   for j,(x,y) in enumerate(record['circles']):
    extent=eq*(1-math.exp(-time*(4.1 if j else .82)))if i<240 else eq
    f=100*extent/(2-extent)
    close(x,66+67*time);close(y,277-f*46)
    if j==0:
     computed=[f,100*eq/(2-eq),eq*100,1-extent,3*(1-extent),2*extent]
     for v,q,tol in zip(record['values'],computed,[.00501]*3+[.000501]*3):
      close(number(v),q,tol)
  return {'K':K,'N2conversion':eq,'NH3fraction':eq/(2-eq),'last':states[-1]['values']}
 if key=='ph':
  assert count==551
  seen={};vols=[]
  for i,r in enumerate(states):
   x,p,excess=r['values'];v=number(x);vols.append(v)
   ph=7-math.asinh((2.35-v*.1)/(25+v)/(2e-7))/math.log(10)
   close(number(p),ph,.00501)
   assert excess==('盐酸'if v<23.50 else 'NaOH' if v>23.50 else '恰好中和')
   assert r['swatch'].strip().split()[0]==('无色' if ph<=8.2 else '变色中' if ph<10 else '红色')
   xdot,ydot=r['circles'][0]
   close((xdot-310)/9.55,v);close((332-ydot)/20,ph)
   if v in (0,23.49,23.5,23.51,50):seen.setdefault(v,dict(pH=p,indicator=r['swatch'].split()[0],frames=[]))['frames'].append(i)
  assert sorted(seen)==[0,23.49,23.5,23.51,50] and vols==sorted(vols)
  return seen
 if key.startswith('cell'):
  assert count==481
  for i,r in enumerate(states):
   q=i/480;n=.02*q
   vals=[2*n,n,2*n]if key.endswith('electrolysis')else [2*n,65.38*n,63.55*n]
   for field,v in zip(r['values'],vals):
    close(number(field),v,.00000501 if 'mol' in field else .00050001)
   assert len(r['circles'])==(6 if i<480 else 0)
   for j,(x,y) in enumerate(r['circles']):
    if j<3:
     assert abs(x-175)<1e-5 or abs(y-52)<1e-5
     progress=((x-175)+(152-y))/245
    else:
     assert abs(x-605)<1e-5 or abs(y-52)<1e-5
     progress=((x-445)+(y-52))/260
    circular(progress,14*q*.57+(j%3)/3)
   sym=[z[0]for z in r['tokens']]
   if key.endswith('electrolysis'):
    assert sym==['Cl⁻','Na⁺']
    circular((326-r['tokens'][0][1])/70,14*q)
    circular((r['tokens'][1][1]-454)/70,14*q)
   else:
    assert sym==['Cl⁻','K⁺','Zn²⁺','Cu²⁺']
    for j,x in enumerate([291,489]):
     close(r['tokens'][j][1],x);circular((r['tokens'][j][2]-190)/80,14*q)
    circular((134-r['tokens'][2][1])/53,14*q);circular((710-r['tokens'][3][1])/49,14*q)
    close(r['extents'][0],48-16*q);close(r['extents'][1],48+16*q);close(float(r['visibility']),1-.64*q)
  return {'start':states[0]['values'],'half':states[240]['values'],'last':states[-1]['values']}
 if key=='ions':
  assert count==169
  prev=None;peak=0;nearest=999;formed=-1;milestones=[]
  for i,r in enumerate(states):
   assert [a[0]for a in r['tokens']]==[s for s in ['Ag⁺','NO₃⁻','Na⁺','Cl⁻']for j in range(4)]
   xy=[a[1:]for a in r['tokens']]
   nearest=min(nearest,min(math.dist(*pair)for pair in itertools.combinations(xy,2)))
   if prev:peak=max(peak,max(math.dist(a,b)for a,b in zip(prev,xy)))
   prev=xy
   ag,no,na,cl=[int(a)for a in r['values'][:4]];s=int(r['values'][4].split()[2])
   assert ag+s==cl+s==no==na==4 and s>=formed
   if s!=formed:milestones.append([i,s])
   formed=s
  assert formed==4 and peak<5 and nearest>48.9 and len(milestones)==5
  return {'maxDisplacement':peak,'nearestCentres':nearest,'settled':milestones}
 raise ValueError(key)
if __name__=='__main__':
 checked={}
 for slug,a,k,meta,file in data():
  if slug.startswith('motion'):continue
  px=json.loads((folder/(slug+'.pixels.json')).read_text())
  assert len(px['states'])==len(meta['frames']) and not px['warnings']
  assert [s['text'] for s in px['states']]==meta['frames']
  checked[slug]=verify(slug,px['states'])
  print(slug,checked[slug],flush=True)
 (folder/'chemistry.json').write_text(json.dumps(checked,ensure_ascii=False,indent=2))
