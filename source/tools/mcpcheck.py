"""Protocol-level acceptance tests, including binary image and isolated DOCX fixtures."""
import asyncio, json, os, shutil, sys, tempfile, base64, io, re, zipfile
from pathlib import Path
from docx import Document
from PIL import Image,ImageDraw
import pymupdf as fitz
from pptx import Presentation
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

base=Path(__file__).resolve().parents[1]
app=base/'dist'
wine='--wine' in sys.argv
exe=app/'chemview.exe' if wine else base/'work/chemview'
if '--release' in sys.argv:
 from tools.session import release_binary
 exe=release_binary(sys.argv[sys.argv.index('--release')+1],wine=wine)
def setup(root):
 for name in ['data','pages','previews','books']:
  shutil.copytree(app/name,root/name,copy_function=os.link)
 for name in ['个人资料','题库','教案']:(root/name).mkdir()
 for file in ['app.js','app.css','index.html']:shutil.copyfile(app/file,root/file)
 doc=Document()
 doc.add_heading('分子的空间结构与极性',0)
 doc.add_paragraph('先比较甲烷和氨的形状。')
 table=doc.add_table(rows=1,cols=3)
 for i,name in enumerate(['环节二','在三维视图比较水和二氧化碳','5 分钟']):table.cell(0,i).text=name
 doc.save(root/'教案'/'思路 草稿.docx')
 Document().save(root/'教案'/'空白内容.docx')
 doc=Document();p=doc.add_paragraph('课题 H');p.add_run('2').font.subscript=True;p.add_run('O 和 Ca');p.add_run('2+').font.superscript=True
 doc.save(root/'教案'/'角标.docx')
 from docx.oxml import parse_xml
 doc=Document();p=doc.add_paragraph('分子式 ')
 p._p.append(parse_xml('<m:oMath xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math"><m:sSub><m:e><m:r><m:t>H</m:t></m:r></m:e><m:sub><m:r><m:t>2</m:t></m:r></m:sub></m:sSub><m:r><m:t>O</m:t></m:r></m:oMath>'))
 doc.save(root/'教案'/'公式.docx')
 pdf=fitz.open()
 p=pdf.new_page();p.insert_text((40,64),'先观察氨分子结构，再比较键角 H2O 104.5',fontname='china-s',fontsize=20)
 p=pdf.new_page();img=Image.new('RGB',(420,160),'white');g=ImageDraw.Draw(img);g.line((10,26,400,145),fill='red',width=8);buf=io.BytesIO();img.save(buf,format='PNG');p.insert_image(p.rect,stream=buf.getvalue())
 pdf.save(root/'教案'/'图文教案.pdf');pdf.close()
 doc=Document();doc.add_picture(buf);doc.save(root/'教案'/'只有图.docx')
 # A real picture with transparent background.
 from pptx.util import Inches
 empty=Image.new("RGBA",(320,180),(0,0,0,0));ImageDraw.Draw(empty).ellipse((8,8,72,72),fill="blue");blue=io.BytesIO();empty.save(blue,"PNG")
 doc=Document();doc.add_paragraph('图前');doc.add_picture(blue);doc.add_paragraph('图后');doc.add_picture(buf);doc.save(root/'教案'/'含图.docx')
 (root/'教案'/'损坏.pdf').write_text('PDF?')
 (root/'教案'/'空白.md').write_text('  \n   ')
 ppt=Presentation()
 for idx,title in enumerate(['再讲乙醇','先说水']):
  slide=ppt.slides.add_slide(ppt.slide_layouts[1])
  slide.shapes.title.text=title
  slide.shapes.add_picture(buf if idx else blue,Inches(1),Inches(3))
  slide.placeholders[1].text='环节'+str(idx)
  slide.notes_slide.notes_text_frame.text='演示氧氢键与结构'+str(idx)
 ids=ppt.slides._sldIdLst;ids.insert(0,ids[-1])
 ppt.save(root/'教案'/'以前的课件.pptx')
 (root/'教案'/'第二份.txt').write_text('\ufeff先放原电池'+'甲'*12400+'最后讲电解')
 (root/'教案'/'空文档.docx').write_text('x')
 (root/'教案'/'隐藏.exe').write_text('hidden')
 if not wine:
  (root/'教案'/'外部.txt').symlink_to(root/'index.html')
 else:shutil.copyfile(exe,root/'chemview.exe')
