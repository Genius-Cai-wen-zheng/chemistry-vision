"""Use touch taps at the normal GLB scale entirely inside small landscape viewports."""
from ui import *
from choose import points
out=RUN/'small.jsonl'
def status(t,tag,screen=False):
 x=t.snap();x['tag']=tag;x['errors']=t.err.copy()
 print(tag,[v['box'] for v in x['models']],x['txt'].split('测量')[0][-100:].replace('\n',' '),flush=True)
 slim(out,x)
 if screen:t.screen('small-'+tag)
 return x
def test(t,w,h):
 if t.g.viewport_size!={'width':w,'height':h}:
  t.g.set_viewport_size(dict(width=w,height=h));t.g.reload(wait_until='domcontentloaded',timeout=120000);stable(t,180)
 for k,ids,idx in [('mol/CH4',[3,1,5],0),('mol/H2O',[2,1,3],1)]:
  tag=f'{w}-{h}-'+('pair' if idx else 'single')
  if idx:t.act('mv:compare');t.act('other:H2O');stable(t,160)
  if t.proj()!='orthographic':t.act('mv:projection')
  if 'chosen' not in t.g.locator('[data-act="mv:measure"]').first.get_attribute('class'):t.act('mv:measure')
  stable(t,220);x=status(t,tag+'-start')
  for i in ids:
   o=x['models'][idx];xy=points(instance(k),o)[i-1];t.tap(*xy);stable(t,65)
   x=status(t,tag+'-pick'+str(i),i==ids[-1])
  for d in ['front','side','back']:
   if not t.live('angleLook:'+d):print('MISS',tag,d);break
   t.act('angleLook:'+d,0);stable(t,755);status(t,tag+'-'+d,d=='side')
if __name__=='__main__':
 input_sha()
 if '--append-667' in sys.argv:
  out.write_text('\n'.join(out.read_text().splitlines()[:15])+'\n')
  sizes=[(667,375)]
 else:
  out.write_text('');sizes=[(568,320),(667,375)]
 with sync_playwright() as p:
  for w,h in sizes:
   t=Device(p,w,h,touch=True)
   if not out.stat().st_size:slim(out,t.meta)
   try:test(t,w,h)
   finally:t.close()
