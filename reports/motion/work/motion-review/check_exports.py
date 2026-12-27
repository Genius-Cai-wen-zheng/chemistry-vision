from tools.motion_steps import *
from tools.screens import url,page
import sys
from collections import Counter
to_test={k:assets['demos/'+k] for k in SCENES}
def steps(a):return json.loads((D/(a['key']+'.steps.json')).read_text())
def check_stock(p):
 b=launch(p,False);t=page(b,1440,900);t.set_default_timeout(15000)
 errors=[];t.on('pageerror',lambda e:errors.append(str(e)))
 def btn(action):return t.locator('button[data-act="'+action+'"]').first
 t.goto(url+'#prep/422');btn('browseAssets').click();t.select_option('#assetFormat','steps');t.select_option('#assetFilter','demo')
 ids=t.evaluate("""()=>Array.from(document.querySelectorAll('[data-act^="stockLook:demos/"]'),e=>e.dataset.act.split(':')[1])""")
 assert set(a['id'] for a in to_test.values())<=set(ids),ids
 totals=Counter();result=[]
 for key,a in to_test.items():
  seq=steps(a);assert a['stepCount']==len(seq)==len(SCENES[key]) and 'steps' in a['formats']
  btn('stockLook:'+a['id']).click();btn('stockTab:steps').click()
  assert t.locator('.stepRow').count()==len(seq)
  for i,entry in enumerate(seq,1):
   btn('stockAt:'+str(i)).click()
   details=t.locator('.stepRow.active').text_content()
   assert all(x in details for x in [entry['name'],entry['caption'],entry['explanation'],*(z['value']for z in entry['parameters'])]),(key,i,details)
   info=t.evaluate("""async()=>{
    const im=document.querySelector('.stockImage img');await im.decode()
    return [im.getAttribute('src'),im.naturalWidth,im.naturalHeight,...[...document.querySelectorAll('.stockFiles a[download]')].map(a=>a.getAttribute('href'))]
   }""")
   base='data/media/'+a['key']+('.s%02d'%i)
   expected=[base+'.webp']+([base+'.svg'] if 'svg'in a['formats']else [])
   assert info[0]==expected[0] and info[3:]==expected and info[1]>=2300 and info[2]>=1350,(key,i,info)
   for link in expected:
    with t.expect_download(timeout=15000)as token:t.locator('.stockFiles a[href="'+link+'"]').click()
    downloaded=token.value
    assert not downloaded.failure()
    assert downloaded.path().read_bytes()==(Path('dist')/link).read_bytes()
    totals[Path(link).suffix]+=1
   if i==len(seq)//2+1:
    t.screenshot(path=WORK/(key.replace('/','_')+'-library.png'))
   result.append([a['id'],i,entry['name'],info])
  btn('stockResume').click()
  print('library',a['id'],len(seq),dict(totals),flush=True)
 assert not errors,errors
 b.close()
 (WORK/'stock-results.json').write_text(json.dumps(result,ensure_ascii=False,indent=1))
def check_stage(p):
 b=launch(p);errors=[];results=[];folder=WORK/'export'
 for key,a in to_test.items():
  t=page(b,1440,900);t.set_default_timeout(20000)
  t.on('pageerror',lambda e:errors.append(str(e)))
  def hit(action):t.locator('button[data-act="'+action+'"]').first.click()
  seq=steps(a)
  references=json.loads((WORK/(key.replace('/','_')+'.seeks.json')).read_text())
  html=folder/(a['key']+'.html')
  t.set_content(html.read_text(),wait_until='load',timeout=90000)
  def check(i):
   selector=CONTROLS.get(key,'#trajAt')
   t.wait_for_selector(selector,state='attached')
   t.evaluate('()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)))')
   live=t.evaluate(READ_SCENE)
   entry=seq[i-1];ref=references[i-1]
   assert live==ref['scene'],(a['id'],i,live,ref['scene'])
   assert live['stats']==entry['stats'] and entry['input']==[[0,live['value']]]
   check_state(key,live['value'],live)
   if i==len(seq)//2+1:t.screenshot(path=WORK/(key.replace('/','_')+'-interactive.png'))
  check(1)
  for i,entry in enumerate(seq,1):
   hit('studyCard')
   if i>1:hit('studyPage:1')
   size=t.evaluate("""async()=>{const im=document.querySelector('.studyArt img');await im.decode();return [im.naturalWidth,im.naturalHeight]}""")
   assert size==references[i-1]['size']
   hit('studyRun');check(i)
   results.append(dict(id=a['id'],step=i,input=entry['input'],size=size))
  hit('initial');check(1)
  print('standalone',a['id'],len(seq),'readbacks, first step restored',flush=True)
  t.close()
 assert not errors,errors
 b.close()
 (WORK/'stage-results.json').write_text(json.dumps(results,ensure_ascii=False,indent=1))
if __name__=='__main__':
 with sync_playwright()as p:
  if 'stock'in sys.argv:check_stock(p)
  if 'stage'in sys.argv:check_stage(p)
