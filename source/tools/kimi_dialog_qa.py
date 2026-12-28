"""Touch the classroom sample, its direct page link and the install-only clipboard."""
from tools.screens import *
from tools.inlineqa import state
import hashlib,json
from urllib.parse import urljoin,urldefrag
from playwright.sync_api import expect
out=Path("work/lesson-dialog")
out.mkdir(parents=True,exist_ok=True)
errors=[];rows=[];files=[]
# Check the served bundle too. Hiding the old task forms would leave the
# same clipboard workflows reachable from panels other than this one.
retired=('copyKimi','kExample','#kIdea','cartKimi','cartText','mineAsk',
         'mineNewAsk','meAsk','mineIdea','mineSend','复制给 Kimi','复制取材说明',
         '交给 Kimi','read_visual','export_materials','save_personal_material')
bundle=Path('dist/app.js').read_bytes()
matches={k:bundle.count(k.encode()) for k in (*retired,'复制安装请求')}
assert not any(matches[k] for k in retired) and matches['复制安装请求']==1,matches
print('Install only, no task prompts in app.js',hashlib.sha256(bundle).hexdigest(),flush=True)
expected={'examples/polarity.html','examples/polarity.html#p4','examples/plan.docx',
          'examples/preview.pdf','examples/powerpoint.zip'}
with sync_playwright()as p:
 b=launch(p,False)
 for w,h in [(1366,768),(1280,720),(1024,768),(1920,1080),(3840,2160),(820,1024),(480,820)]:
  t=page(b,w,h);t.set_default_timeout(18000)
  t.context.grant_permissions(['clipboard-write','clipboard-read'])
  t.on('pageerror',lambda e:errors.append(str(e)))
  t.goto(url+'#prep/422')
  def tap(key):
   t.locator(f'[data-act="{key}"]').first.tap()
  if w==1366:assert t.request.get(urljoin(url,'app.js')).body()==bundle
  expect(t.locator('[data-act="kimiHelp:422"]')).to_have_text('样课与安装')
  tap('kimiHelp:422')
  t.wait_for_selector('.lessonSample')
  assert not t.locator('.kimiInfo :is(textarea,input,select,[data-act="copyKimi"],[data-act^="kScope:"])').count()
  links=t.locator('.lessonSample a').all()
  assert len(links)==len(expected) and {a.get_attribute('href') for a in links}==expected
  t.locator('.sampleModel img').evaluate('img=>img.decode()')
  t.wait_for_timeout(120)
  d=t.evaluate("""() => {
    const m=document.querySelector('.kimiInfo .modalBody')
    return {x:m.scrollWidth-m.clientWidth,y:m.scrollHeight-m.clientHeight,
      bad:[...m.querySelectorAll('button,a.btn')].filter(b=>!b.offsetWidth||Math.min(b.offsetHeight,b.offsetWidth)<44||b.scrollWidth>b.clientWidth+2).map(b=>[b.innerText,b.offsetWidth,b.offsetHeight])}
  }""")
  print(w,h,d,flush=True);rows.append(dict(w=w,h=h,**d))
  if d['bad'] or d['x']>2 or w>=1024 and d['y']>2: errors.append([w,h,d])
  t.screenshot(path=str(out/f'{w}.png'))
  tap('copyInstall')
  expect(t.locator('#notify')).to_have_text('已复制到剪贴板')
  text=t.evaluate('navigator.clipboard.readText()')
  assert text.splitlines()[-1]=='https://github.com/Genius-Cai-wen-zheng/chemistry-vision',repr(text)
  assert all(k in text for k in ('AGENTS.md','--work-only','安装','验证'))
  if w==1366:
   for link in links:
    href=link.get_attribute('href')
    fn,frag=urldefrag(href)
    data=Path('dist',fn).read_bytes()
    digest=hashlib.sha256(data).hexdigest()
    r=t.request.get(urljoin(url,fn))
    assert r.status==200 and hashlib.sha256(r.body()).hexdigest()==digest,(fn,r.status)
    details=dict(href=href,bytes=len(data),sha256=digest,contentType=r.headers['content-type'])
    if link.get_attribute('download'):
     with t.expect_download()as job:link.tap()
     actual=job.value.path().read_bytes()
     assert actual==data
     details['download']=job.value.suggested_filename
    if fn.endswith('.html'):
     with t.expect_popup()as lesson:link.tap()
     pg=lesson.value;pg.wait_for_load_state()
     model='lab/mol/CH4' if frag else 'lab/mol/H2O'
     assert pg.locator('#counter').inner_text().startswith('04' if frag else '01')
     expect(pg.locator('body')).to_contain_text('转动甲烷' if frag else '空间结构')
     frame=pg.locator('#page iframe').element_handle().content_frame()
     frame.locator(f'main[data-visual="{model}"] .inlineTools').wait_for()
     frame.locator('canvas').first.wait_for()
     details['model']=model
     pg.screenshot(path=str(out/('example-p4.png' if frag else 'example.png')))
     if frag:
      # Prove the deep link reaches a live scene, with no external preparation.
      turns={}
      for command in ('initial','left','in','reset'):
       if command!='initial':frame.locator(f'[data-act="mini:{command}"]').tap()
       view=state(frame)
       assert view['id']==model and not view['issue'] and len(view['views'])==1,view
       shot=view['views'][0]
       assert shot['filled']>45,shot
       turns[command]=shot
       if command=='left':pg.screenshot(path=str(out/'example-p4-left.png'))
      assert len({v['k'] for v in turns.values()})==3 and turns['reset']['k']==turns['initial']['k'],turns
      details['canvas']=turns
     pg.close()
    if fn.endswith('.pdf'):assert r.headers['content-type'].startswith('application/pdf')
    print(href,len(data),digest[:12],r.headers['content-type'],flush=True)
    files.append(details)
  tap('questionPreview')
  expect(t.locator('dialog[open]')).to_contain_text('已预留个人题库目录')
  t.context.close()
 b.close()
(out/'report.json').write_text(json.dumps(dict(errors=errors,rows=rows,files=files,appSHA=hashlib.sha256(bundle).hexdigest(),labels=matches),ensure_ascii=False,indent=2))
assert not errors,errors
