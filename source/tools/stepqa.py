"""Validate steps across SQLite, resources, MCP and teacher private revisions.
Run 'source env.sh; python tools/stepqa.py'. Isolated workspace, no account."""
from tools.session import chem
from tools.personalqa import checkLocal, consultLocal, prepare, server, web
from tools.screens import launch,page, sync_playwright
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import quote
from collections import Counter
import asyncio,sqlite3,json

slug='explore/x3-sodacase'
fig=slug+'@2'
cold='B3-P143'
salt='B3-P145'
proposal=dict(base=fig,content=dict(title='降温和加盐分开讲',lessons=['33P'],group='制碱工业',
 summary='滤出碳酸氢钠后，母液吸氨，再降温冷析，随后盐析。',tags=['冷析','盐析'],
 scope='按侯氏制碱法教材工艺，用浓的母液说明，结晶要达到过饱和条件。',stepFrames=[2,3],
 panels=[dict(heading='冷析',text='降低温度使氯化铵的溶解度减小。'),dict(heading='盐析',text='再加食盐，既有助于析出氯化铵，又为循环补入钠离子。')]),
 style={},reason='将冷析和盐析分成两步',verified='分步溯源测试，已核对母液吸氨和冷析盐析次序。',
 evidence=[dict(ref=cold,locator='图 3-5-7',finding='母液先吸氨再冷析。'),dict(ref=salt,locator='盐析与联产',finding='加食盐有助于析出氯化铵。')])
def inventory():
 data=Path('dist/data')
 tally=Counter(); linked={}; check={}
 with sqlite3.connect((data/'chemistry.sqlite').resolve().as_uri()+'?mode=ro',uri=True) as db:
  assert not db.execute('PRAGMA foreign_key_check').fetchall()
  for a in json.loads((data/'library.json').read_bytes())['assets']:
   id=a['id'];links=[x for x, in db.execute('SELECT model FROM related_models WHERE visual=? ORDER BY position',(id,))]
   assert links==a.get('linkedModels',[]),id
   if links:linked[id]=links
   if not a.get('stepCount'): continue
   rows=db.execute('SELECT seq,name,states.source,question,explanation,caption,location FROM states JOIN source_credits USING(source) WHERE visual=? ORDER BY seq',(id,)).fetchall()
   path=data/'media'/(a['key']+'.steps.json')
   steps=json.loads(path.read_bytes())
   assert len(steps)==len(rows)==a['stepCount'],id
   for num,(step,(n,name,src,q,exp,cap,location)) in enumerate(zip(steps,rows),1):
    if a['kind']=='extra':assert step.get('source'),(id,n,'undocumented')
    assert n==num and name==step['name'] and src==(step.get('source') or a['source']),(id,n,'ref')
    assert (q or '')==(step.get('question') or a.get('question') or '') and (exp or '')==step.get('explanation','') and (cap or '')==step.get('caption',''),(id,n,'guide')
    tally['steps']+=1
    if src!=a['source']:
     assert src in a['additional'],id
     check[id,n]=(src,q,exp,cap,location)
 print('SQLite and steps',tally['steps'],'cross-page',len(check),'linked',len(linked),'x',sum(map(len,linked.values())),flush=True)
 assert check[slug,2][0]==cold
 return linked,check
async def verify(folder,url,links,check):
 api=web(url)
 async with chem(folder)as call:
  for (name,n),(src,q,exp,cap,loc)in check.items():
   r=await call('read_visual',id=name,step=n)
   assert r['stateLocation']==loc and r['state']['source']==src and r.get('stateReference'),(name,n,loc)
   assert r['state'].get('caption','')==(cap or '') and r['state'].get('explanation','')==(exp or '')
   if q:assert r['state']['question']==q
  for id,expect in links.items():
   r=await call('read_visual',id=id)
   assert r['visual']['linkedModels']==expect and r['modelNote'],id
  print('MCP sources and related models OK',flush=True)
  for n,s in [(2,cold),(3,salt)]:
   content=api('evidence',dict(ref=slug+'@'+str(n)))
   assert content['source']==s and content['frame']['source']==s and content['guide'].endswith(content['frame']['explanation'])
  for i,missing in enumerate([cold,salt]):
   bad=proposal|dict(evidence=[proposal['evidence'][1-i]])
   await checkLocal(call,bad)
   try:await call('save_personal_material',**bad)
   except ValueError as err:assert missing in str(err),err
   else:raise AssertionError('missing '+missing+' not rejected')
  await checkLocal(call,proposal)
  id=(await call('save_personal_material',**proposal))['id']
  v=api('read',dict(id=id))
  assert v['summary']['source']==cold
  consultLocal(api,v['revision']['input'],version=id)
  api('choose',dict(id=id,digest=v['digest'],use=True,note='测试副本，已复核两个来源'))
  packet=await call('export_materials',title='查分步出处',personal=[id])
  d=Path(packet['folder'])
  manifest=json.loads((d/'materials.json').read_bytes())
  m=next(q for q in manifest['materials']if q['id']==id)
  assert [x['source']for x in [m]+m['steps']]==[cold,cold,salt]
  assert '145' in m['steps'][1]['location']
  print('Version and materials.json',id,cold,'→',salt,flush=True)
  return d/'U01.html'

def ui(url,file):
 with sync_playwright()as p:
  b=launch(p,False);t=page(b,1366,768);t.set_default_timeout(45000)
  t.goto(url+'/#personal/new/'+quote(fig,safe=''))
  assert t.locator('#me-row1-ref').input_value()==cold
  t.locator('[data-act="mediaInfo:'+slug+':step-2"]').tap()
  c=t.locator('.stockCredit')
  assert '143' in c.inner_text(),c.inner_text()
  t.locator('[data-act="stockMove:1"]').tap()
  assert '145' in c.inner_text()
  b.close()
  b=p.firefox.launch(); t=page(b,1366,768);t.set_default_timeout(45000)
  t.context.set_offline(True)
  t.goto(file.resolve().as_uri()+'#card')
  def expect(v):
   foot=t.locator('.studyFoot')
   assert v.split('P')[-1] in foot.inner_text(),foot.inner_text()
   t.locator('[data-act="visualGuide"]').tap()
   first=t.locator('#modal [data-act^="source:"]').first
   assert first.get_attribute('data-act')=='source:'+v
   t.locator('#modal [data-act="close"]').first.tap()
  expect(cold)
  for s in [cold,salt]:
   t.locator('[data-act="studyPage:1"]').tap()
   expect(s)
  t.locator('[data-act="studyRun"]').tap()
  assert t.locator('.xh-source').get_attribute('data-act')=='page:2:145'
  b.close()
  print('Editor, slide credits, teacher notes, interactive step OK')
if __name__=='__main__':
 links,check=inventory()
 with TemporaryDirectory(dir=Path('work').resolve())as temp:
  folder=Path(temp);prepare(folder)
  with server(folder)as url:
   f=asyncio.run(verify(folder,url,links,check))
   ui(url,f)
