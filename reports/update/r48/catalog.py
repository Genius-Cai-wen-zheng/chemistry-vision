"""Exercise catalog anchors for the three new pages and their neighboring primary references."""
from pathlib import Path
from zipfile import ZipFile
from playwright.sync_api import sync_playwright
from export import now,sha,read,save,need
import tempfile,sys
def run(root,current):
 md=read(root/'new/export.json');out=root/'classroom/catalog';out.mkdir()
 r=dict(start=now(),script=sha(Path(__file__)),zip=sha(current),checks=[],errors=[],external=[])
 need(r['zip']==read(root/'classroom/delta.json')['new'],'随堂包版本不同')
 with sync_playwright()as pw,ZipFile(current)as z,tempfile.TemporaryDirectory(dir=out)as tmp:
  f=Path(tmp)/'课程总表.html';f.write_bytes(z.read(f.name))
  b=pw.firefox.launch(headless=True);r['browser']='Firefox '+b.version
  p=b.new_page(offline=True,has_touch=True,locale='zh-CN',viewport=dict(width=1366,height=768));p.set_default_timeout(12000)
  p.on('request',lambda req:r['external'].append(req.url[:90])if req.url.startswith(('http:','https:'))else None)
  p.on('pageerror',lambda err:r['errors'].append(type(err).__name__))
  p.goto(f.resolve().as_uri());r['offline']=p.evaluate('!navigator.onLine')
  p.locator('[data-type=assets]').tap()
  for id,k in [('demos/ions','B3-P120'),('demos/balance','B3-P85'),('table','B2-P14')]:
   v=md['materials'][id];q=p.locator('#info')
   p.locator('#query').fill(id);p.wait_for_timeout(270);p.locator('#hits button').filter(has_text=v['name']).first.tap()
   for m in (k,v['primary']):
    t=md['sources'][m];label='纸书 '+str(t['paper'])+' 页 · PDF '+str(t['pdf'])+' 页'
    link=q.locator('button[data-ref]').filter(has_text=label).first
    a=dict(id=id,source=m,button=link.inner_text(),file=f.name)
    link.tap();p.wait_for_timeout(120);a['paperEntry']=q.inner_text()[:340]
    if m==k:
     a['image']=m+'.jpg';p.screenshot(path=out/a['image'],type='jpeg',quality=65)
    a['matched']=m in a['paperEntry'] and label in a['paperEntry'] and p.locator('[data-type=pages]').get_attribute('aria-pressed')=='true'
    p.locator('#back').tap();a['return']=id in q.inner_text() and p.locator('[data-type=assets]').get_attribute('aria-pressed')=='true'
    r['checks'].append(a);save(out/'actual.json',r)
    print(id,m,a['matched'],a['return'],flush=True)
  b.close()
 r['finish']=now();save(out/'actual.json',r)
 need(r['offline']and not r['errors']and not r['external']and all(v['matched']and v['return']for v in r['checks']),'有目录异常，请查阅实际结果')
if __name__=='__main__':run(*(Path(a)for a in sys.argv[1:]))
