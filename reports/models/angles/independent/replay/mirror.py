from ui import *
import touch
from touch import direct,report,gesture
def measure(t):
 if t.proj()!='orthographic':t.act('mv:projection')
 if 'chosen' not in t.g.locator('[data-act="mv:measure"]').first.get_attribute('class'):t.act('mv:measure')
 stable(t,180)
def seq(t):
 c=t.g.context.new_cdp_session(t.g)
 t.set('mol/halogenS');t.act('mv:compare')
 if not t.g.locator('[data-act="other:halogenR"]').count():t.g.locator('input:visible').last.fill('R-溴氯氟甲烷')
 t.act('other:halogenR');measure(t)
 report(t,'mirror-initial',True)
 for i in (0,1):
  if i:t.act('syncPair')
  stable(t,160)
  for j,k in enumerate(['mol/halogenS','mol/halogenR']):
   tag=f'mirror-{i}-{j}-'
   if t.live('clearPick'):direct(t,'clearPick',200)
   t.pick(k,[1,4,2],j,True);stable(t,200);before=report(t,tag+'before')
   for d in ['front','side','front','side','back']:direct(t,'angleLook:'+d,40)
   stable(t,740);x=report(t,tag+'rapid')
   print('rapid equality',[(a['hash']==b['hash']) for a,b in zip(before['models'],x['models'])])
   direct(t,'angleLook:side',44);stable(t,750);x=report(t,tag+'side',i==1)
   print('side change',[(a['hash']!=b['hash']) for a,b in zip(before['models'],x['models'])])
   direct(t,'angleLook:back',30);stable(t,730);x=report(t,tag+'back')
   print('back equality',[(a['hash']==b['hash']) for a,b in zip(before['models'],x['models'])])
  if t.live('clearPick'):direct(t,'clearPick',120)
 t.pick('mol/halogenS',[1,4,2],0,True)
 right=t.points('mol/halogenR',1);direct(t,'angleLook:side',35);t.tap(*right[0]);stable(t,880);report(t,'mirror-cross',True)
 if t.live('clearPick'):direct(t,'clearPick')
 t.act('mv:reset');measure(t);t.pick('mol/halogenR',[1,4,2],1,True)
 direct(t,'angleLook:front',50);gesture(c,t,[(626,313),(748,339)],[(604,301),(766,349)]);stable(t,830);report(t,'mirror-pinch',True)
 direct(t,'angleLook:back',55);stable(t,840);report(t,'mirror-pinch-back',True)
 print('errors',t.err)
if __name__=='__main__':
 input_sha()
 touch.OUT=RUN/'mirror.jsonl';touch.OUT.write_text('')
 with sync_playwright() as p:
  t=Device(p,1280,800,touch=True);slim(touch.OUT,t.meta)
  try:seq(t)
  finally:t.close()
