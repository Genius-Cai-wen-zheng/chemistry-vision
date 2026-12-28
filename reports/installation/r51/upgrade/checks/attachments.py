"""Use the installed Skill example, inspect its HTML and GLB, and trace PPTX model relationships."""
from state import *
import re,math,posixpath,zipfile,struct
from lxml import etree as ET

METHANE='lab/mol/CH4'
AMMONIA='lab/mol/NH3'
def sha_raw(b):return hashlib.sha256(b).hexdigest()

def checked_model(raw,geom):
    magic,version,length,n,tag=struct.unpack_from('<4sIIII',raw)
    assert (magic,version,length,tag)==(b'glTF',2,len(raw),0x4e4f534a)
    meta=json.loads(raw[20:20+n])
    assert meta['asset']['version']=='2.0' and not meta['buffers'][0].get('uri')
    size,kind=struct.unpack_from('<II',raw,20+n)
    assert kind==0x004e4942 and 28+n+size==len(raw)
    assert size-3<=meta['buffers'][0]['byteLength']<=size
    positions=geom['positions']
    nodes=meta['nodes']
    centers=[node['translation'] for node in nodes[1:len(positions)+1]]
    xyz=[atom[1:] for atom in positions]
    # Translation or a uniform change of units cancels in these independent angle checks.
    def angle(points):
        u,v=([a-b for a,b in zip(o,points[0])] for o in points[1:3])
        return math.degrees(math.acos(sum(a*b for a,b in zip(u,v))/math.hypot(*u)/math.hypot(*v)))
    src,glb=angle(xyz),angle(centers)
    assert abs(src-glb)<0.01,(src,glb)
    scales=[math.dist(a,b)/math.dist(x,y) for i,(a,x) in enumerate(zip(centers,xyz,strict=True))
            for b,y in zip(centers[:i],xyz[:i],strict=True)]
    assert max(scales)-min(scales)<1e-4
    return dict(sha256=sha_raw(raw),atoms=[r[0] for r in positions],angleIndices=[2,1,3],
                fromGeometry=round(src,5),fromGlbSpheres=round(glb,5),
                minDistanceRatio=min(scales),maxDistanceRatio=max(scales),source=geom['source'])

def html_engine(path,app):
    stage=(app/'data/stage.html').read_bytes()
    front,end=stage.split(b'__CHEM_ASSET_8B3D__')
    raw=path.read_bytes()
    assert raw.startswith(front) and raw.endswith(end)
    data=json.loads(raw[len(front):-len(end)])
    return dict(sha256=sha_raw(raw),stage=sha_raw(stage),asset=data['asset']['id'],pages=sorted(data['images']))

def pptx_models(app,db):
    # Resolve presentation order and slide relationships separately from the viewer.
    r='{http://schemas.openxmlformats.org/officeDocument/2006/relationships}'
    def xml(z,part):
        return ET.fromstring(z.read(part),ET.XMLParser(no_network=True,resolve_entities=False))
    def target(z,part,ref,suffix):
        root=posixpath.dirname(part)
        rels=xml(z,posixpath.join(root,'_rels',posixpath.basename(part)+'.rels'))
        row,=[node for node in rels if node.get('Id')==ref]
        assert row.get('Type').endswith('/'+suffix) and row.get('TargetMode')!='External'
        return posixpath.normpath(posixpath.join(root,row.get('Target'))).lstrip('/')
    by_hash={k:v for k,v in db.items() if k.endswith('.glb')}
    known={value:key for key,value in by_hash.items()}
    assert len(by_hash)==438
    stage=(app/'data/stage.html').read_bytes()
    front,end=stage.split(b'__CHEM_ASSET_8B3D__')
    companions={}
    archive={}
    with zipfile.ZipFile(app/'examples/powerpoint.zip') as pack:
        file,=[s for s in pack.namelist() if s.lower().endswith('.pptx')]
        for name in pack.namelist():
            payload=pack.read(name)
            archive[name]=sha_raw(payload)
            if name==file:raw=payload
            if not name.endswith('.html'):continue
            assert payload.startswith(front) and payload.endswith(end)
            data=payload[len(front):-len(end)]
            companions[name]=dict(asset=json.loads(data)['asset']['id'],dataSha256=sha_raw(data),slides=[])
        assert len(companions)==7 and len(archive)==11
    checks=[]
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        part='ppt/presentation.xml'
        order=xml(z,part).find('{*}sldIdLst')
        for index,item in enumerate(order,1):
            page=target(z,part,item.get(r+'id'),'slide')
            slide=xml(z,page)
            rels=xml(z,posixpath.join(posixpath.dirname(page),'_rels',posixpath.basename(page)+'.rels'))
            links={element.get(r+'id') for element in slide.findall('.//{*}hlinkClick')}
            for rel in rels:
                name=rel.get('Target')
                if name and name.endswith('.html'):
                    assert name in companions and rel.get('Id') in links
                    assert rel.get('TargetMode')=='External' and rel.get('Type').endswith('/hyperlink')
                    companions[name]['slides'].append(index)
            for model in slide.findall('.//{http://schemas.microsoft.com/office/drawing/2017/model3d}model3d'):
                glb=target(z,page,model.get(r+'embed'),'model3d')
                digest=sha_raw(z.read(glb))
                assert digest in known and sha(app/known[digest])==digest
                checks.append(dict(slide=index,hidden=slide.get('show') in ('false','0'),
                    entry=glb,resource=known[digest],sha256=digest))
    assert len(checks)==7
    assert all(len(v['slides'])==1 for v in companions.values())
    return dict(build=app.name,pptxSha256=sha_raw(raw),slides=len(order),modelLinks=checks,
                components=archive,companions=companions,matchedStage=sha_raw(stage))

