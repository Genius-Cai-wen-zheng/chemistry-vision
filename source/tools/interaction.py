from tools.screens import *
import json,zipfile,re,time
url=os.getenv("URL",url)
with sync_playwright() as p:
 b=launch(p)
 t=page(b,int(os.getenv('W',1366)),int(os.getenv('H',768)))
 t.set_default_timeout(6500)
 errs=[];t.on('pageerror',lambda e:errs.append(str(e)))
 def hit(n,slot=0):
  t.locator(f'[data-act="{n}"]').nth(slot).tap()
  t.wait_for_timeout(100)
 def goto(name):
  t.goto(url+'#'+name);t.wait_for_timeout(220)
 def snap(name):
  shoot(t,'ui'+name,250)
 def items():
  return json.loads(t.evaluate('localStorage.getItem("chem1:materials-v1")') or '{}').get('list',[])
 def getcart():
  with t.expect_download() as wait:hit('saveCart')
  dest=Path('work/CartQA.json'); wait.value.save_as(dest)
  data=json.loads(dest.read_text())
  assert len(data['list'])==len(items())
  return dest
 goto('prep/422')
 hit('kimiHelp:422');snap('kimi')
 hit('kExample');assert '氨' in t.input_value('#kIdea')
 hit('questionPreview');assert '尚未启用' in t.inner_text('.modalBody');hit('close')
 hit('stepMore:1');snap('step')
 t.locator('.expStep').nth(1).locator('[data-act^="page:"]').tap()
 t.wait_for_selector('.readFrame img');snap('book')
 hit('togglePage');snap('text');hit('togglePage');hit('maskPage');hit('rzoom:1');snap('curtain')
 t.locator('.rRail [data-act^="pageCollect"]').tap();hit('close')
 hit('collectLesson:422')
 hit('plateGallery')
 t.fill('#findPlate','带电橡胶棒')
 t.wait_for_selector('[data-act="bankView:B4-P57#1"]')
 assert t.locator('.plateTile .plateMain').first.get_attribute('data-act')=='bankView:B4-P57#1'
 hit('bankView:B4-P57#1');t.wait_for_selector('.placedImage img');snap('polar')
 hit('selectPlate');hit('plateZoom:1');hit('plateZoom:0');hit('close')
 goto('lab/mol/H2O/NH3')
 hit('screenCollect');hit('saveCurrent')
 assert len(items())==4,items()
 hit('cartNote:3');t.fill('#cartNote','键角以书中采用值为准');hit('noteYes');hit('cartUp:3')
 assert items()[2]['note'].startswith('键角')
 t.fill('#cartTitle','极性与空间结构')
 f=getcart();snap('cart')
 hit('clearCart');hit('cartWipe');assert not items()
 with t.expect_file_chooser()as chooser:hit('readCart')
 chooser.value.set_files(f);t.wait_for_selector('.cartRow')
 assert len(items())==4
 hit('cartKimi');assert '收录 4 项' in t.inner_text('.kRef');hit('showCart')
 if t.locator('body[data-local]').count():
  with t.expect_response('**/api/materials',timeout=40000) as r:hit('cartExport')
  d=r.value.json();assert r.value.ok and len(d['materials'])==4,d
  print('Export to',d['folder']);t.wait_for_function('() => document.querySelector(".cartStatus").innerText.includes("已导出")');snap('files')
 else:
  hit('cartExport');assert '03-打开本机' in t.inner_text('.modalBody')
 hit('close')
 goto('prep/422/topic')
 t.locator('[data-act^="themeDetail:"]').first.tap()
 if t.locator('[data-act^="themeUse:"]').count():t.locator('[data-act^="themeUse:"]').first.tap()
 hit('close')
 goto('graph/422')
 hit('pathsFor');hit('pathsList:all');hit('thread:0')
 hit('makeThread:0');snap('route')
 assert len(items())>=11
 assert not errs,errs
 print('Touch classroom collection and guide PASS',len(items()))
 b.close()