async def test(root):
 setup(root)
 cmd=StdioServerParameters(command=shutil.which('wine64') if wine else str(exe),args=[str(root/'chemview.exe'),'mcp'] if wine else ['--root',str(root),'mcp'],env=dict(os.environ))
 async with stdio_client(cmd) as streams:
  async with ClientSession(*streams) as session:
   init=await session.initialize()
   assert init.serverInfo.name=='chemview'
   tools={t.name for t in (await session.list_tools()).tools}
   assert tools=={'prepare_lesson','trace_chemistry','get_lesson','find_visuals','find_figures','search_chemistry','read_chemistry_page','read_plan','read_visual','check_citations','export_materials','library_overview','insert_pptx','search_personal_materials','save_personal_material','read_personal_material','read_chemistry_reference'},tools
   assert (await session.call_tool('library_overview',{})).isError==False
   resources=(await session.list_resources()).resources
   assert len(resources)==65
   testRes=resources[0]
   assert len(json.loads((await session.read_resource(testRes.uri)).contents[0].text)['steps'])==3
   prompts=(await session.list_prompts()).prompts
   assert len(prompts)==1
   userPrompt=(await session.get_prompt(prompts[0].name,{'plan':'比较水与氨的键角'})).messages[0].content.text
   assert '比较水与氨的键角' in userPrompt and 'prepare_lesson' in userPrompt
   print('registered',len(tools),'tools',len(resources),'lessons',len(prompts),'prompt',flush=True)
   n_ok=0;n_err=0
   async def call(name,/,fail=False,pic=False,**d):
    nonlocal n_ok,n_err
    r=await session.call_tool(name,d)
    msg=r.content[0].text
    if fail:
     assert r.isError,(name,d,str(msg)[:120])
     n_err+=1
     return msg
    assert not r.isError,(name,d,str(msg)[:200])
    n_ok+=1
    if pic:
     assert len(r.content)==2 and r.content[1].type=='image'
     raw=base64.b64decode(r.content[1].data)
     im=Image.open(io.BytesIO(raw));im.load()
     assert im.format=='JPEG'
     if name=='read_chemistry_page' and d.get('figure'):
      value=json.loads(msg)['figure'];sid=value['source']
      p=next(e for e in lib['pages'] if e['id']==sid)
      img=Image.open(app/'pages'/str(p['book'])/(str(p['pdf'])+'.webp'))
      x,y,a,b=value['crop']
      px=lambda u,w:(u*w+500)//1000
      selected=img.convert('RGB').crop((px(x,img.width),px(y,img.height),px(x+a,img.width),px(y+b,img.height)))
      scale=min(1,1550/max(selected.size))
      assert tuple(int(i*scale) for i in selected.size)==im.size
      from PIL import ImageChops,ImageStat
      err=ImageStat.Stat(ImageChops.difference(selected.resize(im.size),im.convert('RGB'))).mean
      assert max(err)<11,(sid,err)
     elif name=='read_visual':assert max(im.size)==1250
     elif d.get('picture'):
      assert json.loads(msg)['picture']['id']==d.get('picture')
      if im.width==320:
       assert im.height==180 and min(im.getpixel((304,121)))>240 and im.getpixel((32,32))[2]>210
      else:
       assert im.size==(420,160) and im.getpixel((10,28))[0]>200 and im.getpixel((10,28))[2]<70
     else:assert abs(max(im.size)-1550)<=2,im.size
     if name=='read_plan' and d.get('page')==2:
      assert im.convert('L').getextrema()[0]<150
    return json.loads(msg)
   assert '思路 草稿.docx' in await call('read_plan')
   assert '隐藏.exe' not in await call('read_plan')
   p=(await call('read_plan',name='思路 草稿.docx'))['text']
   assert all(t in p for t in ['甲烷和氨','分子的空间结构','环节二','二氧化碳','5 分钟'])
   assert 'H₂O 和 Ca²⁺' in (await call('read_plan',name='角标.docx'))['text']
   p=await call('read_plan',name='以前的课件.pptx')
   assert p['pages']==2 and p['text'].index('先说水')<p['text'].index('再讲乙醇') and '演示氧氢键与结构1' in p['text'],p
   assert '先说水' not in (await call('read_plan',name='以前的课件.pptx',page=2))['text']
   assert 'H₂O' in (await call('read_plan',name='公式.docx'))['text']
   p=await call('read_plan',name='只有图.docx')
   assert p['pictureCount']==1 and 'D-1' in p['text']
   assert (await call('read_plan',name='只有图.docx',picture='D-1',pic=True))['picture']['format']=='png'
   p=await call('read_plan',name='含图.docx')
   assert p['pictureCount']==2 and re.search('图前.*D-1.*图后.*D-2',p['text'],re.S)
   for i in [1,2]:
    await call('read_plan',name='含图.docx',picture='D-'+str(i),pic=True)
    assert (await call('read_plan',name='以前的课件.pptx',picture='S'+str(i)+'-1',pic=True))['picture']['page']==i
   for args in [dict(name='含图.docx',picture='D-3'),dict(name='以前的课件.pptx',page=2,picture='S1-1'),dict(name='含图.docx',picture='/media/test.png'),dict(name='第二份.txt',picture='D-1')]:
    await call('read_plan',fail=True,**args)
   print('OK Word Math, pictures with/without surrounding text, presentation order and alpha',flush=True)
   p=await call('read_plan',name='图文教案.pdf')
   assert p['pages']==2 and '氨分子结构' in p['text'] and '104' in p['text'] and p['imagePages']==[2],p
   for i in [1,2]:await call('read_plan',name='图文教案.pdf',page=i,image=True,pic=True)
   for args in [{'name':'空白.md'},{'name':'空白内容.docx'},{'name':'损坏.pdf'},{'name':'角标.docx','image':True},{'name':'图文教案.pdf','page':3},{'name':'以前的课件.pptx','page':3},{'name':'以前的课件.pptx','offset':-1}]:
    await call('read_plan',fail=True,**args)
   print('Word, PPTX, PDF & scan OK',flush=True)
   p=(await call('read_plan',name='第二份.txt'))
   assert p['text'].startswith('先放原电池') and p['next']==10000
   assert (await call('read_plan',name='第二份.txt',offset=p['next']))['text'].endswith('最后讲电解')
   for name in ['../../index.md','..\\tool.txt','C:\\a.txt','隐藏.exe','空文档.docx','外部.txt','/etc/test.txt']:
    await call('read_plan',name=name,fail=True)
   cats=await call('get_lesson')
   assert len(cats)==65
   trace=(await call('trace_chemistry'))['routes']
   assert len(trace)==28 and len(set(k for t in trace for k in t['ids']))==65
   for t in trace:
    v=await call('trace_chemistry',route=t['route'])
    assert v['title']==t['title'] and len(v['steps'])==len(t['ids'])
    assert all(a['visual']['id'] and a['sources'] for a in v['steps'])
   line=(await call('trace_chemistry',**{'from':'122','to':'334'}))['steps']
   assert [s['id'] for s in line]==['122','334'] and line[0]['connection']
   assert len((await call('trace_chemistry',**{'from':'422'}))['routes'])>0
   for part in [{'from':'ZX'},{'to':'123'},{'route':-1},{'route':400},{'route':2,'from':'422'}]:await call('trace_chemistry',fail=True,**part)
   lib=json.loads((root/'data/library.json').read_text())
   if not wine or '--all' in sys.argv:
    for c in lib['lessons']:
     r=await call('get_lesson',id=c['id'])
     assert len(r['lesson']['topics'])==len(c['topics']) and len(r['visuals'])>0,(c['id'],r['visuals'])
     for s in r['lesson']['steps']:assert len(s['evidence'])>=2
   print('all lesson catalogs OK',flush=True)
   await call('get_lesson',id='bad',fail=True)
   await call('prepare_lesson',segments=[],fail=True)
   q=['氨分子的孤电子对与键角','乙醇和乙酸发生酯化反应','铜锌原电池 盐桥']
   parts=(await call('prepare_lesson',segments=q))['segments']
   assert [p['segment'] for p in parts]==q
   assert all(p['pages'] and p['visuals'] and p['figures'] for p in parts)
   hits=(await call('search_chemistry',query='图2-2-17',book=4,figuresOnly=True))['pages']
   assert any(v['source']=='B4-P57' for v in hits)
   hits=(await call('search_chemistry',query='原电池',book=2))['pages']
   assert all(v['source'].startswith('B2-') for v in hits)
   for b,pg in enumerate([23,55,134,51,123],1):
    sid=f'B{b}-P{pg}';v=await call('read_chemistry_page',source=sid,pic=True,image=True)
    assert v['id']==sid and v['paper']==pg and v['book']==b
    assert (await call('read_chemistry_page',source=f"B{b}-D{v['pdf']}"))['id']==sid
   await call('read_chemistry_page',source='B5-P655',fail=True)
   fr=await call('find_figures',limit=36)
   assert fr['total']==sum(len(p['figures']) for p in lib['pages'])>=587
   seen=set()
   while True:
    seen.update(f['code'] for f in fr['figures'])
    if not fr.get('nextOffset'):break
    fr=await call('find_figures',limit=36,offset=fr['nextOffset'])
   assert len(seen)==fr['total']
   assert len(lib['tables'])==56
   for ident,tab in lib['tables'].items():
    r=await call('read_chemistry_page',figure=ident)
    assert tab==r['table'] and tab['mode']==r['figure']['tabular']
    assert all(len(t)==len(tab['columns']) for t in tab['rows'])
   assert (await call('find_figures',query='带电橡胶棒'))['figures'][0]['code']=='B4-P57#1'
   figures=[]
   for b,n,page in [(1,'图1-2-3',11),(2,'图3-3-6',112),(3,'图2-3-6',78),(4,'图2-2-17',57),(5,'图1-4-5',41)]:
    x=(await call('find_figures',query=n,book=b))['figures'][0]
    assert x['source']==f'B{b}-P{page}' and x['name']==n,x
    y=await call('read_chemistry_page',figure=x['code'],image=True,pic=True)
    assert y['figure']['crop']==x['crop']
    figures.append(x['code'])
    assert (await call('check_citations',citations=[{'source':x['source'],'figure':x['code']}]))['ok']
   for b in [4,5]:
    z=(await call('find_figures',kind='续表',book=b))['figures'][0]
    assert (await call('read_chemistry_page',figure=z['companion']))['companion']==z['code']
   for kwargs in [{'figure':'B4-P57#99'},{'figure':'B4-P57#1','source':'B3-P57'},{}]:await call('read_chemistry_page',fail=True,**kwargs)
   for kwargs in [{'offset':-1},{'book':6},{'lesson':'xyz'},{'source':'B4-P999'}]:await call('find_figures',fail=True,**kwargs)
   print('verified all',len(seen),'figure IDs, 5 image crops and continuations',flush=True)
   await call('find_visuals',lesson='655',fail=True)
   await call('find_visuals',offset=-1,fail=True)
   for off in (0,899,900,len(lib['assets'])-4,len(lib['assets'])):
    result=await call('find_visuals',limit=7,offset=off)
    assert [x['id'] for x in result]==[x['id'] for x in lib['assets'][off:off+7]]
   a=(await call('find_visuals',query='从卤代烃到乙醇',limit=2))[0]
   assert a['id']=='demos/organic/55' and a['reaction']['products'][0]['name']=='乙醇'
   assert '水溶液'in a['reaction']['conditions'] and 'B5-P117'in a['reaction']['sources']
   a=(await call('read_visual',id='demos/organic/56'))['visual']['reaction']
   assert '氢氧化钾'in a['conditions'] and any(y['formula']=='KBr' for y in a['products'])
   assets=await call('find_visuals',query='水和氨')
   assert any(v['id']=='lab/mol/H2O/NH3' for v in assets)
   print('fulltext + DOCX + visual + all five image references OK',flush=True)
   q={'source':'B4-P58','quote':'非极性分子的正、负电荷重心重合'}
   assert (await call('check_citations',citations=[q]))['ok']
   assert not any(x['ok'] for x in (await call('check_citations',citations=[q|dict(figure='B4-P57#1'),q|dict(source='B2-D999'),q|dict(quote='失配引文')]))['checked'])
   for kw in [dict(crop=[0,0,1501,130]),dict(figure='B4-P57#1',crop=[44,21,800,800])]:
    await call('read_chemistry_page',source='B4-P57',**kw,fail=True)
   await call('read_visual',id='lab/mol/Fake',fail=True)
   for id in ['lab/mol/H2O/NH3','lab/solid/NaCl','lab/cloud/1s']:
    data=await call('read_visual',id=id,image=True,geometry=True,pic=True)
    assert data['geometry'] and 'html' in data['visual']['formats']
    if id.endswith('NH3'):
     h2o=data['geometry']['lab/mol/H2O']
     assert abs(h2o['angles'][0][-1]-104.5)<.1 and len(h2o['positions'])==3
   for kw in [{},dict(lessons=['777']),dict(title='../unsafe',sources=['B3-P1']),dict(sources=['A-B']),dict(visuals=['lab/mol/Fake']),dict(figures=['B3-P999#5']),dict(sources=['B3-P1'],resolution=5500),dict(visualFormats=['exe'],lessons=['422']),dict(visuals=['table'],visualFormats=['glb']),dict(regions=[{'source':'B3-P1','crop':[1,2,-100,440]}])]:
    await call('export_materials',**kw,fail=True)
   res=await call('export_materials',title='分子空间结构',figures=figures,visuals=['lab/mol/H2O/CO2','lab/solid/NaCl'],lessons=['422'],sources=['B4-P52','B4-D141'],regions=[dict(source='B4-P53',crop=[80,148,853,174])])
   print('pdf crops done',flush=True)
   folder=root/'备课素材'/res['folder'].replace('\\','/').split('/')[-1]
   assert (folder/res['readme']).is_file()
   manifest=json.loads((folder/res['manifest']).read_text())
   assert len(manifest['materials'])==11
   def check(m):
    for ext,path in m['files'].items():
     file=folder/path
     assert file.is_file() and file.stat().st_size>150
     if ext=='png':
      im=Image.open(file);im.load()
      assert [m['width'],m['height']]==list(im.size)
      if m['id'].startswith('lab/'):assert im.convert('RGBA').getchannel('A').getextrema()==(0,255)
      else:
       assert abs(max(im.size)-2000)<=3
       p=next(e for e in lib['pages'] if e['id']==m['source'])
       img=Image.open(app/'pages'/str(p['book'])/(str(p['pdf'])+'.webp'))
       x,y,a,b=m.get('crop',[0,0,1000,1000])
       px=lambda u,w:(u*w+500)//1000
       sel=img.convert('RGB').crop((px(x,img.width),px(y,img.height),px(x+a,img.width),px(y+b,img.height)))
       if m.get('rotateClockwise'):
        assert sel.height>sel.width and im.width>im.height
        sel=sel.transpose(Image.Transpose.ROTATE_270)
       from PIL import ImageChops,ImageStat
       small=(260,round(260*im.height/im.width))
       err=ImageStat.Stat(ImageChops.difference(sel.resize(small),im.convert('RGB').resize(small))).mean
       assert max(err)<15,(m['id'],err)
     elif ext=='glb':assert file.read_bytes()[:4]==b'glTF'
     elif ext=='html':
      text=file.read_text()
      blob=json.loads(re.search('<script id="visual-data" type="application/json">([^<]+)</script>',text).group(1))
      assert blob['asset']['id']==m['id'] and blob['images'][m['source']].startswith('data:image/webp;base64,')
      assert not re.search(r'<script [^>]*src=',text)
    for a in m.get('parts',[]):check(a)
   for m in manifest['materials']:check(m)
   if not wine:shutil.copytree(folder,base/'work/demo-assets',dirs_exist_ok=True)
   r2=await call('export_materials',title='同一主题',visuals=['lab/mol/H2O'],visualFormats=['png'])
   r3=await call('export_materials',title='同一主题',visuals=['lab/mol/H2O'],visualFormats=['png'])
   assert r2['folder']!=r3['folder'] and set(r3['materials'][0]['files'])=={'png'}
   sheets=await call('export_materials',title='卤化钠表格',figures=['B4-P102#1'])
   f0=root/'备课素材'/sheets['folder'].replace('\\','/').split('/')[-1]
   t0=sheets['materials'][0]
   t1=lib['tables']['B4-P102#1']
   assert json.loads((f0/t0['files']['json']).read_text())['data']==t1
   import csv
   assert list(csv.reader((f0/t0['files']['tsv']).read_text(encoding='utf-8-sig').splitlines(),delimiter='\t'))==[t1['columns'],*t1['rows']]
   pl=[dict(filename='V01-1.glb',slide=1,left=550,top=580,width=300,height=300),
       dict(filename='V02.html',slide=1,left=500,top=250,width=400,height=300),
       dict(filename='F-B4-P57-1.png',slide=2,left=500,top=360,width=400,height=450)]
   inp=dict(batch=res['folder'],template='以前的课件.pptx',output='批注与模型.pptx',placements=pl)
   report=await call('insert_pptx',**inp)
   assert len(report['inserted'])==3
   outpath=folder/'批注与模型.pptx'
   assert outpath.is_file()
   assert [s.shapes.title.text for s in Presentation(outpath).slides]==['先说水','再讲乙醇']
   with zipfile.ZipFile(outpath) as z:
    assert z.testzip() is None
    assert any(z.read(file)==(folder/'V01-1.glb').read_bytes() for file in z.namelist() if file.endswith('.glb'))
   for wrong in [inp,{**inp,'batch':'..'},{**inp,'template':'../以前的课件.pptx'},{**inp,'output':'空的.pptx','placements':[{**pl[0],'filename':'V01.json'}]}]:
    await call('insert_pptx',**wrong,fail=True)
   print('success',n_ok,'valid',n_err,'expected rejections',init.serverInfo.version,flush=True)
with tempfile.TemporaryDirectory(prefix='只在 本地测试 ',dir=base/'work') as temp:
 asyncio.run(test(Path(temp)))