def audit(p,out):
    old,app,seed=setup(p)
    db=read(app/'distribution.json')['files']
    decks=[pptx_models(b,read(b/'distribution.json')['files']) for b in (old,app)]
    assert decks[0]['modelLinks']==decks[1]['modelLinks']
    assert decks[0]['pptxSha256']==decks[1]['pptxSha256']
    assert decks[0]['companions']==decks[1]['companions']
    a,b=[item['components'] for item in decks]
    assert a.keys()==b.keys() and {k for k in a if a[k]!=b[k]}==set(decks[0]['companions'])
    before=read(p.folder/'old-attachment.json')
    after=read(p.folder/'new-attachment.json')
    def artifact(root,g,ext):return p.area/'备课素材'/root['folder']/root[g][ext]
    earlier=html_engine(artifact(before,'raw','html'),old)
    oldPersonal=html_engine(artifact(before,'personal','html'),old)
    revised=html_engine(artifact(after,'personal','html'),app)
    assert earlier['stage']==oldPersonal['stage']!=revised['stage']
    assert earlier['asset']==oldPersonal['asset']==revised['asset']==WATER
    assert oldPersonal['pages']==revised['pages']==['B4-P44','B4-P57']
    source=(p.cfg/SKILL/'references/visuals.md').read_text()
    request=json.loads(re.findall(r'```json\s*([\s\S]+?)\s*```',source)[0])
    assert request['visuals']==[PAIR,METHANE,'explore/x4-pairs']
    assert request['figures']==['B4-P57#1'] and request['lessons']==['422']
    records=[]
    paths={'oldHtml':str(artifact(before,'raw','html')),'teacherHtml':str(artifact(after,'personal','html'))}
    for kind,build in routes(old,app):
        with interface(p,kind,build) as c:
            assert Path(c.call('library_overview')['application'])==app
            if kind=='Code':
                proof=c.call('export_materials',**request)
                root=Path(proof['folder'])
                assert root.resolve().parent==p.area/'备课素材'
                skill={v['id']:v for v in read(root/'materials.json')['materials']}
                assert set(skill)=={*request['visuals'],*request['figures'],*request['lessons']}
                skill_data=dict(input=request,verifiedIds=sorted(skill),files=len(tree(root)),
                                figureSha256=sha(root/skill['B4-P57#1']['files']['png']))
            batch=c.call('export_materials',title='课堂模型比对',visuals=[WATER,PAIR,METHANE],
                         visualFormats=['html','png','glb','json'])
            folder=Path(batch['folder'])
            assert folder.resolve().parent==p.area/'备课素材' and (folder/'资料说明.md').is_file()
            views={v['id']:v for v in read(folder/'materials.json')['materials']}
            assert set(views)=={WATER,PAIR,METHANE}
            parts={v['id']:v for v in views[PAIR]['parts']}
            assert set(parts)=={WATER,AMMONIA}
            for ext in ('png','glb','json'):
                assert sha(folder/views[WATER]['files'][ext])==sha(folder/parts[WATER]['files'][ext])
                assert sha(folder/views[WATER]['files'][ext])==sha(artifact(before,'raw',ext))==sha(artifact(after,'model',ext))
            pages={}
            for key in views:
                f=folder/views[key]['files']['html']
                pages[key]=html_engine(f,app)
                assert pages[key]['asset']==key and pages[key]['pages']
                if key in skill:assert sha(f)==sha(root/skill[key]['files']['html'])
            models={}
            for key,item in {**parts,METHANE:views[METHANE]}.items():
                meta=c.call('read_visual',id=key,geometry=True,image=True)
                model=read(folder/item['files']['json'])
                assert model==meta['geometry'][key]
                glb=folder/item['files']['glb']
                raw=glb.read_bytes()
                details=checked_model(raw,model)
                assert details['sha256'] in {v for k,v in db.items() if k.endswith('.glb')}
                assert abs(details['fromGeometry']-{WATER:104.5,AMMONIA:107.0,METHANE:109.5}[key])<1.0
                models[key]=details
            if kind=='Code':
                paths.update(currentHtml=str(folder/views[WATER]['files']['html']),pairHtml=str(folder/views[PAIR]['files']['html']),
                             currentGlb=str(folder/views[WATER]['files']['glb']))
            records.append(dict(kind=kind,build=build,application=app.name,pages=pages,models=models,
                                singleMatchesPair=True,personalMatchesSource=True))
            print('Exported classroom models',kind,build,[(k,v['fromGlbSpheres']) for k,v in models.items()],flush=True)
    for field in ('pages','models'):
        assert records[0][field]==records[1][field]==records[2][field]
    assert retained(p,seed)
    save(p.folder/'paths.json',paths)
    save(out,dict(manifest=NEW,routes=records,skillExample=skill_data,earlierStandalone=earlier,
        earlierPersonal=oldPersonal,revisedPersonal=revised,examples=decks,officePlayback=False,bytes=p.cap()))

if __name__=='__main__':
    signal.alarm(820)
    audit(*evidence_args())
