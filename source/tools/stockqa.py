from tools.screens import *
import json
with sync_playwright()as p:
 b=launch(p,False)
 t=page(b,int(os.getenv('W',1366)),int(os.getenv('H',768)))
 t.set_default_timeout(6800)
 errors=[]
 t.on('pageerror',lambda e:errors.append(str(e)))
 def hit(key):
  t.locator(f'button[data-act="{key}"]').first.tap()
  t.wait_for_timeout(100)
 def snap(name):
  shoot(t,os.getenv('NAME','stock')+name,240)
  overflow=t.evaluate("""()=>Array.from(document.querySelectorAll('#modal, #modal *')).filter(x=>x.offsetWidth>0&&x.clientWidth+4<x.scrollWidth&&!x.matches('input,.truncate,.scroll')&&getComputedStyle(x).overflowX!=='auto').map(x=>[x.localName,x.className,x.scrollWidth-x.clientWidth])""")
  if overflow:print(name,'overflow',str(overflow)[:250],flush=True)
 t.goto(url+'#prep/422');hit('browseAssets');snap('first')
 t.select_option('#assetFormat','steps')
 t.fill('#assetQ','二氧化氮')
 target='explore/x3-no2'
 snap('no2');hit('stockLook:'+target);snap('info')
 hit('stockTab:steps');hit('stockPick:1');hit('stockPick:2');hit('stockPick:3');snap('step')
 hit('stockMove:1');hit('stockMove:-1')
 assert '新平衡' in t.inner_text('.stockCaption')
 hit('stockSelect');snap('collect')
 assert '含 3 张分步图'in t.inner_text('#cartItems')
 hit('mediaInfo:'+target+':cart');hit('stockTab:steps')
 assert t.locator('.stepTake.picked').count()==3
 with t.expect_download()as d:t.locator('a[download$=".svg"]').tap()
 d.value.save_as(Path('work')/'teststate.svg')
 assert 'svg' in Path('work/teststate.svg').read_text()[:200]
 hit('stockAt:11');snap('other')
 hit('stockSelect')
 if t.locator('body[data-local]').count():
  with t.expect_response('**/api/materials',timeout=40000)as r:hit('cartExport')
  result=r.value.json()
  assert r.value.ok and len(result['materials'][0]['steps'])==3,result
  print('export',result['folder'])
 hit('close');hit('plateGallery')
 t.fill('#findPlate','B1-P25#1');hit('bankView:B1-P25#1');hit('plateTable');snap('table')
 with t.expect_download() as d:hit('saveRows')
 tsv=Path('work/testrows.tsv');d.value.save_as(tsv)
 assert '101 kPa'in tsv.read_text(encoding='utf-8-sig')
 hit('addRows')
 print('UI recorded',errors)
 assert not errors
 b.close()

