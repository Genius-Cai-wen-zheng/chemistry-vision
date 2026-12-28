from ui import *
input_sha()
cases=[('mol/CH4',[3,1,5]),('mol/H2O',[2,1,3]),('mol/NH3',[3,1,4]),('mol/CO2',[1,2,3]),('mol/CO2',[2,1,3]),('mol/C6H6',[6,1,2]),('mol/halogenS',[1,4,2]),('mol/halogenR',[1,4,2]),('mol/lacticR',[1,4,6]),('mol/lacticS',[1,4,6]),('solid/NaCl',[6,5,2]),('solid/CO3-ion',[2,1,3]),('solid/quartz',[2,1,4]),('solid/ice-Ih',[2,1,3])]
def run(t,cases,tag):
 out=RUN/(tag+'.jsonl')
 out.write_text('')
 slim(out,t.meta)
 for k,ids in cases:
  print('START',k,ids,flush=True)
  name=tag+'-'+k.split('/')[-1]+'-'+''.join(map(str,ids))
  t.set(k)
  if t.proj()!='orthographic':t.act('mv:projection')
  if 'chosen' not in t.g.locator('[data-act="mv:measure"]').first.get_attribute('class'):t.act('mv:measure')
  stable(t,110)
  picks=t.pick(k,ids,verbose=True)
  stable(t,140);state=t.snap(True)
  data={'key':k,'asked':ids,'picks':picks,'initial':state}
  save_blob(state['models'][0],name+'-initial')
  for d in ['front','side','back']:
   if t.live('angleLook:'+d):
    t.act('angleLook:'+d,20);stable(t,760)
    x=t.snap(True);data[d]=x
    print(k,d,x['txt'].split('空间角')[-1][:10],x['models'][0]['hash'],x['models'][0]['bounds'],len(x['history']),flush=True)
    if d!='back':save_blob(x['models'][0],name+'-'+d)
    else:
     h=hashlib.sha256(base64.b64decode(x['models'][0]['png'].split(',')[1])).hexdigest()
     data['back_equals_initial']=h==state['models'][0]['sha256']
    if d in ['front','side'] and k in ['mol/halogenR','mol/halogenS','solid/NaCl','mol/C6H6','mol/CO2','solid/ice-Ih','solid/quartz']:t.screen(name+'-'+d+'-screen')
   else:
    print('NO BUTTON',d,state['txt'][-165:]);t.screen(name+'-missing');break
  data['err']=t.err.copy()
  slim(out,data)
  print('done',k,data.get('back_equals_initial'),t.err,flush=True)
 input_sha()
with sync_playwright() as p:
 t=Device(p,1280,800,touch=True)
 try:run(t,cases,'trusted')
 finally:t.close()
