"""Host-independent checks of the GLB inspector in the actual model library.

Run in a built source tree, after tools/model_pack.py. The --all mode creates
real PPTX decks via the local MCP and inspects all 438 objects in the GUI.
Uses a disposable profile and the supplied demonstration. No Office or account.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZIP_DEFLATED
from xml.etree import ElementTree as ET
from tools.personalqa import prepare,server
from tools.session import chem
from tools.pptxqa import fixture
from tools.screens import sync_playwright,page,launch
from hashlib import sha256
import argparse,asyncio,json,os,shutil,base64,sys,time

out=Path('work/native-round')
decks=out/'decks'
store=Path('dist/data/media')
viewer=Path('output/ChemistryVision-3D.html')
library=json.loads(Path('dist/data/library.json').read_bytes())
stock={a['id']:store/(a['key']+'.glb')for a in library['assets']if 'glb' in a['formats'] and not a.get('parts')}
assert len(stock)==438
def sha(x):return sha256(x).hexdigest()
def datum(path,v):path.write_text(json.dumps(v,ensure_ascii=False,indent=1)+'\n',encoding='utf-8')
def snapshot():
    return dict(app=sha(Path('dist/app.js').read_bytes()),css=sha(Path('dist/app.css').read_bytes()),
                shelf=sha(viewer.read_bytes()),library=sha(Path('dist/data/library.json').read_bytes()))
def summary(raw):
    assert raw[:4]==b'glTF' and int.from_bytes(raw[8:12],'little')==len(raw)
    g=json.loads(raw[20:20+int.from_bytes(raw[12:16],'little')])
    spheres=rods=triangles=0
    for node in g['nodes']:
        if 'mesh' not in node:continue
        mesh=g['meshes'][node['mesh']]
        if mesh['name'].startswith('sphere#'):spheres+=1
        else:
            assert mesh['name'].startswith('rod#')
            rods+=1
        for p in mesh['primitives']:triangles+=g['accessors'][p['indices']]['count']//3
    return [spheres,rods,triangles]

async def generate():
    decks.mkdir(exist_ok=True,parents=True)
    register=[]
    with TemporaryDirectory(dir='work')as home:
        profile=Path(home).resolve()
        prepare(profile)
        template=profile/'教案'/'检查模板.pptx'
        fixture(template)
        original=sha(template.read_bytes())
        async with chem(profile) as call:
            for n in range(0,len(stock),24):
                ids=list(stock)[n:n+24]
                batch=await call('export_materials',title='三维文件检查',visuals=ids,visualFormats=['glb','png'])
                path=Path(batch['folder'])
                assert path.is_relative_to(profile)
                items={x['id']:x['files']['glb'] for x in batch['materials']}
                grid=[dict(filename=items[ident],slide=i//4+1,width=480,height=480,
                           left=10+500*(i%2),top=10+500*((i//2)%2))for i,ident in enumerate(ids)]
                name='objects-%03d.pptx'%(n+1)
                res=await call('insert_pptx',batch=batch['folder'],template=template.name,output=name,placements=grid)
                deck=Path(res['path'])
                assert deck==path/name and sha(template.read_bytes())==original
                with ZipFile(deck)as z:
                    members=[k for k in z.namelist()if k.lower().endswith('.glb')]
                    raw=[sha(z.read(k))for k in members]
                rows=[]
                for i,ident in enumerate(ids):
                    b=stock[ident].read_bytes()
                    assert (path/items[ident]).read_bytes()==b
                    rows.append(dict(id=ident,slide=grid[i]['slide'],sha256=sha(b),counts=summary(b)))
                assert sorted(raw)==sorted(x['sha256']for x in rows)
                shutil.copyfile(deck,decks/name)
                register.append(dict(name=name,sha256=sha(deck.read_bytes()),rows=rows))
                shutil.rmtree(path)
                print('MCP',n+len(ids),name,flush=True)
        shutil.copyfile(template,decks/'empty.pptx')
    datum(out/'decks.json',dict(stamp=snapshot(),template=original,files=register))
    return register

url='http://127.0.0.1:49847/library.html'
def browser_read(browser,engine,register,save_frames=True,complete=True):
    folder=out/engine
    folder.mkdir(exist_ok=True)
    errors=[];requested=[]
    page0=page(browser,1180,762)
    page0.set_default_timeout(30000)
    page0.on('pageerror',lambda e:errors.append(str(e)[:150]))
    page0.on('request',lambda r:requested.append(r.url.split(':',1)[0]))
    page0.context.set_offline(True)
    def block(r):
        if engine=='chromium'and r.request.url==url:
            return r.fulfill(body=viewer.read_bytes(),content_type='text/html;charset=UTF-8')
        errors.append('Unexpected request '+r.request.url[:52]);r.abort()
    page0.context.route('**/*',block)
    result=dict(browser=browser.version,stamp=snapshot(),requests=requested,errors=errors,entries=[],decks=[])
    page0.goto(url if engine=='chromium' else viewer.resolve().as_uri())
    def tap(act):
        page0.locator('#modal [data-act="'+act+'"]').tap()
    page0.locator('header [data-act="fileInfo"]').tap()
    tap('meshFile')
    def frame(tag,n):
        canvas=page0.locator('#meshArt canvas[data-busy="false"]')
        state=canvas.evaluate("""e=>({w:e.width,h:e.height,css:[e.clientWidth,e.clientHeight],
             triangles:+e.dataset.triangles,pose:e.dataset.pose.split(' ').map(Number),
             mode:e.dataset.mesh,scale:+e.dataset.zoom,png:e.toDataURL()})""")
        data=base64.b64decode(state.pop('png').split(',',1)[1])
        assert data[:8]==bytes.fromhex('89504e470d0a1a0a') and len(data)>1100
        if save_frames or n in (0,1,2,3,4,437):
            name='object-%03d-%s.png'%(n,tag)
            (folder/name).write_bytes(data);state['file']=name
        state['sha256']=sha(data)
        return state
    for spec in register:
        f=decks/spec['name']
        assert sha(f.read_bytes())==spec['sha256']
        page0.locator('#meshFile').set_input_files(f)
        page0.wait_for_function("""([n,name])=>document.querySelector('#meshTitle')?.textContent===name
            &&document.querySelectorAll('.meshList button').length===n""",arg=[len(spec['rows']),spec['name']])
        with page0.expect_download()as ev:tap('meshReport')
        downloaded=json.loads(ev.value.path().read_bytes())
        assert downloaded['slides']==9 and downloaded['identical']==len(spec['rows'])
        assert len(downloaded['rows'])==len(spec['rows'])
        result['decks'].append({'file':spec['name'],'sha256':sha(f.read_bytes()),'report':downloaded})
        for i,(record,row)in enumerate(zip(spec['rows'],downloaded['rows'],strict=True)):
            n=len(result['entries'])
            assert all(record[k]==row[k]for k in ['id','slide','sha256'])and row['state']=='same'and not row['hidden']
            if i:tap('meshRow:'+str(i))
            page0.wait_for_function("""id=>document.querySelector('#meshArt')?.dataset.id===id&&
                    document.querySelector('#meshArt canvas[data-mesh=grid]')""",arg=row['id'])
            ui=page0.locator('.meshStats dd').all_inner_texts()
            assert [int(s.replace(',',''))for s in ui]==record['counts'],(row['id'],ui)
            initial=frame('grid',n)
            assert initial['triangles']==record['counts'][2]and initial['pose']==[0,0,0,1]
            tap('meshView:right')
            tap('meshView:solid')
            page0.wait_for_function("""()=>document.querySelector('#meshArt canvas[data-mesh=solid]')""")
            turn=frame('solid',n)
            assert abs(turn['pose'][1]-.19509)<1e-5 and turn['sha256']!=initial['sha256']
            if n in (0,1,2,3,4,437):
                page0.screenshot(path=folder/('deck-%03d.png'%n))
                tap('meshView:home')
                tap('meshView:grid')
                page0.wait_for_selector('#meshArt canvas[data-mesh=grid]')
                repeat=frame('reset',n)
                assert repeat['sha256']==initial['sha256']
            result['entries'].append(dict(n=n,deck=f.name,**record,grid=initial,solid=turn))
        assert not errors,errors
        datum(folder/'result.json',result)
        print(engine,len(result['entries']),'from',len(result['decks']),'PPTX',flush=True)
    if complete:
        assert len(result['entries'])==len(stock)
        assert {x['id'] for x in result['entries']}==set(stock)
    page0.context.close()
    return result

# Negative inputs are generated separately. Results from these files never
# count toward real models or actual teaching examples.
def mutations(temp):
    files={}
    with ZipFile('dist/examples/powerpoint.zip')as z:
        ppt,=[k for k in z.namelist()if k.endswith('.pptx')]
        original=z.read(ppt)
    sample=temp/'实际课件.pptx'
    sample.write_bytes(original)
    files['sample']=sample
    from io import BytesIO
    with ZipFile(BytesIO(original))as z: parts={k:z.read(k)for k in z.namelist()}
    path='ppt/slides/_rels/slide1.xml.rels'
    info=ET.fromstring(parts[path])
    rel,=[node for node in info if node.get('Type','').endswith('/model3d')]
    name=rel.get('Target').split('/')[-1]
    base='ppt/media/'+name
    assert sha(parts[base])==sha(stock['lab/mol/H2O'].read_bytes())
    def rebuild(tag,replace):
        dest=temp/(tag+'.pptx')
        with ZipFile(dest,'w',compression=ZIP_DEFLATED,compresslevel=1)as z:
            for k,b in {**parts,**replace}.items():
                if b is not None:z.writestr(k,b)
        files[tag]=dest
    altered=bytearray(parts[base]);altered[-1]^=1
    rebuild('other',{base:bytes(altered)})
    rebuild('broken',{base:None})
    rel.set('TargetMode','External')
    rel.set('Target','https://example.invalid/no-request.glb')
    rebuild('external',{path:ET.tostring(info)})
    rel.set('TargetMode','Internal')
    rel.set('Target','../media/nonexistent.glb')
    rebuild('unused',{path:ET.tostring(info)})
    pres='ppt/presentation.xml'
    xml=ET.fromstring(parts[pres])
    order=xml.find('{*}sldIdLst')
    order[:]=list(reversed(order))
    first='ppt/slides/slide1.xml'
    slide=ET.fromstring(parts[first]);slide.set('show','0')
    rebuild('order',{pres:ET.tostring(xml),first:ET.tostring(slide)})
    thumbnail=next(k for k in parts if k.endswith('.png'))
    rebuild('invalid',{base:parts[thumbnail]})
    for label,raw in [('original',parts[base]),('otherFile',bytes(altered)),('badFile',parts[thumbnail])]:
        src=temp/(label+'.glb')
        src.write_bytes(raw);files[label]=src
    invalid=temp/'cut.pptx';invalid.write_bytes(original[:-32])
    files['short']=invalid
    fixture(temp/'blank.pptx');files['blank']=temp/'blank.pptx'
    return files

def edges(browser,engine):
    folder=out/('edge-'+engine);folder.mkdir(exist_ok=True,parents=True)
    t=page(browser,1366,768);t.set_default_timeout(23000)
    errors=[];requests=[]
    t.on('request',lambda r:requests.append(r.url.split(':',1)[0]))
    t.on('pageerror',lambda e:errors.append(str(e)[:120]))
    t.context.set_offline(True)
    def block(r):
        if engine=='chromium'and r.request.url==url:
            return r.fulfill(body=viewer.read_bytes(),content_type='text/html;charset=UTF-8')
        errors.append('external request');r.abort()
    t.context.route('**/*',block)
    t.goto(url if engine=='chromium' else viewer.resolve().as_uri())
    def tap(a):
        t.locator('#modal [data-act="'+a+'"]').tap()
    t.locator('header [data-act="fileInfo"]').tap()
    tap('meshFile')
    evidence=dict(browser=browser.version,stamp=snapshot(),cases=[],requests=requests,errors=errors)
    with TemporaryDirectory(dir='work')as tmp:
        cases=mutations(Path(tmp))
        for key in ['sample','short','other','external','broken','invalid','unused','order','blank','badFile','otherFile','original']:
            f=cases[key]
            t.locator('#meshFile').set_input_files(f)
            rec=dict(case=key,sha256=sha(f.read_bytes()),testInput=key not in ('sample','original'))
            if key=='short':
                t.locator('#meshStatus.meshError').wait_for()
                assert t.locator('#meshArt canvas, .meshList button').count()==0
                rec.update(rejected=t.locator('#meshStatus').inner_text())
            else:
                t.wait_for_function("""k=>document.querySelector('#meshTitle').textContent===k
                    &&document.querySelector('[data-act=meshReport]')&&document.querySelector('#meshArt')""",arg=f.name)
                with t.expect_download()as ev:tap('meshReport')
                record=json.loads(ev.value.path().read_bytes())
                rec.update(record)
                rows=rec['rows']
                panel=t.locator('#meshArt')
                if key in ('sample','order'):
                    want=[(1,'H2O'),(4,'CH4'),(5,'CH4'),(5,'NH3'),(6,'NH3'),(6,'H2O'),(11,'CCl4')]
                    if key=='order':want=sorted([(13-n,k)for n,k in want],key=lambda x:x[0])
                    assert [(row['slide'],row['id'].split('/')[-1]) for row in rows]==want
                    assert all(row['hidden']==(key=='order' and row['slide']==12)for row in rows)
                    assert rec['identical']==7 and rec['slides']==12
                elif key in ['external','invalid','other','broken','unused']:
                    expected=key if key!='unused' else 'broken'
                    assert len(rows)==7 and rec['identical']==6 and rows[0]['state']==expected
                    assert panel.locator('canvas').count()==0 and panel.get_attribute('data-id')is None
                    tap('meshRow:1')
                    panel.locator('canvas[data-mesh=grid]').wait_for()
                    tap('meshRow:0')
                    assert panel.locator('canvas').count()==0 and panel.get_attribute('data-id')is None
                elif key=='blank':
                    assert rec['found']==rec['identical']==0 and panel.locator('canvas').count()==0
                elif key=='original':
                    assert rec['found']==rec['identical']==1 and rows[0]['id']=='lab/mol/H2O'
                    panel.locator('canvas[data-mesh=grid]').wait_for()
                else:
                    assert rows[0]['state']==('invalid' if key=='badFile'else 'other')
                    assert not rec['identical'] and panel.locator('canvas').count()==0
            if key in ['other','order','sample','external','blank','short']:
                name=key+'.png';t.screenshot(path=folder/name);rec['screenshot']=name
            evidence['cases'].append(rec)
            datum(folder/'results.json',evidence)
            print(engine,key,rec.get('identical','rejected'),flush=True)
        tap('meshStudy')
        t.wait_for_function("document.querySelector('main').dataset.visual==='lab/mol/H2O'&&!document.querySelector('#modal').open")
        assert not errors,errors
    evidence['returnToLab']=True
    datum(folder/'results.json',evidence)
    t.context.close()

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--engines',nargs='+',choices=['firefox','chromium'],default=['chromium'])
    ap.add_argument('--all',action='store_true',help='generate and check all 438 models through PPTX')
    ap.add_argument('--reuse',action='store_true',help='read the previously generated deck fixtures for this build')
    ap.add_argument('--skip-edges',action='store_true',help='run the 438 model checks after edges were tested separately')
    opts=ap.parse_args()
    assert opts.all or not opts.skip_edges
    out.mkdir(exist_ok=True,parents=True)
    if opts.all:
        if opts.reuse:
            saved=json.loads((out/'decks.json').read_bytes())
            assert saved['stamp']==snapshot()
            register=saved['files']
        else:register=asyncio.run(generate())
    with sync_playwright()as pc:
        for key in opts.engines:
            with (pc.firefox.launch() if key=='firefox' else launch(pc,False))as web:
                if not opts.skip_edges:edges(web,key)
                if opts.all:browser_read(web,key,register)
