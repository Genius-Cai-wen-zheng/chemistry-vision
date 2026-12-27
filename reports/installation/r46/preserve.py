"""Document byte-level persistence without retaining synthetic names, notes, or the workspace."""
from inspect_upgrade import *
from consistency import db_of,normalize
from contextlib import closing
import fitz

def check(profile,out):
    old,current,seed=setup(profile)
    preserved(profile,seed)
    evidence=[]
    for folder,items in sorted(seed['documents'].items()):
        got=tree(profile.area/folder)
        for j,(name,digest) in enumerate(sorted(items.items()),1):
            assert got[name]==digest
            evidence.append(dict(folder=folder,position=j,old=digest,afterDisconnect=got[name]))
    assert len(evidence)==25
    original=read(profile.folder/'before.json')
    cfg=profile.cfg/'mcp.json'
    assert read(cfg)==original['mcp']
    assert read(cfg)['notes']==dict(big=9007199254740993,dec=1.05)
    assert set(read(cfg)['mcpServers'])=={'teacher'}
    guide=profile.area/'题库/说明.md'
    assert tree(guide.parent)=={'说明.md':seed['bankGuide']}
    refs={'B3-P14':(14,'检流计的指针均发生了偏转'),'B3-P135':(135,'用碱式滴定管向其中滴加NaOH溶液')}
    controls=[]
    table=[]
    for app in (old,current):
        assert app.resolve().is_relative_to(profile.home)
        c=Session(profile,dict(command=str(app/'chemview'),args=['mcp']),profile.home)
        try:
            assert Path(c.call('library_overview')['application'])==app
            visual=c.call('read_visual',id='table',image=True)
            assert visual['visual']['formats']==['html','png'] and not visual.get('steps')
            step=c.rpc('tools/call',dict(name='read_visual',arguments=dict(id='table',step=1,image=True)))
            assert step.get('isError') and '0 个分步状态' in step['content'][0]['text'],step['content'][0]['text'][:100]
            table.append(dict(build=app.name,formats=visual['visual']['formats'],pixels=list(c.image_size),stepOneRejected=True))
            print('Table visual read, unsupported step declined',app.name,flush=True)
            book=next((app/'books').glob('*-03.pdf'))
            pages=read(app/'data/library.json')['pages']
            with closing(db_of(app)) as db, fitz.open(book) as pdf:
                for k,(paper,quotation) in refs.items():
                    n=paper+6
                    mp=c.call('read_chemistry_page',source=k,image=True)
                    js=next(x for x in pages if x['id']==k)
                    sql=db.execute('select paper,pdf,body from pages where source=?',(k,)).fetchone()
                    assert (paper,n)==sql[:2]==(js['paper'],js['pdf'])==(mp['paper'],mp['pdf'])
                    assert all(normalize(quotation) in normalize(raw) for raw in [pdf[n-1].get_text(),sql[2],js['text'],mp['text']]),k
                    controls.append(dict(build=app.name,source=k,paper=paper,pdf=n,
                        quoteSha256=hashlib.sha256(quotation.encode()).hexdigest(),pdfTextMatch=True,dbMatch=True,libraryMatch=True,mcpMatch=True))
                    print('Control source confirmed',app.name,k,n,flush=True)
        finally:c.close()
    assert read(cfg)==original['mcp'] and read(profile.area/'current.json')['build']==current.name
    assert preserved(profile,seed)
    save(out,dict(before=OLD,after=NEW,originalFiles=evidence,guideSha256=sha(guide),mcpSettingsMatch=True,
        originalMcpSha256=original['config']['mcp.json'],afterMcpSha256=sha(cfg),numericValuesPreserved=True,
        controlPages=controls,tableTool=table,ok=True))
if __name__=='__main__':
    signal.alarm(380)
    check(*get_options())
