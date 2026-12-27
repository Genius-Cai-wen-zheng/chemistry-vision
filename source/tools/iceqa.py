"""Live ice views and on/off controls. Validates real canvases in a browser."""
from tools.screens import *
from PIL import ImageStat,ImageChops
from io import BytesIO
def photo(t,kind,index):
 s=t.locator('.screenArea')
 raw=s.screenshot(timeout=50000)
 im=Image.open(BytesIO(raw)).convert('RGB')
 im.save('work/ice-'+kind+'-'+str(index)+'.png')
 return im
def test(b,mode):
 t=page(b,1366,768,force_webgl=mode=='WebGL');t.set_default_timeout(60000)
 t.goto(url+'#lab/solid/ice-Ih')
 t.wait_for_selector('#scene0[data-engine='+mode+']')
 click=lambda a:t.locator('[data-act="'+a+'"]').first.tap()
 imgs=[photo(t,mode,1)]
 for i,act in enumerate(['mv:links','mv:links','repeat:2','mv:links','mv:links','repeat:1'],2):
  click(act);t.wait_for_timeout(220)
  imgs.append(photo(t,mode,i))
 delta=lambda i,j:sum(ImageStat.Stat(ImageChops.difference(imgs[i-1],imgs[j-1])).mean)/3
 diffs=[round(delta(i,j),3)for i,j in [(1,2),(1,3),(1,4),(4,5),(4,6),(1,7)]]
 print(mode,diffs,flush=True)
 assert diffs[0]>.1 and diffs[2]>2 and diffs[3]>.1 and max(diffs[j]for j in [1,4,5])<.08
 click('sources')
 for text in ('100 K','占据率','平均结构','a = b = 4.497479 Å','c = 7.322382 Å','α = β = 90°','γ = 120°'):
  assert text in t.locator('#modal').inner_text(),text
 t.close()
if __name__=='__main__':
 with sync_playwright()as p:
  for gpu in (False,True):
   b=launch(p,gpu)
   test(b,'WebGL'if gpu else 'Canvas')
   b.close()
