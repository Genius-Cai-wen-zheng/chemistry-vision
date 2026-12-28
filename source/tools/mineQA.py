"""Actual touch/GUI flows in a temporary teacher profile, including branch/revert."""
from tools.personalqa import server,prepare,web,base,consultLocal
from tools.screens import *
import json,copy,tempfile
W,H=int(os.getenv('W',1366)),int(os.getenv('H',768))
name=os.environ.get('NAME','user')
def check(folder,url):
 errors=[];api=web(url)
 with sync_playwright()as p:
  b=launch(p)
  t=page(b,W,H);t.set_default_timeout(15000)
  t.on('pageerror',lambda e:errors.append(str(e)))
  t.on('console',lambda m:errors.append(m.text[:180]) if m.type=='error'and'422'not in m.text else None)
  t.context.grant_permissions(['clipboard-read','clipboard-write'])
  def hit(k):t.locator('[data-act="'+k+'"]').first.tap()
  def wait(k):t.wait_for_selector(k)
  def snap(k):
   shoot(t,name+k,220)
   x=t.evaluate("""()=>Array.from(document.querySelectorAll('#app, #app *, #modal[open], #modal[open] *')).filter(el=>el.offsetWidth>0&&el.scrollWidth>el.clientWidth+3&&!el.matches('input,textarea,.truncate,.scroll,svg,.ico,select')&&!['auto','scroll'].includes(getComputedStyle(el).overflowX)).map(el=>[el.localName,el.className,el.scrollWidth-el.clientWidth]).slice(0,6)""")
   print(k,'overflow',x,flush=True)
  def review(n):
   for i in range(n):
    nxt=t.locator('[data-act="auditNext"]:enabled')
    nxt.wait_for()
    t.wait_for_function('n=>document.querySelector(".auditMeter progress")?.value===n',arg=i+1)
    if i==0 and n>2:snap('Check')
    nxt.tap()
  def choose(msg):
   hit('mineChoose:on');review(8);t.check('#mineSources');t.fill('#mineReview',msg);hit('mineConfirm');wait('[data-act="mineExport"]')
  t.goto(url+'/#prep/322');wait('.prepTools');hit('personal');wait('.minePolicy');snap('Empty')
  consultLocal(api,base)
  result=api('save',base);orig=result['id']
  hit('mineRefresh');wait('[data-act="mineChoose:on"]');snap('Home')
  hit('mineStep:1');t.wait_for_function("document.querySelector('#mineStepLabel').textContent.includes('反应式')")
  hit('mineLarge');snap('Big');hit('close')
  hit('minePlay');wait('.mineStage iframe')
  f=t.frame_locator('.mineStage iframe');f.locator('.rx3-drawing').wait_for()
  assert '新平衡' in f.locator('.rx3-drawing').inner_text()
  f.locator('[data-act=studyCard]').tap();f.locator('.studyTitle').wait_for();snap('Stage');hit('close')
  assert not t.locator('[data-act="mineAsk"],[data-act="mineNewAsk"],#mineIdea').count()
  hit('mineTab:diff');hit('mineId')
  t.wait_for_function("async id=> (await navigator.clipboard.readText())===id",arg=orig)
  hit('mineTab:refs')
  choose('已核对平衡常数、压缩条件与反应式')
  hit('go:personal:style:'+orig);wait('#me-size');snap('Style')
  assert not t.locator('[data-act="meAsk"],#mineIdea').count()
  hit('meTheme:1');t.select_option('#me-layout','left');t.select_option('#me-ratio','4:3')
  t.fill('#me-reason','改为深色投影文字在左');t.fill('#me-verified',base['verified']);t.check('#me-checked')
  hit('mePreview')
  t.wait_for_function("document.querySelector('#me-status').textContent.includes('预览已更新')")
  snap('Styled')
  hit('meSave');review(5)
  wait('[data-act="mineChoose:on"]');new=t.url.split('/')[-1]
  assert new.startswith('CV-') and new!=orig
  hit('mineTab:diff');hit('mineCompare');wait('.mineCompare');snap('Compare');hit('close')
  d=api('read',dict(id=new));assert d['prior']['id']==orig and not d['contentChanged']
  choose('选择已核对的深色版本');hit('mineCart');wait('[data-cart-count]');t.wait_for_timeout(250);hit('screenCollect')
  wait('#modal[open]');assert new in t.inner_text('#modal');snap('Cart');hit('close')
  hit('mineExport');wait('.minePath');path=Path(t.inner_text('.minePath'))
  assert (path/'U01.svg').is_file() and (path/'U01-S02.png').is_file()
  hit('close');hit('mineHistory');wait('[data-act="mineOpen:'+orig+'"]')
  hit('mineOpen:'+orig);wait('[data-act="mineChoose:on"]');snap('History')
  choose('切回上版，在教室对照两版后采用')
  hit('mineTab:diff')
  assert '复核意见' in t.inner_text('#mineInfo') and '经 Kimi 转达' not in t.inner_text('#mineInfo')
  assert api('list',dict())['items'][0]['id']==orig
  hit('go:personal:edit:'+orig);wait('#me-summary');t.fill('#me-title','平衡移动的分步讲解');t.fill('#me-reason','调整讲解内容')
  t.fill('#me-verified',base['verified']);t.check('#me-checked');hit('meSave');review(5)
  wait('[data-act="mineChoose:on"]')
  assert '平衡移动的分步讲解'in t.inner_text('#mineSheet')
  hit('go:personal:new');wait('#me-title')
  t.fill('#me-title','我的新资料');t.fill('#me-group','备课');t.select_option('#me-lesson','322')
  t.fill('#me-summary',base['content']['summary']);t.fill('#me-scope',base['content']['scope'])
  t.fill('#me-row1-ref','B3-P66');t.fill('#me-row1-locator','表 2-2-4');t.fill('#me-row1-finding',base['evidence'][0]['finding'])
  t.fill('#me-reason','建立讲解卡');t.fill('#me-verified',base['verified'])
  t.check('#me-checked');hit('meSave');review(1)
  wait('[data-act="mineChoose:on"]');assert '我的新资料'in t.inner_text('#mineSheet')
  assert api('list',dict(allVersions=True))['total']==4
  t.goto(url+'/#personal/new/explore%2Fx3-no2%403');wait('.meViewport img')
  assert t.locator('.meViewport img').get_attribute('src').endswith('.s03.webp')
  snap('Step')
  t.goto(url+'/#personal/new/B3-P66%232');wait('.meViewport img');snap('Figure')
  t.goto(url+'/#personal/new/B3-P66');wait('.meViewport img');snap('Page')
  t.goto(url+'/#prep/322');wait('.prepTools');snap('Prep')
  b.close()
  assert not errors,errors
  print('PASS',W,H,'new, style, compare, edit, approve, switch, cart and export')
if __name__=='__main__':
 with tempfile.TemporaryDirectory(dir='work')as path:
  folder=Path(path).resolve();prepare(folder)
  with server(folder)as url:check(folder,url)

