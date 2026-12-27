"""Verify modal model links from the actual lesson UI, MCP and SQLite."""
from tools.screens import *
from tools.session import chem
import sqlite3,asyncio,hashlib,json
dir=Path('work/companions');dir.mkdir(parents=True,exist_ok=True)
doc=json.load(open('dist/data/library.json'))
assets={a['id']:a for a in doc['assets']}
linked={i:a['linkedModels']for i,a in assets.items()if a.get('linkedModels')}
async def verify():
 with sqlite3.connect('file:dist/data/chemistry.sqlite?mode=ro',uri=True) as db:
  async with chem()as read:
   for id,models in linked.items():
    rows=[r[0]for r in db.execute('select model from related_models where visual=? order by position',(id,))]
    assert rows==models and all(assets[x]['kind']in ('solid','mol','cloud')for x in rows)
    item=await read('read_visual',id=id)
    assert item['visual']['linkedModels']==rows
    note=assets[id]['modelNote']
    assert note and item['visual']['modelNote']==note and note in item['modelNote']
    assert db.execute('select distinct context from related_models where visual=?',(id,)).fetchall()==[(note,)]
   p=await read('read_chemistry_page',source='B4-P106')
   assert '20 ℃ 对应液态' in p['support']['caution']
 print('MCP + SQLite',len(linked),sum(map(len,linked.values())),flush=True)
def test(t,id,allModels=False):
 t.goto(url+'#'+id)
 t.wait_for_function('id=>document.querySelector("main").dataset.visual===id&&document.querySelector(".cmLink")',arg=id)
 act=lambda a:t.locator('[data-act="'+a+'"]').first.tap()
 if t.locator('.xh-nav').count():
  t.locator('[data-step="1"]').tap()
  t.locator('.xh [data-reveal]').tap()
 state=t.locator('.exBody').inner_text()
 bar=t.evaluate("""()=>{const nav=document.querySelector('.exTop'),b=nav.getBoundingClientRect()
 return [nav.scrollWidth-nav.clientWidth,b.height,b.bottom]}""")
 assert bar[0]<3,(id,bar)
 act('exModels')
 t.wait_for_function('document.querySelector("#cmStage")?.dataset.engine')
 models=linked[id]
 assert t.locator('.cmNote').text_content()==assets[id]['modelNote']
 assert t.locator('.cmNote').evaluate('el=>el.clientHeight>=el.scrollHeight-1&&el.getBoundingClientRect().bottom<document.querySelector("#cmStage").getBoundingClientRect().top+.5')
 assert t.locator('.cmSources button').count()==len(models)
 indexes=list(range(len(models))) if allModels else sorted(set((0,len(models)-1)))
 errors=[]
 for j in indexes:
  if j:act('cmModel:'+str(j))
  data=t.evaluate("""()=>{
   const v=document.querySelector('#cmStage'),canvas=v.querySelector('canvas'),side=document.querySelector('.cmLeft')
   const sheet=document.createElement('canvas');sheet.width=120;sheet.height=90
   const ctx=sheet.getContext('2d');ctx.drawImage(canvas,0,0,120,90)
   const rgba=ctx.getImageData(0,0,120,90).data
   let alpha=0
   for(let k=3;k<rgba.length;k+=4)if(rgba[k]>8)alpha++
   const issues=Array.from(document.querySelectorAll('.cmDialog button')).filter(x=>x.clientWidth<42||x.clientHeight<42).map(x=>x.dataset.act)
   return {model:document.querySelector('.cmName b').innerText,alpha,engine:v.dataset.engine,h:v.clientHeight,w:v.clientWidth,issues,over:side.scrollWidth-side.clientWidth}
  }""")
  if data['issues']or data['over']>2 or data['alpha']<20 or data['h']<105 or data['model']not in assets[models[j]]['name']:errors.append((j,models[j],data))
  if j==0 and id in ['explore/x3-mission','explore/x4-molecular','explore/x5-groups','explore/x4-xyz']:
   snapshot=lambda:hashlib.sha256(t.locator('#cmStage canvas').first.evaluate('e=>e.toDataURL()').encode()).hexdigest()
   a=snapshot()
   t.screenshot(path=str(dir/(id.split('/')[-1]+'-'+str(t.viewport_size['width'])+'.png')))
   act('cmRotate:up');act('cmZoom:up');t.wait_for_timeout(140);b=snapshot()
   act('cmReset');t.wait_for_timeout(160);c=snapshot()
   assert a==c and b!=a,(id,a,b,c)
 t.locator('.cmReturn [data-act="close"]').tap()
 t.wait_for_function('!document.querySelector("dialog").open')
 assert state==t.locator('.exBody').inner_text(),id
 return dict(id=id,models=[models[k]for k in indexes],errors=errors,bar=bar)
if __name__=='__main__':
 asyncio.run(verify())
 short=['explore/'+a for a in ('x3-mission','x4-molecular','x4-xyz','x5-groups')]
 full='--all'in sys.argv
 gpu='--gpu'in sys.argv
 name=('all' if full else 'sample')+('-gpu'if gpu else '-cpu')
 with sync_playwright()as pc:
  b=launch(pc,gpu)
  errors=[];audit=[]
  for w,h in ([(1366,768)]if full else [(1024,600),(1366,768),(1920,1080)]):
   t=page(b,w,h,force_webgl=gpu);t.set_default_timeout(28000);t.on('pageerror',lambda err:errors.append(str(err)))
   for i,id in enumerate(list(linked)if full else short):
    res=test(t,id,full)
    audit.append(dict(size=[w,h],**res))
    if res['errors']:print('issue',str(res)[:450],flush=True)
    if i%10==0:print(i,w,id,len(res['models']),flush=True)
    (dir/(name+'.json')).write_text(json.dumps(dict(report=audit,errors=errors),ensure_ascii=False))
   t.close()
  b.close()
 print(len(audit),sum(len(x['models'])for x in audit),len(errors),'errors')
 assert not errors and not any(x['errors']for x in audit)
