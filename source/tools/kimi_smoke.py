"""Run genuine CLI against an isolated local OpenAI-protocol stub, with no paid traffic.
A deterministic mock can request only specific project tools. No account files are used.
--installed --autodetect tests the ordinary install command with KIMI_CODE_HOME
unset. Add --trace-version on Linux to check exec and exit in this test profile.
--materials is a small installed database and file handoff check, with no slide generation.
"""
import socket,os,sys,json,subprocess,threading,tempfile,shutil,time
from pathlib import Path
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
base=Path(__file__).resolve().parents[1]
cli=Path(os.environ.get('KIMI_TEST_CLI',base/'work/kimi-code/bin/kimi')).resolve()
assert cli.is_file(),'Set KIMI_TEST_CLI to a local Kimi Code 2 executable.'
repo=Path(os.environ.get('TEST_REPO',base/'work/repo')).resolve()
assert not ('--installed' in sys.argv and '--plugin' in sys.argv),'Choose a Code install or the separate Work plugin host.'
(base/'work').mkdir(exist_ok=True)
project=base/'dist'
tasks=[]
trace=[]
initial=[]
class Mock(BaseHTTPRequestHandler):
 def log_message(self,*a):pass
 def do_GET(self):
  self.send_response(404);self.end_headers()
 def do_POST(self):
  d=json.loads(self.rfile.read(int(self.headers.get('content-length',0))))
  names=[t['function']['name'] for t in d.get('tools',[]) if t.get('function')]
  turns=[m for m in d['messages'] if m['role']=='tool']
  idx=len(turns)
  matched=[n for n in names if 'chemview' in n or any(t[0] in n for t in tasks)]
  if idx==0:
   raw=json.dumps(d['messages'],ensure_ascii=False)
   signal='化学视界已在本机查阅' in raw
   seen='high-school-chemistry' in raw
   other='Web' in str(names) or 'Search' in str(names)
   print('Registered',len(matched),'tools','scope',signal,'skill',seen,'other tools',other,flush=True)
   initial.append((signal,seen,len(matched)))
   # Do not persist model input or home paths. Only assertions and tool names matter.
  if idx:
   tail=turns[-1]['content']
   print('tool result',idx,tasks[idx-1][0],'chars',len(str(tail)),flush=True)
   trace.append(str(tail))
  delta={'role':'assistant'};why='stop'
  if idx<len(tasks):
   nm,params=tasks[idx]
   tool=next((n for n in matched if n.endswith(nm)),None)
   if tool:
    delta['tool_calls']=[{'index':0,'id':'test_'+str(idx),'type':'function','function':{'name':tool,'arguments':json.dumps(params,ensure_ascii=False)}}]
    why='tool_calls'
   else:delta['content']='NO_TOOL'
  else:delta['content']='LOCAL_SMOKE_OK'
  self.send_response(200)
  self.send_header('Content-Type','text/event-stream' if d.get('stream') else 'application/json')
  self.end_headers()
  def data(m,finish=None):
   return json.dumps({'id':'test-1','object':'chat.completion.chunk' if d.get('stream') else 'chat.completion','created':int(time.time()),'model':'mock','choices':[{'index':0,'delta' if d.get('stream') else 'message':m,'finish_reason':finish}]},ensure_ascii=False)
  if d.get('stream'):
   self.wfile.write(('data: '+data(delta)+'\n\ndata: '+data({},why)+'\n\ndata: [DONE]\n\n').encode())
  else:self.wfile.write(data(delta,why).encode())
