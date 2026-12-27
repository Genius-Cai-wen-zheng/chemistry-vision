"""Exercise private versioning & insertion in an isolated local teacher workspace."""
import asyncio,sys,json,os,shutil,re,zipfile,subprocess,urllib.request,contextlib,tempfile
from pathlib import Path
from mcp import ClientSession,StdioServerParameters
from mcp.client.stdio import stdio_client
from pptx import Presentation
from pptx.util import Inches
from playwright.sync_api import sync_playwright
from tools.screens import launch,page,shoot

root=Path.cwd();exe=root/'work/chemview';scratch=root/'work'/'个人资料测试 乙';app=root/'dist'
def prepare(dir):
 dir.mkdir(parents=True,exist_ok=True)
 for f in ['app.js','app.css','index.html']:shutil.copyfile(app/f,dir/f)
 for k in ('data','pages','books','previews'):
  if not (dir/k).exists():(dir/k).symlink_to(app/k,target_is_directory=True)
 for k in ('个人资料','教案'):(dir/k).mkdir(exist_ok=True)
@contextlib.contextmanager
def server(dir):
 with subprocess.Popen([exe,'--root',dir,'serve','--no-open'],stdout=subprocess.PIPE,encoding='utf8')as p:
  try:
   p.stdout.readline();url=p.stdout.readline().strip().split('/#')[0]
   assert url.startswith('http://127.0.0.1:')
   yield url
  finally:p.terminate()
def web(url):
 nonce=json.load(urllib.request.urlopen(url+'/api/status'))['nonce']
 def api(k,body):
  req=urllib.request.Request(url+'/api/personal/'+k,json.dumps(body,ensure_ascii=False).encode(),{'Content-Type':'application/json','Origin':url,'X-Chemview-Session':nonce})
  try:return json.load(urllib.request.urlopen(req))
  except urllib.error.HTTPError as e:raise RuntimeError(e.read().decode())
 return api

base=dict(base='explore/x3-no2@3',content=dict(group='反应原理',title='压缩后，颜色怎样变化？',lessons=['322'],tags=['二氧化氮','平衡移动','压强'],
 summary='恒温压缩的瞬间，NO₂ 浓度升高。随后反应向生成 N₂O₄ 的方向进行，NO₂ 浓度回落。',scope='按教材表列数据演算，298 K，气体体积由 1 L 变为 0.5 L，比较颜色时光程相同。',stepFrames=[-1,2,3],
 body='先判断压缩瞬间的变化，随后结合 Q 和 K 判断平衡移动的方向。注意向右移动并不意味着重新平衡时二氧化氮的浓度一定比压缩前小。',
 panels=[dict(heading='扰动瞬间',text='体积减半的瞬间，物质的量暂时不变。各气体浓度加倍，Q 变为原来的一半。'),dict(heading='重新平衡',text='恒温时 K 不变。重新平衡时，Q 再次等于 K。')],
 reactions=[dict(equation='2NO2(g) ⇌ N2O4(g)',condition='恒温密闭，只考虑这一对可逆反应')]),
 style={},reason='按瞬时变化和重新平衡分开讲',evidence=[dict(ref='B3-P66#2',finding='表中 K 随温度变化，298 K 对应 6.80 L·mol⁻¹。'),dict(ref='B3-P67',locator='第 3 小节　压强的影响',finding='恒温压缩气体，平衡向气体物质的量减小的方向移动。')],verified='按计算复核气相计量、Q 的瞬时变化及等温前提。')
new=dict(content=dict(group='有机化学',title='溴乙烷的空间结构',lessons=['521'],tags=['卤代烃','溴乙烷'],summary='溴原子和一个饱和碳原子相连。观察两个碳原子的成键方向。',scope='图示是 PubChem 的一个计算构象。原子球半径仅用于显示。',molecule=dict(cid=6332,formula='C2H5Br',inchiKey='RDHPKYGYEGBMSE-UHFFFAOYSA-N',name='溴乙烷')),
 style=dict(background='#0D2942',ink='#F5FAFF',accent='#68E5C9'),reason='对照教材的 1-溴丙烷',verified='对照 PubChem 分子式、键连和三维数据，未将计算值用作实测值。',
 evidence=[dict(ref='https://pubchem.ncbi.nlm.nih.gov/compound/6332',title='PubChem · Ethyl Bromide',locator='3D Conformer、Molecular Formula',finding='溴乙烷的分子式为 C₂H₅Br，乙基与溴原子相连。'),dict(ref='B5-P55',locator='1-溴丙烷的结构式',finding='该页实际为 1-溴丙烷，此处用于比较碳链长度。')])

