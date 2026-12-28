from ui import *
from choose import estimate,points
from retake import save
import csv
def copytext(t):
 t.act('fileInfo',110)
 t.act('shareShelf',180)
 clip=t.g.evaluate("()=>navigator.clipboard.readText()")
 print('CLIP',clip[:1440],flush=True)
 if t.live('close'):t.act('close',125)
 else:t.g.keyboard.press('Escape');t.pause(125)
 return clip
def start(t,k):
 t.set(k)
 if t.proj()!='orthographic':t.act('mv:projection')
 if 'chosen' not in t.g.locator('[data-act="mv:measure"]').first.get_attribute('class'):t.act('mv:measure')
 stable(t,130)
def pick(t,k,ids,idx=0):
 rec=[]
 for i in ids:
  o=t.g.evaluate("i=>audit.read(document.querySelector('#scene'+i+'>canvas:not(.overlay)'))",idx)
  q=points(instance(k),o)[i-1];t.tap(*q);t.pause(45)
  x=t.snap();rec.append(x)
 return rec
def record(t,x):
 print(x['txt'].split('自动旋转')[0].splitlines()[-1],flush=True)
def mols(t):
 rows=[];molecules=[k for k,v in A.items() if v['kind']=='mol' and len(glb(k)['nodes']) and sum(n['name'].startswith("segment") is False for n in glb(k)['nodes'][1:])==2]
 assert len(molecules)==14
 for k in molecules:
  start(t,k);initial=t.snap()
  if k in ['mol/HCl','mol/I2']:t.screen('diatomic-'+k.split('/')[1]+'-before')
  selected=pick(t,k,[1,2]);second=selected[-1]
  if k in ['mol/HCl','mol/I2','mol/O2','mol/ClO']:t.screen('diatomic-'+k.split('/')[1]+'-after')
  clip=copytext(t) if k in ['mol/HCl','mol/I2'] else ''
  third=pick(t,k,[1])[0]
  x=dict(key=k,initial=initial,first=selected[0],second=second,third=third,clipboard=clip,err=t.err.copy());rows.append(x)
  print('DIATOMIC',k,[a['txt'].split('自动旋转')[0].strip().splitlines()[-1] for a in (initial,*selected,third)],flush=True)
  save(trim(rows),RUN/'diatomic-stages.jsonl.gz',t.meta)
def combos(t):
 rows=[]
 for a,b in [('HCl','H2O'),('H2O','HCl'),('HCl','I2'),('CH4','H2O')]:
  tag='pair-'+a+'-'+b
  t.set('mol/'+a);t.act('mv:compare');t.act('other:'+b);stable(t,150)
  if t.proj()!='orthographic':t.act('mv:projection')
  if 'chosen' not in t.g.locator('[data-act="mv:measure"]').first.get_attribute('class'):t.act('mv:measure')
  stable(t,120);initial=t.snap();print('PAIR',a,b,initial['txt'],flush=True)
  item={'left':a,'right':b,'initial':initial,'clipboard':copytext(t),'states':[]}
  for idx,k in enumerate([a,b]):
   if t.live('clearPick'):t.act('clearPick')
   ids=[1,2] if k in ['HCl','I2'] else ([2,1,3] if k=='H2O' else [3,1,5])
   seq=pick(t,'mol/'+k,ids,idx)
   t.screen(tag+'-'+k)
   clip=copytext(t)
   item['states'].append(dict(ix=idx,steps=seq,clipboard=clip))
   print(a,b,idx,[x['txt'].split('自动旋转')[0].strip().splitlines()[-4:] for x in seq],t.err,flush=True)
  rows.append(item);save(trim(rows),RUN/'pair-language.jsonl.gz',t.meta)
  t.act('mv:compare');stable(t,110)
def solids(t):
 rows=[]
 for k in ['solid/C','solid/Si','solid/SiC','solid/NaCl']:
  tag='filter-'+k.split('/')[1];m=instance(k);start(t,k)
  full=t.snap();base=full['models'][0];scale0=estimate(m,base);t.act('kind:body');stable(t,125)
  body=t.snap();t.screen(tag+'-body')
  t.act('mv:cut');stable(t,165)
  cut=t.snap(True);o=cut['models'][0];M=pixels(o)[:,:,3]>=128
  scale=scale0*o['h']/base['h'];candidate=[i+1 for i,n in enumerate(glb(k)['nodes'][1:len(m['X'])+1]) if all(abs(q)<.49 for q in n['translation'])]
  live=[];sample=[]
  for i in candidate:
   cx,cy=m['X'][i-1,:2]*[scale,-scale]+[o['w']/2,o['h']/2]
   r=int(max(3,m['r'][i-1]*scale*.5));mx,my=round(cx),round(cy)
   cov=float(M[my-r:my+r+1,mx-r:mx+r+1].mean())
   x,y,w,h=o['box'];pt=[float(x+cx*w/o['w']),float(y+cy*h/o['h'])]
   sample.append([i,pt,cov])
   if cov>.76:live.append((i,pt))
  print('CRYSTAL',k,body['txt'],cut['txt'],sample,flush=True)
  t.screen(tag+'-cut')
  stages=[]
  for i,pt in live:
   t.tap(*pt);t.pause(90);st=t.snap();stages.append(st);print(k,i,st['txt'],flush=True)
  t.screen(tag+'-selected')
  clip=copytext(t)
  t.act('mv:cut');stable(t,120);reveal=t.snap()
  t.act('kind:all');stable(t,150);reset=t.snap()
  t.screen(tag+'-all')
  item=dict(key=k,full=full,body=body,cut=cut,samples=sample,live=[i for i,pt in live],selections=stages,clipboard=clip,uncut=reveal,all=reset,err=t.err.copy());rows.append(item)
  save(trim(rows),RUN/'filtered.jsonl.gz',t.meta)
if __name__=='__main__':
 input_sha()
 with sync_playwright() as p:
  t=Device(p,1280,800,touch=True)
  t.g.context.grant_permissions(['clipboard-read','clipboard-write'],origin='https://chemistry.invalid')
  try:
   for suite in sys.argv[1:] or ['solids','mols','combos']:
    if suite=='solids':solids(t)
    if suite=='mols':mols(t)
    if suite=='combos':combos(t)
  finally:t.close()
