"""Exercise an actual exported single-file scene with no server or network."""
from tools.screens import *
from tools.session import chem
import asyncio,json,shutil,hashlib,tempfile
from tools.personalqa import prepare
out=Path('output')
async def export():
 with tempfile.TemporaryDirectory(dir='work') as tmp:
  profile=Path(tmp).resolve()
  prepare(profile)
  async with chem(profile) as tool:
   a=await tool('export_materials',title='甲烷与分子模型',visuals=['lab/mol/CH4'],visualFormats=['html','glb'])
   d=Path(a['folder']).resolve()
   assert d.is_relative_to(profile)
   out.mkdir(exist_ok=True)
   for suffix in ('html','glb'):
    f,=d.rglob('*.'+suffix)
    if suffix=='glb':
     item=next(x for x in json.loads(Path('dist/data/library.json').read_bytes())['assets'] if x['id']=='lab/mol/CH4')
     assert f.read_bytes()==Path('dist/data/media',item['key']+'.glb').read_bytes()
    shutil.copy(f,out/('Methane-3D.'+suffix))
if __name__=='__main__':
 if '--export' in sys.argv:asyncio.run(export())
 with sync_playwright()as p:
  b=p.firefox.launch()
  t=page(b,1366,768);t.set_default_timeout(14000);errors=[];requests=[]
  t.on('pageerror',lambda e:errors.append(str(e)));t.on('request',lambda req:requests.append(req.url.split(':')[0]))
  f=out/'Methane-3D.html'
  t.context.set_offline(True);t.goto(f.resolve().as_uri())
  m=t.locator('#scene0')
  print(t.title(),m.get_attribute('data-pipeline'),m.get_attribute('data-projection'),flush=True)
  assert m.get_attribute('data-projection')=='perspective'
  a=m.locator('canvas').first
  def canvas():
   t.wait_for_timeout(180)
   return hashlib.sha256(a.evaluate('el=>el.toDataURL()').encode()).hexdigest()
  initial=canvas()
  box=a.bounding_box()
  t.mouse.move(box['x']+.5*box['width'],box['y']+.5*box['height']);t.mouse.down()
  t.mouse.move(box['x']+.62*box['width'],box['y']+.7*box['height'],steps=5)
  t.mouse.up()
  assert canvas()!=initial
  t.locator('[data-act="mv:projection"]').tap()
  assert m.get_attribute('data-projection')=='orthographic'
  t.locator('[data-act="mv:reset"]').tap()
  assert m.get_attribute('data-projection')=='perspective' and canvas()==initial
  t.locator('[data-act="lib"]').last.tap()
  assert t.locator('.libitem').count()==len(json.loads(Path('src/models.json').read_bytes()))
  t.locator('.libitem[data-act="model:C6H6"]').tap()
  t.wait_for_function('document.querySelector("main").dataset.visual==="lab/mol/C6H6"');shoot(t,'newrigid-file')
  t.locator('button[data-act="visualGuide"]').tap()
  title=t.locator('#modal .prose h3').first.inner_text()
  assert '苯' in title and '甲烷' not in title
  assert t.locator('#modal [data-act="originalGuide"]').count()==1
  t.locator('#modal [data-act="originalGuide"]').tap()
  assert '甲烷' in t.locator('#modal .prose h3').first.inner_text()
  t.locator('#modal [data-act=close]').tap()
  t.locator('[data-act=initial]').first.tap()
  t.wait_for_function('document.querySelector("main").dataset.visual==="lab/mol/CH4"')
  assert canvas()==initial
  assert not errors and all(x in ['file','data','blob']for x in requests),(errors,requests)
  print(t.locator('.chemTitle').text_content(),b.version,requests,hashlib.sha256(f.read_bytes()).hexdigest())
  b.close()
