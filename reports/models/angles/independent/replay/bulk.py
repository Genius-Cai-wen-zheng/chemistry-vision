"""Full candidate coverage. DOM buttons operate the library; atom presses are native Playwright mouse events."""
from ui import *
from choose import possible,points
import gzip
def frame(t,d):
 return t.g.evaluate("""async d=>{if(d)bulk.fire('angleLook:'+d);return await bulk.capture(d!=='back')}""",d)
def checks(row,m):
 failures=[]
 if row.get('exception'):return [row['exception']]
 ids=row['asked'];text=row['initial']['txt'];n=len(ids)
 pms=re.findall(r'([\d.]+)\s*pm',row['two']);ix=[int(v) for v in re.findall(r'#(\d+)',text)][:n]
 if ix!=ids:failures.append('point selection');return failures
 x=m['X'][np.array(ids)-1];factor=m['extra']['cell']['lengths'][0] if m['extra']['unit']=='a' else 1
 expected=float(np.linalg.norm(x[0]-x[1])*100*factor)
 row['pm_expected']=expected
 if not pms or abs(float(pms[-1])-expected)>.05001:failures.append('distance')
 if n==2:
  if any(row['initial']['buttons']) or '空间角' in text:failures.append('2-particle angle')
  return failures
 deg=theta(*x);row['degrees_expected']=deg
 for d in ['initial','front','side','back']:
  v=row[d];dm=re.findall(r'空间角\s*([\d.]+)°',v['txt'])
  if not dm or abs(float(dm[0])-deg)>.05001:failures.append('degrees '+d)
  if [int(vv) for vv in re.findall(r'#(\d+)',v['txt'])][:n]!=ids:failures.append('selection '+d)
  if not all(b and b[1] and not b[2] for b in v['buttons']):failures.append('hit '+d)
  if v['proj']!='orthographic':failures.append('projection '+d)
  if v['num']<=0:failures.append('blank '+d)
  if min(deg,180-deg)<1e-6 and v['buttons'][0] and v['buttons'][0][0]!='横看':failures.append('collinear UI '+d)
 if row['back']['sha']!=row['initial']['sha']:failures.append('return')
 if row['front']['sha']==row['side']['sha']:failures.append('identical views')
 return failures
def visit(t,k):
 m=instance(k);order=possible(m);trials=[];out={'key':k}
 for ids,how in order[:5]:
  if trials and trials[-1]['asked']==ids:continue
  before=t.g.evaluate("key=>bulk.setup(key)",k)
  xy=points(m,before)[np.array(ids)-1]
  for i,(x,y) in enumerate(xy):
   t.g.mouse.click(float(x),float(y))
   if i==1:two=t.g.evaluate("()=>bulk.text()")
  pick=t.g.evaluate("()=>bulk.text()")
  trial=dict(asked=ids,mode=how,xy=np.round(xy,2).tolist(),read=pick)
  trials.append(trial)
  if [int(v) for v in re.findall(r'#(\d+)',pick)][:len(ids)]==ids:break
 out.update(before=before,asked=ids,two=two,trials=trials,initial=frame(t,None))
 if len(ids)==3 and all(out['initial']['buttons']):
  for d in ['front','side','back']:out[d]=frame(t,d)
 elif len(ids)==3:out['exception']='missing controls'
 out['faults']=checks(out,m)
 return out
def run(t,keys,tag):
 out=RUN/(tag+'.jsonl.gz');steps=[];err=0
 t.g.emulate_media(reduced_motion='reduce')
 t.g.evaluate((P/'bulk.js').read_text())
 print('media reduce',t.g.evaluate("()=>matchMedia('(prefers-reduced-motion: reduce)').matches"))
 start=time.monotonic()
 with gzip.open(out,'wt',encoding='utf-8',compresslevel=4) as f:
  def log(obj):f.write(json.dumps(obj,ensure_ascii=False,separators=(',',':'),default=float)+'\n');f.flush()
  log(dict(**t.meta,keys=len(keys),reduce=True))
  for i,k in enumerate(keys,1):
   try:r=visit(t,k)
   except Exception as exc:
    r={'key':k,'exception':str(exc)[:470],'faults':['exception']}
   r['errors']=t.err.copy();t.err.clear()
   if r['errors']:r['faults'].append('runtime error')
   if r['faults']:
    err+=1
    print('FAULT',k,r['faults'],r.get('exception'),flush=True)
    if err<5:t.screen(tag+'-fault-'+k.split('/')[-1])
   steps.append((k,r.get('faults')))
   log(r)
   if i<6 or i%20==0 or i==len(keys):print('PROGRESS',i,'of',len(keys),k,'s',round(time.monotonic()-start,1),'bad',err,'frames',[r.get(d,{}).get('nframes') for d in ('initial','front','side','back')],flush=True)
   if i<=6 and err>=3:raise RuntimeError('Check UI and selectability')
 input_sha()
 return steps
if __name__=='__main__':
 input_sha()
 ks=[k for k,a in A.items() if a['kind']!='compare']
 tag=sys.argv[1] if len(sys.argv)>1 else 'bulk'
 if tag=='pilot':ks=['mol/CH4','mol/H2O','mol/CO2','mol/halogenR','mol/C6H6','mol/CH3CH2OH','mol/H2','mol/C2H2','solid/NaCl','solid/Cu','solid/quartz','solid/ice-Ih','solid/CO3-ion','solid/I2-crystal']
 if len(sys.argv)>2:ks=sys.argv[2:]
 with sync_playwright() as p:
  t=Device(p,1180,674,touch=False)
  try:run(t,ks,tag)
  finally:t.close()
