"""Tap the files from model settings. Compare each download to the indexed asset."""
from tools.screens import *
import json,hashlib
from urllib.parse import urlsplit
from playwright.sync_api import expect
out=Path('work/downloads');out.mkdir(exist_ok=True)
catalog={x['id']:x for x in json.loads(Path('dist/data/library.json').read_bytes())['assets']}
by_key={x['key']:x['id'] for x in catalog.values()}
cases=['mol/CH4','mol/C6H6','mol/CH4/NH3','mol/CO2/H2O','mol/alanineS/alanineR','solid/NaCl','cloud/3d_z²']
report=[];errors=[]
def check(t,route,w,stock=False):
 t.goto(url+'#lab/'+route)
 expected=['lab/'+route.split('/')[0]+'/'+m for m in route.split('/')[1:]]
 t.wait_for_function("id=>document.querySelector('main')?.dataset.visual===id",arg='lab/'+route)
 t.locator('[data-act="sources"]').first.tap()
 t.wait_for_selector('.labFiles')
 t.wait_for_timeout(140)
 bad=t.evaluate("""()=>[...document.querySelectorAll('.labFiles,.labFiles *')].filter(e=>e.offsetWidth&&e.scrollWidth-e.clientWidth>2).map(e=>e.tagName)""")
 if bad:errors.append([w,route,'overflow',bad])
 rows=[]
 for a in t.locator('.labFiles a').all():
  href=a.get_attribute('href');file=Path('dist',href)
  mid=by_key[file.stem]
  assert file.is_file(),file
  rect=a.bounding_box()
  if not rect or min(rect['width'],rect['height'])<43.99:errors.append([w,route,'size',rect])
  with t.expect_download(timeout=30000)as job:a.tap()
  d=job.value
  data=d.path().read_bytes()
  assert data==file.read_bytes() and d.suggested_filename.endswith(file.suffix)
  if file.suffix=='.glb': assert data.startswith(b'glTF')
  if file.suffix=='.mp4': assert data[4:8]==b'ftyp'
  rows.append(dict(id=mid,kind=file.suffix,file=file.name,length=len(data),sha256=hashlib.sha256(data).hexdigest()))
 assert [r['id']for r in rows if r['kind']=='.glb']==[x for x in expected if catalog[x]['kind']!='cloud']
 wanted='lab/'+route
 should=[wanted] if 'mp4' in catalog.get(wanted,{}).get('formats',[]) else [k for k in expected if 'mp4'in catalog[k]['formats']]
 assert [r['id']for r in rows if r['kind']=='.mp4']==should,(route,should,rows)
 if w==1366 or route=='mol/CH4/NH3':t.screenshot(path=out/f'{w}-{route.replace("/","-")}.png')
 report.append(dict(route=route,width=w,files=rows))
 print(route,w,len(rows),flush=True)
 t.locator('dialog [data-act="close"]').first.tap()
with sync_playwright()as api:
 b=launch(api,False)
 for w,h in [(1366,768),(1024,600),(3840,2160)]:
  t=page(b,w,h)
  t.set_default_timeout(25000)
  t.on('pageerror',lambda e:errors.append(str(e)))
  t.on('console',lambda e:errors.append(e.text[:140])if e.type=='error'else None)
  for route in cases if w==1366 else ['mol/CH4/NH3','solid/NaCl']:
   check(t,route,w)
  if w==1366:
   t.goto(url+'#prep/422')
   t.locator('button[data-act="browseAssets"]').first.tap()
   for q,i in [('溴乙烷 水解 乙醇',55),('溴乙烷 消去 乙烯',56),('乙醇 催化氧化 乙醛',2),('C₂H₅Br、水解、CH₃CH₂OH',55)]:
    t.fill('#assetQ',q)
    expect(t.locator('#assetList [data-act^="stockLook:"]').first).to_have_attribute('data-act','stockLook:demos/organic/'+str(i))
    print(q,i,flush=True)
  t.context.close()
 b.close()
(out/'results.json').write_text(json.dumps(dict(checks=report,errors=errors),ensure_ascii=False,indent=1))
assert not errors,errors
