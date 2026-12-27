"""Use genuine browser file choosers on the human-facing local GUI. No renderer hooks."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from export import sha,need,save,now
import sys,json
model,ppt,glb,out=(Path(v)for v in sys.argv[1:]);out.mkdir()
r=dict(start=now(),files={v.name:sha(v)for v in (model,ppt,glb)},script=sha(Path(__file__)),external=[],errors=[],captures=[])
with sync_playwright()as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage'],headless=True)
 p=b.new_page(offline=True,has_touch=True,locale='zh-CN',viewport={'width':1024,'height':600})
 r['browser']='Chromium '+b.version;r['offline']=p.evaluate('!navigator.onLine')
 p.set_default_timeout(17000)
 p.on('request',lambda req:r['external'].append(req.url[:90])if req.url.startswith(('http:','https:'))else None)
 p.on('pageerror',lambda err:r['errors'].append(str(err).splitlines()[0][:150]))
 def shot(label):
  p.wait_for_timeout(350);file=label+'.jpg';p.screenshot(path=out/file,type='jpeg',quality=72)
  q=p.locator('#modal[open]')
  item=dict(name=label,image=file,body=(q if q.count()else p.locator('body')).inner_text()[:900],buttons=(q if q.count()else p).locator('[data-act]:visible').evaluate_all('els=>els.map(e=>[e.dataset.act,e.innerText,Array.from([e.getBoundingClientRect().x,e.getBoundingClientRect().y,e.offsetWidth,e.offsetHeight])])'))
  r['captures'].append(item);save(out/'actual.json',r)
  print(label,item['body'].replace('\n',' ')[:170],flush=True)
 def tap(act):p.locator('[data-act="'+act+'"]:visible').first.tap()
 def pick(f):
  with p.expect_file_chooser()as chooser:tap('meshPick')
  chooser.value.set_files(f.resolve());p.wait_for_function("()=>document.querySelector('#meshTitle')?.innerText=== "+json.dumps(f.name)+"&& !document.querySelector('#meshStatus')?.innerText.includes('正在')")
  p.wait_for_timeout(300)
 p.goto(model.resolve().as_uri());p.wait_for_selector('main[data-visual]');shot('start');tap('fileInfo');shot('save')
 p.get_by_text('查看网格',exact=True).first.tap();shot('default')
 pick(ppt);shot('pptx')
 if p.locator('[data-act="meshRow:0"]').count():p.locator('.meshList [data-act]').last.tap();shot('last')
 pick(glb);shot('glb')
 if p.locator('.meshStage canvas').count():tap('meshView:near');shot('near');tap('meshView:home');shot('reset')
 b.close()
r['end']=now();save(out/'actual.json',r)
