"""Acceptance lesson designed outside the resource service. No fixed theme is installed."""
from tools.session import chem
from tools.personalqa import prepare
from pathlib import Path
import asyncio,shutil,json,sys
from PIL import Image
cwd=Path(__file__).resolve().parent
directory=cwd/'profile'
batch=cwd/'batch.txt'
def save(name,d):
 (cwd/name).write_text(json.dumps(d,ensure_ascii=False,indent=1))
def load(name):
 return json.loads((cwd/name).read_bytes())
def output():
 return Path(batch.read_text().strip())
def manifest():
 return {s['id']:s for s in json.loads((output()/'materials.json').read_bytes())['materials']}
async def connect():
 prepare(directory)
 plan=Path('pack/教案/空间结构与极性.docx')
 shutil.copy(plan,directory/'教案'/plan.name)
 ids=['lab/mol/'+k for k in ['H2O/CO2','CH4','CH4/NH3','H2O/NH3','CCl4','H2O','NH3','CO2']]+['explore/x4-'+k for k in ['vectors','pairs','centers']]
 async with chem(directory)as call:
  plan=await call('read_plan',name=plan.name)
  assert '迁移应用' in plan['text']
  save('plan.json',plan)
  prep=await call('prepare_lesson',segments=['液流偏转 图2-2-17','甲烷的键角','甲烷、氨、水 孤电子对 分子形状','分子的极性键与电荷重心','四氯化碳 分子极性'])
  save('context.json',prep)
  print('五段检索',len(prep['segments']),flush=True)
  for id in [49,51,52,53,54,55,57,58]:
   page=await call('read_chemistry_page',source=f'B4-P{id}')
   save(f'page{id}.json',page)
  for id in ids:
   item=await call('read_visual',id=id,geometry=True)
   save(id.replace('/','-')+'.json',item)
  out=await call('export_materials',title='分子的空间结构与极性',visuals=ids,
    figures=['B4-P57#1','B4-P58#1','B4-P57#2'],lessons=['422'],
    stepSelection=[dict(id='explore/x4-vectors',numbers=[1,2]),dict(id='explore/x4-pairs',numbers=[1,3,5]),dict(id='explore/x4-centers',numbers=[1,2])])
  batch.write_text(out['folder'])
  save('export.json',out)
  for id,r in manifest().items():
   print(id,r['files'],len(r.get('parts',[])),len(r.get('steps',[])),flush=True)
  print(str(output()))
if __name__=='__main__':asyncio.run(connect())
