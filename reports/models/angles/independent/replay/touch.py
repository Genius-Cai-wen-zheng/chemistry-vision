from ui import *
OUT=RUN/'touch.jsonl'
def report(t,tag,screen=False):
 ob=t.snap()
 cont=t.g.evaluate("""()=>{const el=audit.by('angleLook:front')||audit.by('mv:measure');let e=el,chain=[];while(e){let s=getComputedStyle(e);if(e.scrollHeight>e.clientHeight+1||e.scrollWidth>e.clientWidth+1)chain.push([e.tagName,e.className,s.overflowX,s.overflowY,e.scrollLeft,e.scrollTop,e.clientWidth,e.clientHeight,e.scrollWidth,e.scrollHeight]);e=e.parentElement}return chain}""")
 print(tag,ob['txt'][-117:].replace('\n',' '),[[o['hash'],o['proj'],o['box'][2:]] for o in ob['models']],'hit',[(k,v[4]) for k,v in ob['controls'].items() if k.startswith('angle') or k in ('mv:measure','mv:focus')],cont[:2],flush=True)
 slim(OUT,{'tag':tag,'chain':cont,'state':ob,'errors':t.err.copy(),'motion_frames':len(ob['history'])})
 if screen:t.screen('touch-'+tag)
 return ob
def gesture(c,t,A,B,cancel=False):
 def ev(typ,pts):
  c.send("Input.dispatchTouchEvent",dict(type=typ,touchPoints=[dict(x=int(x),y=int(y),id=i+1,radiusX=3,radiusY=3,force=.65) for i,(x,y) in enumerate(pts)]))
 ev('touchStart',A)
 for j in range(1,10):
  t.pause(30);ev('touchMove',np.array(A)+(np.array(B)-np.array(A))*j/9)
 t.pause(170);ev('touchCancel' if cancel else 'touchEnd',[])
def direct(t,a,dt=50):
 box=t.g.evaluate("a=>audit.box(audit.by(a))",a)
 if box:
  x,y,w,h=box;t.g.touchscreen.tap(x+w/2,y+h/2);t.pause(dt)
def reset(t,k='mol/CH4',ids=[3,1,5]):
 t.set(k)
 if t.proj()!='orthographic':t.act('mv:projection')
 if 'chosen' not in t.g.locator('[data-act="mv:measure"]').first.get_attribute('class'):t.act('mv:measure')
 stable(t,155);t.pick(k,ids,verbose=True);stable(t,150)
def run(t):
 c=t.g.context.new_cdp_session(t.g);slim(OUT,t.meta)
 reset(t)
 t.g.set_viewport_size(dict(width=667,height=375));stable(t,260);report(t,'landscape-before',True)
 gesture(c,t,[(6,314)],[(6,172)]);stable(t,380);report(t,'landscape-after',True)
 if t.live('angleLook:front'):
  direct(t,'angleLook:front');stable(t,680);report(t,'landscape-front',True)
 t.g.set_viewport_size(dict(width=1280,height=800));stable(t,220);reset(t)
 init=report(t,'rapid-initial')
 for role in ('front','side','back'):direct(t,'angleLook:'+role,52)
 stable(t,900);x=report(t,'rapid-return',True);print('same',init['models'][0]['hash']==x['models'][0]['hash'])
 direct(t,'angleLook:side',60);gesture(c,t,[(467,323)],[(528,363)]);stable(t,820);report(t,'drag-interrupt',True)
 direct(t,'angleLook:back');stable(t,760);report(t,'drag-return')
 direct(t,'angleLook:front',55);gesture(c,t,[(421,330),(533,330)],[(397,330),(566,330)]);stable(t,780);report(t,'pinch-interrupt',True)
 direct(t,'angleLook:back');stable(t,755);report(t,'pinch-return')
 direct(t,'angleLook:side',30);gesture(c,t,[(445,320)],[(500,334)],True);stable(t,840);report(t,'cancel')
 direct(t,'angleLook:front');direct(t,'clearPick');stable(t,820);report(t,'clear',True)
 reset(t);direct(t,'angleLook:side');direct(t,'mv:reset');stable(t,810);report(t,'reset')
 reset(t);direct(t,'angleLook:front');t.act('model:H2O');stable(t,830);report(t,'replace')
 reset(t);direct(t,'angleLook:front');direct(t,'mv:measure');stable(t,830);report(t,'toggle')
 t.act('mv:compare');t.act('other:H2O');stable(t,200)
 if t.proj()!='orthographic':t.act('mv:projection')
 if 'chosen' not in t.g.locator('[data-act="mv:measure"]').first.get_attribute('class'):t.act('mv:measure')
 stable(t,230);report(t,'pair0')
 for i in range(2):
  if i:t.act('syncPair')
  stable(t,150);t.pick('mol/H2O',[2,1,3],1,True);stable(t,150);report(t,'pair'+str(i)+'-ready')
  for d in ('front','side','back'):
   direct(t,'angleLook:'+d);stable(t,770);report(t,'pair'+str(i)+'-'+d,d=='side')
  if t.live('clearPick'):t.act('clearPick')
  stable(t,160)
 t.pick('mol/CH4',[3,1,5],0,True);stable(t,120);report(t,'pair-left')
 direct(t,'angleLook:front',35);t.act('mv:compare');stable(t,850);report(t,'pair-exit')
 print('errors',t.err)
if __name__=='__main__':
 input_sha()
 OUT.write_text('')
 with sync_playwright() as p:
  t=Device(p,1280,800,touch=True)
  try:run(t)
  finally:t.close()
