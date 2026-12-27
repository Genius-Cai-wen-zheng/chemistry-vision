"""Use the upgraded local Code and both installed Work entries to check default and excluded teaching records."""
from state import *
from lxml import html

def audit(p,out):
    old,app,data=setup(p)
    notes={n['base']:n for n in data['personal']}
    routes=[]
    for kind,build in [('Code',app.name),('Work',app.name),('Work',old.name)]:
        with interface(p,kind,build) as c:
            assert Path(c.call('library_overview')['application'])==app
            observations=[]
            for base,query in LABELS.items():
                who=notes[base]['id']
                lesson=next(t for t in NOTES if t.get('base')==base)['content']['lessons'][0]
                for name,args in [('search_chemistry',dict(query=query)),('prepare_lesson',dict(segments=[query])),('get_lesson',dict(id=lesson))]:
                    def find(payload):
                        block=payload['segments'][0] if name=='prepare_lesson' else payload
                        return [k['id'] for k in block['personal'] or []]
                    normal=find(c.call(name,**args))
                    excluded=find(c.call(name,excludePersonal=True,**args))
                    assert who in normal and not excluded,(base,kind,name,len(normal),len(excluded))
                    observations.append(dict(base=base,tool=name,arguments=args,visibleByDefault=True,
                        returnedCount=len(normal),excludedCount=len(excluded)))
                print(kind,build,base,'3 defaults + 3 explicit exclusions',flush=True)
            routes.append(dict(kind=kind,build=build,application=app.name,checks=observations))
    assert sum(len(r['checks']) for r in routes)==54
    selected=notes['table']['id']
    with interface(p) as c:
        pub=c.call('export_materials',title='升级保留已选个人稿',personal=[selected])
    directory=Path(pub['folder'])
    assert directory.resolve().parent==p.area/'备课素材'
    row=next(v for v in read(directory/'materials.json')['materials'] if v['id']==selected)
    files=row['files']
    assert {'html','json','png','svg'}<=set(files)
    assert all((directory/rel).resolve().is_relative_to(directory) and (directory/rel).stat().st_size>50 for rel in files.values())
    public=read(directory/files['json'])
    assert public['id']==selected and public['input']['base']=='table'
    assert not public['input'].get('reason') and not public['input'].get('verified')
    doc=html.fromstring((directory/files['html']).read_text())
    carrier=json.loads(doc.xpath('//script[@id="visual-data"]/text()')[0])
    assert carrier['teacher']['revision']==public and set(carrier['images'])=={'B4-P16'}
    private=read(p.area/'个人资料'/(selected+'.json'))['input']
    markers=[private['reason'],private['verified'],'隔离合成资料的升级验收。']
    assert all(text.encode() not in f.read_bytes() for f in directory.rglob('*') if f.is_file() for text in markers)
    assert retained(p,data)
    save(out,dict(manifest=NEW,routes=routes,defaultChecks=54,excludedChecks=54,
        selectedExport=dict(base='table',formats=sorted(files),copiedSource='B4-P16',reviewFieldsAbsent=True,
            privateMarkersAbsent=len(markers),publicJsonAndHtmlMatch=True),bytes=p.cap()))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--session',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    audit(Profile(a.session),a.out)