def consultLocal(api,spec,*,version=None):
 refs=[q['ref'] for q in spec['evidence'] if not q['ref'].startswith('https://')]
 if spec.get('parent') and not version:
  p=api('read',dict(id=spec['parent'],image=True))
  spec=p['revision']['input']|spec
 if spec.get('base'):
  refs.append(spec['base'])
  refs.extend(spec['base'].split('@')[0]+'@'+str(n)for n in spec['content'].get('stepFrames',[])if n>0)
 for ref in dict.fromkeys(refs):
  got=api('evidence',dict(ref=ref))
  assert got['preview'].startswith('data:image/jpeg;base64,'),ref
 if version:
  c=spec['content']
  for step in range(1+len(c.get('reactions',[]))+len(c.get('panels',[]))):
   assert api('read',dict(id=version,image=True,step=step))['preview']
async def checkLocal(call,spec):
 for q in spec['evidence']:
  ref=q['ref']
  if not ref.startswith('https://'):
   await call('read_chemistry_page',**{('figure'if '#' in ref else 'source'):ref},image=True)
 if spec.get('base'):
  name,_,n=spec['base'].partition('@')
  for step in dict.fromkeys([int(n or '0')]+[n for n in spec['content'].get('stepFrames',[])if n>0]):
   await call('read_visual',id=name,step=step,image=True,geometry=True)

