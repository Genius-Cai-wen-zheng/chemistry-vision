"""Default perspective and local file smoke checks. Do not alter application camera data."""
from ui import *
from choose import points
def prepare(t,k,ids,tag):
 t.set(k);stable(t,175)
 if t.proj()!='perspective':t.act('mv:projection')
 if 'chosen' not in t.g.locator('[data-act="mv:measure"]').first.get_attribute('class'):t.act('mv:measure')
 stable(t,145)
 t.snap()
 for j,i in enumerate(ids):
  o=t.g.evaluate("()=>audit.read(document.querySelector('#scene0>canvas:not(.overlay)'))")
  xy=points(instance(k),o)[i-1];t.tap(*xy)
  if j==1:two=t.snap()
 stable(t,125)
 state=t.snap(True);state['two']=two
 save_blob(state['models'][0],tag+'-'+k.split('/')[-1]+'-initial-model')
 print(tag,k,ids,state['txt'].split('自动旋转')[0][-100:]);return state
def run(p,engine):
 t=Device(p,1200,743,touch=engine=='chromium',engine=engine)
 tag='perspective-'+engine;path=RUN/(tag+'.jsonl');path.write_text('')
 slim(path,dict(**t.meta,protocol=t.g.evaluate('location.protocol')))
 try:
  for k,ids in [('mol/CH4',[3,1,5]),('mol/H2O',[2,1,3]),('mol/CO2',[1,2,3]),('mol/C6H6',[6,1,2])]:
   a=prepare(t,k,ids,tag);row=dict(key=k,ids=ids,initial=a)
   if k=='mol/CH4':t.screen(tag+'-initial')
   for d in ('front','side','back'):
    if not t.live('angleLook:'+d):
     row['missing']=d;t.screen(tag+'-missing-'+k.split('/')[-1]);break
    t.act('angleLook:'+d,0);stable(t,780);row[d]=t.snap(d=='back')
    print(k,d,row[d]['models'][0]['hash'],row[d]['models'][0]['proj'],flush=True)
    if k=='mol/CO2' and d=='side':t.screen(tag+'-co2-axis')
   if 'back' in row:row['same_png']=row['back']['models'][0]['png']==a['models'][0]['png']
   row['err']=t.err.copy();slim(path,row)
 finally:t.close()
if __name__=='__main__':
 input_sha()
 with sync_playwright() as p:
  for engine in sys.argv[1:] or ['chromium','firefox']:run(p,engine)
