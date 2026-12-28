"""Follow the displayed NaCl recovery instruction literally, and add matched-resolution evidence."""
from focus_cases import *
from check_focus import prompt,pm,angle_buttons
from retake import examine
def matched(t):
 t.g.emulate_media(reduced_motion='reduce');t.g.evaluate((P/'bulk.js').read_text())
 records=[]
 for key in ['mol/HCl','mol/I2']:
  r=examine(t,key);records.append(r)
  t.screen('matched-'+key.split('/')[1])
  assert not r['faults'] and '双原子分子仅测距' in r['two']
 save(records,RUN/'matched.jsonl.gz',t.meta)
def record_header(t):
 return dict(engine=t.meta,events=[],browser_errors=[])
def recover(t):
 k='solid/NaCl';m=instance(k);seq=[];rows=[];checks={}
 def snap(name,screen=True):
  t.pause(90);x=t.snap()
  seq.append({'tag':name,'snapshot':x})
  if screen:t.screen('recovery-'+name)
  print('RECOVERY',name,prompt(x),list(angle_buttons(x)),x['models'][0]['hash'],flush=True)
  save(trim(seq),RUN/'recovery.jsonl.gz',t.meta)
  return x
 start(t,k);full=snap('start',False)
 initial=t.g.evaluate("()=>audit.read(document.querySelector('#scene0>canvas:not(.overlay)'))")
 sc=estimate(m,initial)
 t.act('kind:body');t.act('mv:cut');stable(t,170);cur=snap('one',False)
 base=cur['models'][0];x,y,w,h=base['box'];t.tap(x+w/2,y+h/2);cur=snap('selected-one')
 checks['one_only']=('选「全部」再测距' in prompt(cur) and 'Na⁺' in prompt(cur) and not angle_buttons(cur))
 t.act('kind:all');stable(t,175);back=snap('all-with-cut')
 checks['can_measure_after_all']='三点测角' in prompt(back) and not re.search(r'#\d+',prompt(back)) and 'chosen' in back['controls']['mv:cut'][1] and 'chosen' in back['controls']['mv:measure'][1]
 cut=back['models'][0]
 ids=[14,13,10]
 for i in ids:
  pt=m['X'][i-1,:2]*[sc,-sc]*(cut['h']/initial['h'])+[cut['w']/2,cut['h']/2]
  x,y,w,h=cut['box'];xy=np.array([x,y])+pt*[w/cut['w'],h/cut['h']]
  t.tap(*xy);st=snap('picked-'+str(i),i!=14)
  rows.append(dict(glb_no=i,position=xy.tolist(),label=m['N'][i-1],text=st['txt']))
 dist=np.linalg.norm(m['X'][13]-m['X'][12])*100*m['extra']['cell']['lengths'][0]
 ang=angle(m['X'],ids)
 checks['distance_pm']=bool('pm' in rows[1]['text'] and abs(pm(rows[1]['text'])-dist)<=.050001)
 checks['angle']=len(angle_buttons(st))==3 and '90.0°' in st['txt'] and abs(ang-90)<1e-7
 if checks['angle']:
  t.act('angleLook:side',15)
  t.act('kind:body',60);stable(t,700);reduced=snap('interrupt-body')
  checks['interrupt_resets']=not angle_buttons(reduced) and '选「全部」再测距' in prompt(reduced) and 'pm' not in prompt(reduced) and '空间角' not in reduced['txt']
  t.act('kind:all');t.act('mv:cut');t.act('mv:reset') if t.live('mv:reset') else None
  stable(t,300);last=snap('reset',False)
  checks['final']=not angle_buttons(last) and 'chosen' not in last['controls']['mv:measure'][1] and '空间角' not in last['txt'] and not re.search(r'#\d+',last['txt']) and 'chosen' not in last['controls']['mv:cut'][1] and last['models'][0]['proj']=='perspective'
 checks['errors_absent']=not bool(t.err)
 e=[v for state in seq for v in state['snapshot']['events'] if v[0]=='pointerdown']
 checks['trusted_taps']=all(v[-1] and v[1]=='touch' for v in e)
 obj=dict(meta=t.meta,source_pm=float(dist),source_degrees=ang,points=rows,checks=checks,errors=t.err,pointerdown=len(e))
 print(checks,flush=True);(RUN/'recovery-summary.json').write_text(json.dumps(obj,ensure_ascii=False,indent=2))
 return all(checks.values())
def linear(t):
 a,b='O2','CO2'
 t.set('mol/'+a);t.act('mv:compare');t.act('other:'+b);stable(t,180)
 if t.proj()!='orthographic':t.act('mv:projection')
 if 'chosen' not in t.g.locator('[data-act="mv:measure"]').first.get_attribute('class'):t.act('mv:measure')
 stable(t,160)
 seq=[]
 for j,(k,ids) in enumerate([(a,[1,2]),(b,[1,2,3])]):
  if t.live('clearPick'):t.act('clearPick')
  stages=pick(t,'mol/'+k,ids,j);t.screen('linear-pair-'+k)
  clip=copytext(t);seq.append(dict(key=k,ids=ids,states=stages,clipboard=clip))
  save(trim(seq),RUN/'linear-pair.jsonl.gz',t.meta)
  print(k,prompt(stages[-1]),list(angle_buttons(stages[-1])),clip[-220:],flush=True)
 s=seq[-1]['clipboard'].split('出处。')[-1]
 ok='不安排分子内测角' in s and '氧气为双原子分子' in s and '讲解二氧化碳的空间角' in s and '共线' in s and '沿轴' in s
 ok &= all(r['clipboard']==seq[0]['clipboard'] for r in seq) and not t.err
 ok &= '双原子分子仅测距' in prompt(seq[0]['states'][-1]) and not angle_buttons(seq[0]['states'][-1])
 z=seq[1]['states'][-1];ok &= '180.0°' in z['txt'] and z['controls']['angleLook:front'][0]=='横看' and z['controls']['angleLook:side'][0]=='沿轴'
 (RUN/'linear-pair-summary.json').write_text(json.dumps(dict(meta=t.meta,valid=bool(ok),clipboard=seq[-1]['clipboard'],errors=t.err),ensure_ascii=False,indent=2))
 return bool(ok)
if __name__=='__main__':
 input_sha()
 with sync_playwright() as p:
  if len(sys.argv)==1 or 'matched' in sys.argv:
   t=Device(p,1180,674,touch=False)
   try:matched(t)
   finally:t.close()
  t=Device(p,1280,800,touch=True);t.g.context.grant_permissions(['clipboard-read','clipboard-write'],origin='https://chemistry.invalid')
  try:
   ok1=recover(t) if len(sys.argv)==1 or 'recover' in sys.argv else True
   ok2=linear(t) if len(sys.argv)==1 or 'linear' in sys.argv else True
  finally:t.close()
  assert ok1 and ok2, (ok1,ok2)
