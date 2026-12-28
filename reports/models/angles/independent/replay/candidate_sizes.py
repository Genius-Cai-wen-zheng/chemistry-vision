from ui import *
input_sha()
def view(t,w,h):
 t.g.set_viewport_size(dict(width=w,height=h));stable(t,210)
def sizes(t,k,ids,tag,idx=0):
 out=RUN/(tag+'.jsonl');out.write_text('');slim(out,t.meta)
 if t.proj()!='orthographic':t.act('mv:projection')
 if 'chosen' not in t.g.locator('[data-act="mv:measure"]').first.get_attribute('class'):t.act('mv:measure')
 stable(t,180)
 t.pick(k,ids,idx,True)
 stable(t,160)
 pre=t.snap()
 if 'angleLook:front' not in pre['controls']:
  print('FAILED SETUP',tag,pre['txt']);t.screen(tag+'-setup');slim(out,pre);return
 for w,h in [(375,667),(320,568),(360,640),(390,844),(568,320),(667,375),(844,390),(1024,600),(1280,720),(1366,768),(1920,1080),(3840,2160)]:
  view(t,w,h)
  x=t.snap();shots={'initial':x}
  print(tag,w,h,'canvas',[[o['w'],o['h']] for o in x['models']],'buttons',[(a,b[4],b[3]) for a,b in x['controls'].items() if a.startswith('angle') or a=='clearPick'],flush=True)
  if w in (320,375,568,667,844,1920) or not all(t.live('angleLook:'+v) for v in ['front','side','back']):t.screen(tag+f'-{w}-{h}')
  if w in (320,375,568,667,1280,1920):
   for d in ['front','side','back']:
    a='angleLook:'+d
    if not t.live(a):print('MISS',tag,w,h,d);break
    t.act(a,0);stable(t,770);y=t.snap();shots[d]=y
    print(' ',d,[(o['hash'],o['proj']) for o in y['models']],y['txt'].split('空间角')[-1][:8],flush=True)
    if w in (375,568,667,1280) and d=='side':t.screen(tag+f'-{w}-{h}-side')
  slim(out,{'tag':tag,'w':w,'h':h,**shots,'errors':t.err.copy()})
  if 'angleLook:front' not in x['controls']:break
 view(t,1280,800)
with sync_playwright() as p:
 t=Device(p,1280,800,touch=True)
 try:
  sizes(t,'mol/CH4',[3,1,5],'single')
  t.act('mv:compare');t.act('other:H2O');stable(t,160)
  sizes(t,'mol/H2O',[2,1,3],'pair',1)
 finally:t.close()
