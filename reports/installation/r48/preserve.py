"""Document byte-level persistence without retaining synthetic names, notes, or the workspace."""
from inspect_upgrade import *
from consistency import db_of,normalize
from contextlib import closing
import fitz,difflib
from lxml import html
from guide_check import TERMS

def check(profile,out):
    old,current,seed=setup(profile)
    preserved(profile,seed)
    guidance=[]
    for file in TERMS:
        previous=(old/file).read_text().splitlines()
        updated=(current/file).read_text().splitlines()
        delta=list(difflib.unified_diff(previous,updated,n=0))
        added=sum(z.startswith('+') and not z.startswith('+++') for z in delta)
        removed=sum(z.startswith('-') and not z.startswith('---') for z in delta)
        assert added>0 and not removed
        guidance.append(dict(file=file,addedLines=added,removedLines=removed))
    evidence=[]
    for folder,items in sorted(seed['documents'].items()):
        got=tree(profile.area/folder)
        for j,(name,digest) in enumerate(sorted(items.items()),1):
            assert got[name]==digest
            evidence.append(dict(folder=folder,position=j,old=digest,afterDisconnect=got[name]))
    assert len(evidence)==28
    original=read(profile.folder/'before.json')
    cfg=profile.cfg/'mcp.json'
    assert read(cfg)==original['mcp']
    assert read(cfg)['notes']==dict(big=9007199254740993,dec=1.05)
    assert set(read(cfg)['mcpServers'])=={'teacher'}
    guide=profile.area/'题库/说明.md'
    assert tree(guide.parent)=={'说明.md':seed['bankGuide']}
    refs={'B3-P14':(14,'检流计的指针均发生了偏转'),'B3-P135':(135,'用碱式滴定管向其中滴加NaOH溶液')}
    audit=[]
    reviews=read(profile.folder/'reviews.json')
    prior=by_base(seed)
    for base in LABELS:
        prior_record,child=[read(profile.area/'个人资料'/(uid+'.json')) for uid in (prior[base]['id'],reviews[base]['child'])]
        assert prior_record['input']['content']==child['input']['content']
        assert prior_record['input']['evidence']==child['input']['evidence']
        assert prior_record['previewDigests']==child['previewDigests']
        assert prior_record['scientificHash']!=child['scientificHash'] and prior_record['baseHash']!=child['baseHash']
        audit.append(dict(base=base,equalContent=True,equalEvidence=True,equalPreviews=True,
            differentBaseHash=True,previousScientificHash=prior_record['scientificHash'],currentScientificHash=child['scientificHash']))
    selected=reviews['table']['child']
    export_root=profile.area/'备课素材'
    selected_outputs=[]
    for i in export_root.glob('*/materials.json'):
        data=read(i)
        for m in data['materials']:
            if m['id']==selected:selected_outputs.append((i.parent,m))
    assert len(selected_outputs)==1
    directory,record=selected_outputs[0]
    output=record['files']
    public=read(directory/output['json'])
    doc=html.fromstring((directory/output['html']).read_text())
    carrier=json.loads(doc.xpath('//script[@id="visual-data"]/text()')[0])
    assert carrier['teacher']['revision']==public
    assert set(carrier['images'])=={'B4-P16'}
    assert not public['input'].get('reason') and not public['input'].get('verified')
    local=read(profile.area/'个人资料'/(selected+'.json'))
    personal_markers=[local['input']['reason'],local['input']['verified'],'隔离复核，原页、底稿与讲解范围一致。']
    assert all(len(x)>6 for x in personal_markers)
    files=[a for a in directory.rglob('*') if a.is_file()]
    for a in files:
        raw=a.read_bytes()
        assert all(x.encode() not in raw and json.dumps(x,ensure_ascii=True)[1:-1].encode() not in raw for x in personal_markers)
    privacy=dict(exported='table',teacherHtmlMatchesPublicJson=True,includedPages=sorted(carrier['images']),
                 privateFieldsAbsent=True,privateTextMarkersNotFound=len(personal_markers),checkedFiles=len(files))
    print('Checked public table revision and classroom copy',len(files),'files',flush=True)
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
        personalExport=privacy,guideDiff=guidance,controlPages=controls,tableTool=table,versionComparison=audit,ok=True))
if __name__=='__main__':
    signal.alarm(380)
    check(*get_options())