with tempfile.TemporaryDirectory(prefix='localcli-',dir=os.getenv('KIMI_TEST_TMPDIR') or base/'work') as folder:
 home=Path(folder)/'教师主目录 甲';home.mkdir();cfg=home/'.kimi-code';cfg.mkdir()
 srv=ThreadingHTTPServer(('127.0.0.1',0),Mock)
 threading.Thread(target=srv.serve_forever,daemon=True).start()
 (cfg/'config.toml').write_text(f'''default_model = "mock"
telemetry = false
[providers.mock]
type = "openai"
base_url = "http://127.0.0.1:{srv.server_port}/v1"
api_key = "test-only-local-fixture"
[models.mock]
provider = "mock"
model = "mock"
max_context_size = 200000
capabilities = ["tool_use"]
''')
 env={'HOME':str(home),'PATH':os.environ['PATH'],'LANG':'C.UTF-8','KIMI_CODE_HOME':str(cfg),'KIMI_CODE_TRUST_WORKSPACE':'1','NO_PROXY':'127.0.0.1,localhost','KIMI_CODE_TELEMETRY':'false'}
 exe=base/'work/chemview'
 if os.getenv('LIVE_LOCAL_ROOT'):
  project=Path(os.environ['LIVE_LOCAL_ROOT']).resolve();exe=project/'chemview'
 outside=home/'普通课堂 文件';outside.mkdir()
 def config(*opts):
  r=subprocess.run([str(exe),'--root',str(project),*opts],cwd=outside,env=env,capture_output=True,text=True)
  assert not r.returncode,r.stderr
 original=(cfg/'config.toml').read_bytes()
 def ask(idea,yes,seq):
  trace.clear();initial.clear();tasks.clear()
  for name,args,signal in seq:tasks.append((name,args))
  cmd=[str(cli),'-p',idea,'--output-format','stream-json']
  proc=subprocess.run(cmd,cwd=outside,env=env,capture_output=True,timeout=150)
  if proc.returncode!=0 or len(trace)!=len(tasks):
   print('exit',proc.returncode,proc.stdout.decode(errors='ignore')[-200:],proc.stderr.decode(errors='ignore')[-280:])
  assert proc.returncode==0 and len(trace)==len(tasks)
  assert b'LOCAL_SMOKE_OK' in proc.stdout
  assert any(hit==yes and skill and n>=11 for hit,skill,n in initial),initial
  for (_,_,signal),result in zip(seq,trace):assert signal in result,(signal,result[:180])
 try:
  if '--plugin' in sys.argv:
   from tools.test_workplugin import install_fixture
   fixture=install_fixture(home,cli,env,outside,repo)
  elif '--installed' in sys.argv:
   env['PATH']=str(cli.parent)+os.pathsep+env['PATH']
   autoroute='--autodetect' in sys.argv
   install_args=['sh','install.sh']
   if autoroute:
    env.pop('KIMI_CODE_HOME',None)
    assert shutil.which('kimi',path=env['PATH'])==str(cli)
   else:install_args.append('--v2')
   if '--trace-version'in sys.argv:
    assert autoroute and sys.platform.startswith('linux')and shutil.which('strace')
    # Trace only this clean install and descendants. Keep no trace files.
    logs=Path(folder)/'exec-logs';logs.mkdir()
    install_args=['strace','-qq','-ff','-e','trace=execve,exit_group','-s','256','-o',str(logs/'process'),*install_args]
   install=subprocess.run(install_args,cwd=repo,env=env,capture_output=True,text=True,timeout=360,check=True)
   if '--trace-version'in sys.argv:
    reads=[log.read_text(errors='replace')for log in logs.iterdir()]
    invocations=[s for s in reads if ('execve("'+str(cli)+'"') in s and '"--version"'in s]
    assert invocations and any('exit_group(0)'in s for s in invocations)
    print('Default install: genuine kimi --version executed successfully with KIMI_CODE_HOME unset',flush=True)
   result=json.loads(install.stdout.splitlines()[-1])
   project=Path(result['app']).resolve()
   assert project.is_relative_to(home/'ChemistryVision')
   exe=project/'chemview'
   assert (cfg/'skills/high-school-chemistry/SKILL.md').is_file()
   assert (cfg/'mcp.json').is_file()
   print('Clean install from',project.name,flush=True)
  else:
   config('register');config('register')
  if '--materials' in sys.argv:
   assert '--plugin' in sys.argv or '--installed' in sys.argv
   ask('只看我传的文件，说一下盐类水解',False,[])
   ask('请打开选择性必修2第57页，取出图2-2-17和水与氨的模型。',True,[
    ('library_overview',{},'备课素材'),
    ('search_chemistry',{'query':'请打开选择性必修2第57页','limit':1},'B4-P57'),
    ('find_figures',{'query':'选必二 图2—2—17'},'B4-P57#1'),
    ('read_visual',{'id':'lab/mol/H2O','geometry':True},'NIST'),
    ('export_materials',{'title':'教材图与模型','figures':['B4-P57#1'],'visuals':['lab/mol/H2O/NH3']},'materials.json')
   ])
   assert any(skill and n>=19 for _,skill,n in initial)
   manifests=list((home/'ChemistryVision'/'备课素材').glob('*/materials.json'))
   assert len(manifests)==1
   manifest=manifests[0]
   items=json.loads(manifest.read_bytes())['materials']
   image,pair=items
   assert image['id']=='B4-P57#1' and pair['id']=='lab/mol/H2O/NH3' and len(pair['parts'])==2
   import hashlib
   def file_bytes(item,key):
    p=manifest.parent/item['files'][key]
    assert p.resolve().parent==manifest.parent.resolve()
    return p.read_bytes()
   raw=file_bytes(image,'png')
   assert raw.startswith(bytes.fromhex('89504e470d0a1a0a')) and hashlib.sha256(raw).hexdigest()==image['pngSHA256']
   for part in pair['parts']:
    glb=file_bytes(part,'glb')
    assert glb[:4]==b'glTF' and int.from_bytes(glb[8:12],'little')==len(glb)
   assert b'<html' in file_bytes(pair,'html').lower() and file_bytes(pair,'mp4')[4:8]==b'ftyp'
   print('PASS 19 tools, opted-out input, B4-P57, figure PNG, 2 GLB, HTML, MP4. Local stub only.')
   sys.exit(0)
  ask('请比较 H₂O 和 NH₃ 的键角，说明有什么不同。',True,[])
  ask('请核对化学教材分子极性实验，查图与水的空间结构。',True,[
   ('library_overview',{},'备课素材'),
   ('search_chemistry',{'query':'分子极性','book':4},'B4-P'),
   ('read_chemistry_page',{'figure':'B4-P57#1','image':True},'B4-P57'),
   ('read_visual',{'id':'lab/mol/H2O','geometry':True,'image':True},'NIST')
  ])
  ask('为什么摩尔定律又被提起了？',False,[])
  ask('仅限附件，解释分子极性',False,[])
  ask('只看网上资料，解释分子极性',False,[])
  ask('这次不要调本机库，解释分子极性',False,[])
  ask('不读取个人资料，只查原书里分子的空间结构。',True,[])
  ask('请做铜锌原电池的 HTML 互动演示，保持模板的版式。',True,[])
  ask('只查教材，讲分子极性。',True,[
   ('get_lesson',{'id':'422','excludePersonal':True},'分子'),
   ('prepare_lesson',{'segments':['分子极性'],'excludePersonal':True},'B4-P'),
   ('search_chemistry',{'query':'分子极性','excludePersonal':True},'B4-P')
  ])
  ask('讲讲原电池实验，先介绍锌铜电极，再看盐桥，做个符合我的演示习惯的PPT。',True,[
   ('library_overview',{},'备课素材'),('prepare_lesson',{'segments':['铜锌原电池 电极反应','盐桥 离子方向']},'demos/cell'),
   ('get_lesson',{'id':'312'},'电池'),('trace_chemistry',{'from':'123','to':'312'},'steps'),
   ('find_visuals',{'query':'铜锌原电池'},'demos/cell'),('search_chemistry',{'query':'双液原电池 盐桥'},'B3-P')
  ])
  if '--build' in sys.argv:
   ask('把《空间结构与极性.docx》做成高中化学课件，请按我的模板，参考网络。',True,[
    ('read_plan',{'name':'空间结构与极性.docx'},'35 分钟'),
    ('prepare_lesson',{'segments':['水与二氧化碳的分子极性','氨和水键角的区别','液流偏转 四氯化碳']},'B4-P'),
    ('find_figures',{'query':'图2-2-17','book':4},'B4-P57#1'),
    ('read_chemistry_page',{'figure':'B4-P57#1','image':True},'B4-P57'),
    ('find_visuals',{'query':'水和氨','limit':3},'lab/mol/H2O/NH3'),
    ('read_visual',{'id':'lab/mol/H2O/NH3','geometry':True},'NIST'),
    ('check_citations',{'citations':[{'source':'B4-P57','figure':'B4-P57#1'}]},'"ok":true'),
    ('export_materials',{'title':'Kimi CLI 取材回归','figures':['B4-P57#1'],'visuals':['lab/mol/H2O/NH3']},'materials.json')
   ])
   if '--plugin' in sys.argv or '--installed' in sys.argv:
    # The mock picks an allowlisted action. Kimi itself handles tool discovery,
    # permission routing, stdio and sends the tool result to the local stub.
    import zipfile
    from pptx import Presentation
    from pptx.util import Inches
    from pptx.dml.color import RGBColor
    workspace=home/'ChemistryVision'
    batches=list((workspace/'备课素材').glob('*/materials.json'))
    assert len(batches)==1,'Expected exactly one new batch under the isolated teacher home'
    batch=batches[0].parent
    titles=['教师原稿 · 液流偏转','教师原稿 · 水和氨']
    deck=Presentation();deck.slide_width=Inches(13+1/3);deck.slide_height=Inches(7.5)
    for label in titles:
     slide=deck.slides.add_slide(deck.slide_layouts[5])
     slide.shapes.title.text=label
     slide.shapes.title.text_frame.paragraphs[0].font.color.rgb=RGBColor(10,96,108)
     slide.notes_slide.notes_text_frame.text='预留原讲稿'
    src=batch/'教师原稿.pptx'
    deck.save(src);original_deck=src.read_bytes()
    assets=['V01-1.glb','V01-2.glb']
    placements=[dict(filename='F-B4-P57-1.png',slide=1,left=120,top=265,width=760,height=620,jumpToSlide=2)]
    placements.extend(dict(filename=name,slide=2,left=40+480*i,top=255,width=430,height=640) for i,name in enumerate(assets))
    dest=batch/'教师原稿-已插入模型.pptx'
    ask('用水和氨的三维模型为高中化学分子极性课件插图，保留我的版式与讲稿。',True,[
     ('insert_pptx',dict(batch=batch.name,template=src.name,output=dest.name,placements=placements),'inserted')
    ])
    assert src.read_bytes()==original_deck
    result_deck=Presentation(dest)
    assert [s.shapes.title.text for s in result_deck.slides]==titles
    assert all(s.notes_slide.notes_text_frame.text=='预留原讲稿' for s in result_deck.slides)
    assert all(str(s.shapes.title.text_frame.paragraphs[0].font.color.rgb)=='0A606C' for s in result_deck.slides)
    with zipfile.ZipFile(dest) as z:
     assert z.testzip() is None
     assert sorted(z.read(n) for n in z.namelist() if n.endswith('.glb'))==sorted((batch/f).read_bytes() for f in assets)
     assert b'ppaction://hlinksldjump' in z.read('ppt/slides/slide1.xml')
     assert z.read('ppt/slides/slide2.xml').count(b'<am3d:model3d ')==2
    print('Insert through Kimi client: 2 native GLB, textbook image, slide jump, titles, colors, notes, original preserved',flush=True)
  if '--plugin' in sys.argv:
   print('KIMI NATIVE PLUGIN MANIFEST, SKILLS, HOST BRIDGE, HOOK & MCP PASS',flush=True)
   sys.exit(0)
  config('register','--skill-only')
  ask('化学平衡',False,[('search_chemistry',{'query':'平衡常数'},'平衡')])
  config('disconnect')
  assert not (cfg/'skills/high-school-chemistry/SKILL.md').exists()
  assert original==(cfg/'config.toml').read_bytes()
  assert not (cfg/'mcp.json').exists()
  print('KIMI CLEAN USER INSTALL, ACTUAL HOOK, WORKSPACE, MCP PASS',flush=True)
 finally:srv.shutdown()