async def test(dir,url,online=False):
 api=web(url)
 cmd=StdioServerParameters(command=str(exe),args=['--root',str(dir),'mcp'],env=dict(os.environ))
 async with stdio_client(cmd) as streams:
  async with ClientSession(*streams) as session:
   await session.initialize()
   async def call(method,fail=False,**args):
    r=await session.call_tool(method,args)
    b=r.content[0].text
    assert bool(r.isError)==fail,(method,fail,b[:340])
    if not fail:return json.loads(b)
   await call('save_personal_material',True,**base)
   await checkLocal(call,base)
   orig=(await call('save_personal_material',**base))['id']
   await call('save_personal_material',True,**base)
   assert (await call('read_personal_material',id=orig,image=True))['summary']['status']=='草稿'
   mismatch=base|{'content':base['content']|dict(reactions=[dict(equation='NO2 -> N2O4',condition='同样条件')])}
   for fields in [base|dict(evidence=[]),base|dict(style=dict(background='#FFFFFF',ink='#E9E9E9')),mismatch,base|dict(parent='../')]:
    await call('save_personal_material',True,**fields)
   clone=dict(parent=orig,styleOnly=True,style=dict(layout='left',accent='#8AE9C9',background='#0B243B',ink='#F8FBFF',size=106),reason='深色背景，先文字再图',verified=base['verified'],evidence=base['evidence'])
   await call('save_personal_material',True,**clone)
   await checkLocal(call,base)
   alt=(await call('save_personal_material',**clone))['id']
   d=api('read',dict(id=alt))
   assert not d['contentChanged'] and d['prior']['id']==orig
   async def available(key):
    return any(z['id']==key for z in (await call('search_chemistry',query='二氧化氮'))['personal'])
   assert not await available(alt)
   await call('export_materials',True,personal=[alt])
   def enable(id):
    v=api('read',dict(id=id))
    req=dict(id=id,digest=v['digest'],use=True,note='隔离验收，已对照记录的条件、证据和配图')
    try:api('choose',req)
    except RuntimeError as e:assert '实际查阅' in str(e)
    else:raise AssertionError('approved unread record')
    consultLocal(api,v['revision']['input'],version=id)
    if online:
     for e in v['revision']['input']['evidence']:
      if e['ref'].startswith('https://') and api('reference-support',dict(ref=e['ref']))['supported']:
       assert api('reference',dict(ref=e['ref']))['text']
    api('choose',req)
   enable(orig);assert await available(orig)
   enable(alt);assert await available(alt) and not await available(orig)
   for name,params in [('prepare_lesson',dict(segments=['二氧化氮'])),('search_chemistry',dict(query='二氧化氮')),('get_lesson',dict(id='322'))]:
    normal=await call(name,**params)
    limited=await call(name,excludePersonal=True,**params)
    if name=='prepare_lesson':
     normal=normal['segments'][0];limited=limited['segments'][0]
    assert alt in [v['id']for v in normal['personal']],name
    assert limited['personal']==[] and {**normal,'personal':[]}==limited,name
   print('3 MCP tools, personal results included by default, excluded on request',flush=True)
   ids=[alt]
   if online:
    await checkLocal(call,new)
    pc=await call('read_chemistry_reference',ref=new['evidence'][0]['ref'])
    assert 'RDHPKYGYEGBMSE' in pc['text']
    key=(await call('save_personal_material',**new))['id']
    enable(key);ids.append(key)
   f=await call('export_materials',title='课堂演示',personal=ids)
   folder=Path(f['folder'])
   for material in [folder/'U01.json',folder/'U01.html',folder/'materials.json']:
    text=material.read_text()
    for private in (base['verified'],clone['reason'],'隔离验收，已对照记录的条件、证据和配图'):
     assert private not in text,material.name
   info=json.loads((folder/'U01.json').read_text())
   assert info['input']['content']['stepFrames']==[-1,2,3]
   demo=Presentation()
   demo.slide_width=Inches(16);demo.slide_height=Inches(9)
   for _ in range(3):demo.slides.add_slide(demo.slide_layouts[6])
   demo.save(folder/'试用.pptx')
   files=['U01.svg','U01.html','U01-S01.png','U01-S02.svg']+(['U02-3D.glb','U02.html']if online else[])
   placement=[dict(filename=fn,slide=(i//2+1),left=i%2*500,top=260,width=500,height=500)for i,fn in enumerate(files)]
   await call('insert_pptx',template='试用.pptx',batch=str(folder),output='带个人版本.pptx',placements=placement)
   with zipfile.ZipFile(folder/'带个人版本.pptx')as z:
    assert sum(x.endswith('.svg')for x in z.namelist())==2
    if online:assert any(x.endswith('.glb')for x in z.namelist())
   print('MCP + GUI + native revision PPTX pass',ids,folder,flush=True)
   return folder
def inspect(folder,online):
 errors=[]
 with sync_playwright()as p:
  b=launch(p)
  for i in range(1,(3 if online else 2)):
   t=page(b,1366,768);t.set_default_timeout(5000);t.on('pageerror',lambda e:errors.append(str(e)))
   def hit(name):t.locator(f'[data-act="{name}"]').first.tap()
   t.set_content((folder/f'U{i:02}.html').read_text())
   shoot(t,'rev'+str(i))
   if i==1:assert '当前 · 新平衡'in t.inner_text('.rx3-drawing')
   else:assert t.locator('.screenArea canvas').count()>=1
   hit('studyCard');shoot(t,'revCard'+str(i))
   if i==1:
    hit('studyPage:1');hit('studyCount');hit('close')
    assert not t.locator('.studyArt img').count()
    hit('studyPage:1');shoot(t,'revAdvance')
    assert t.locator('.studyArt img').get_attribute('alt')=='演示第 2 步'
    hit('studyRun');assert '当前 · 刚改变' in t.inner_text('.rx3-drawing')
    hit('studyCard');hit('studyPage:1')
    assert t.locator('.studyArt img').get_attribute('alt')=='演示第 3 步'
   hit('studyRun');hit('visualGuide');hit('source:'+('B3-P66'if i==1 else'B5-P55'))
   t.wait_for_selector('.standImg img');hit('close');t.close()
  b.close()
  assert not errors,errors
  print('offline revision HTML passed',flush=True)
if __name__=='__main__':
 online='--online'in sys.argv
 with tempfile.TemporaryDirectory(dir=root/'work')as basepath:
  path=scratch if '--keep'in sys.argv else Path(basepath)
  prepare(path)
  with server(path)as url:folder=asyncio.run(test(path,url,online))
  inspect(folder,online)

