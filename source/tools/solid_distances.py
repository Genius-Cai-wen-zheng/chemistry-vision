"""Tap GLB-projected sites on every crystal. Compare UI with the exported
scientific data in Cartesian ångström or uniformly normalized cell units."""
from tools.measurementqa import *
import re
data=json.load(open('dist/data/models.json'))
pairs={'MgO':210.55,'SiC':188.27392,'I2-crystal':270.30734,'blackP':222.462}
def read_model(id,t,name,gpu):
 m=data[id]
 n=len(m['positions'])
 points=geometry(id,n)
 a=m['cell']['lengths'][0] if m['unit']=='晶格常数 a = 1' else 1
 assert a>0 and (a!=1 or m['unit']=='Å')
 def metric(i,j):return math.dist(m['positions'][i-1][1:],m['positions'][j-1][1:])*a*100
 if id.split('/')[-1]in pairs:assert abs(min(metric(i,j)for i,j,k in m['links'])-pairs[id.split('/')[-1]])<.001
 act=lambda name:t.locator('[data-act="'+name+'"]').first.tap()
 t.goto(url+'#'+id)
 t.wait_for_function("id=>document.querySelector('main').dataset.visual===id&&document.querySelector('#scene0 canvas')",arg=id)
 assert t.locator('#scene0').get_attribute('data-engine')==('WebGL' if gpu else 'Canvas')
 act('mv:measure')
 t.wait_for_timeout(100)
 box=t.locator('#scene0 canvas').first.bounding_box()
 def layout():
  return t.evaluate("""()=>{
   let [sc,bar,tools]=['.screenArea','#measured','.tools'].map(x=>document.querySelector(x))
   let {top,bottom}=bar.getBoundingClientRect()
   return [sc.getBoundingClientRect().bottom-top,bottom-tools.getBoundingClientRect().top,tools.scrollWidth-tools.clientWidth,tools.getBoundingClientRect().bottom-innerHeight]
  }""")
 diffs=layout()
 assert max(diffs)<2,(id,diffs)
 def check(i):
  t.touchscreen.tap(*target(box,points,i));t.wait_for_timeout(35)
  return t.locator('#measured').inner_text()
 def order(link):
  i,j,k=link
  return -(points[i-1][2]+points[j-1][2])
 for i,j,k in sorted(m['links'],key=order):
  line=check(i)
  if re.search(r'#'+str(i)+r'\b',line) and target(box,points,i)!=target(box,points,j):
   line=check(j)
   val=re.search(r'([.\d]+) pm',line)
   if val and [int(w)for w in re.findall(r'#(\d+)',line)]==[i,j]:
    pm=float(val.group(1));expected=metric(i,j)
    assert abs(pm-expected)<.050001,(id,expected,pm,line)
    assert max(layout())<2,(id,layout())
    if id.split('/')[-1] in pairs or id.endswith('NaCl'):
     t.screenshot(path=str(directory/(name+'-'+id.split('/')[-1]+'.png')))
    act('mv:reset')
    return dict(id=id,unit=m['unit'],expected=expected,measured=pm,sites=[i,j],line=line,clearance=diffs)
  if t.locator('[data-act="clearPick"]').count():act('clearPick')
 raise AssertionError(('no pair selectable',id,box,line))
if __name__=='__main__':
 with sync_playwright()as pc:
  for gpu in [False,True]:
   b=launch(pc,gpu);name='solid-'+('WebGL' if gpu else 'CPU')
   t=page(b,1024,600,force_webgl=gpu);t.set_default_timeout(38000)
   checks=[];errors=[]
   t.on('pageerror',lambda e:errors.append(str(e)))
   for id in data:
    if not id.startswith('lab/solid/'):continue
    x=read_model(id,t,name,gpu)
    print(name,id,x['measured'],flush=True);checks.append(x)
    (directory/(name+'.json')).write_text(json.dumps(dict(browser=b.version,checks=checks,errors=errors),ensure_ascii=False,indent=2))
   b.close();assert not errors
