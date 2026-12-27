"""Touch the real lesson dialog and verify local downloads, sample and clipboard."""
from tools.screens import *
import hashlib,json
from urllib.parse import urljoin
from playwright.sync_api import expect
out=Path("work/lesson-dialog")
out.mkdir(parents=True,exist_ok=True)
errors=[]; rows=[]
with sync_playwright()as p:
 b=launch(p,False)
 for w,h in [(1366,768),(1280,720),(1024,768),(1920,1080),(3840,2160),(820,1024),(480,820)]:
  t=page(b,w,h);t.set_default_timeout(18000)
  t.context.grant_permissions(['clipboard-write','clipboard-read'])
  t.on('pageerror',lambda e:errors.append(str(e)))
  t.goto(url+'#prep/422')
  def tap(key):
   t.locator(f'[data-act="{key}"]').first.tap()
  tap('kimiHelp:422')
  t.wait_for_selector('.lessonSample')
  t.wait_for_timeout(120)
  d=t.evaluate("""() => {
    const m=document.querySelector('.kimiInfo .modalBody')
    return {x:m.scrollWidth-m.clientWidth,y:m.scrollHeight-m.clientHeight,
      bad:[...m.querySelectorAll('button,a.btn,textarea')].filter(b=>b.offsetWidth&& (Math.min(b.offsetHeight,b.offsetWidth)<44||b.scrollWidth>b.clientWidth+2)).map(b=>[b.innerText,b.offsetWidth,b.offsetHeight])}
  }""")
  print(w,h,d,flush=True);rows.append(dict(w=w,h=h,**d))
  if d['bad'] or d['x']>2 or w>=1024 and d['y']>2: errors.append([w,h,d])
  t.screenshot(path=str(out/f'{w}.png'))
  tap('kExample')
  assert '氨' in t.input_value('#kIdea')
  tap('copyKimi')
  t.wait_for_function("async()=> (await navigator.clipboard.readText()).includes('氨')")
  tap('copyInstall')
  t.wait_for_function("async()=> (await navigator.clipboard.readText()).includes('github.com')")
  text=t.evaluate('navigator.clipboard.readText()')
  assert text.splitlines()[-1]=='https://github.com/Genius-Cai-wen-zheng/chemistry-vision',repr(text)
  if w==1366:
   for link in t.locator('.lessonSample a').all():
    fn=link.get_attribute('href');dest=urljoin(url,fn)
    data=Path('dist',fn).read_bytes()
    digest=hashlib.sha256(data).hexdigest()
    r=t.request.get(dest)
    assert r.status==200 and hashlib.sha256(r.body()).hexdigest()==digest,(fn,r.status)
    if link.get_attribute('download'):
     with t.expect_download()as job:link.tap()
     actual=job.value.path().read_bytes()
     assert actual==data
    if fn.endswith('.html'):
     with t.expect_popup()as lesson:link.tap()
     pg=lesson.value;pg.wait_for_load_state()
     pg.wait_for_function("document.body.innerText.includes('空间结构')")
     pg.screenshot(path=str(out/'example.png'));pg.close()
    if fn.endswith('.pdf'):assert r.headers['content-type'].startswith('application/pdf')
    print(fn,len(data),digest[:12],r.headers['content-type'],flush=True)
  tap('questionPreview')
  expect(t.locator('dialog[open]')).to_contain_text('已预留个人题库目录')
  t.context.close()
 b.close()
(out/'report.json').write_text(json.dumps(dict(errors=errors,rows=rows),ensure_ascii=False,indent=2))
assert not errors,errors
