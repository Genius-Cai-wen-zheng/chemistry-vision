"""After the standard upgrade, use the archived build directly for a separate page-bound control."""
from inspect_upgrade import *

CONTROL='B3-P14'
NOTE=dict(base=CONTROL,style={},content=dict(title='庚班的教材原页记录',group='隔离页码对照',lessons=['312'],
     summary='图中两种装置的检流计指针都发生偏转。',scope='限于第十四页实验所示的两种装置。'),
     reason='单独检验直接绑定教材页的个人稿',verified='核实原书所述现象和适用装置，区分演示与独立教材原页。',
     evidence=[dict(ref=CONTROL,locator='实验讨论下方段落',finding='两套装置的检流计指针均发生了偏转。')])

def compare(profile,out):
    previous,current,seed=setup(profile)
    original=by_base(seed)
    profiles=[]
    extraFile=profile.folder/'paper.json'
    for app in (previous,current):
        assert app.resolve().is_relative_to(profile.home)
        c=Session(profile,dict(command=str(app/'chemview'),args=['mcp']),profile.home)
        try:
            assert Path(c.call('library_overview')['application'])==app
            if app==previous and not extraFile.exists():
                c.call('read_chemistry_page',source=CONTROL,image=True)
                draft=c.call('save_personal_material',**NOTE)
                assert draft['status']=='草稿'
                save(extraFile,dict(id=draft['id'],base=CONTROL,approved=False))
            page=read(extraFile)
            if app==previous and not page['approved']:
                with synthetic_review(profile,previous) as review:
                    assert review('evidence',ref=CONTROL)['preview']
                    doc=review('read',id=page['id'],image=True)
                    assert doc['preview'] and doc['revision']['input']['base']==CONTROL
                    assert review('choose',id=page['id'],digest=doc['digest'],use=True,note='隔离测试直接关联教材页的个人资料。')['use']
                    page['approved']=True
                    save(extraFile,page)
            expected={**original,CONTROL:page}
            listed=c.call('search_personal_materials',allVersions=True)['items']
            selected={x['id'] for x in c.call('search_personal_materials')['items']}
            assert len(listed)==len(expected)==8
            measured=[]
            for key,note in expected.items():
                item=c.call('read_personal_material',id=note['id'],image=True)
                status=item['summary']['status']
                preview=hashlib.sha256(c.last_image).hexdigest()
                base=item['revision']['baseHash']
                assert item['revision']['input'].get('base')==key
                if key!=CONTROL:assert preview==note['previewSha256']
                should='底稿有更新' if app==current and key not in (None,CONTROL) else '已选用'
                assert status==should and (note['id'] in selected)==(should=='已选用'),(key,status)
                measured.append(dict(base=key,status=status,inDefault=note['id'] in selected,immutableBaseHash=base,previewSha256=preview))
            print(app.name,[(i['base'],i['status']) for i in measured],flush=True)
            lib=read(app/'data/library.json')
            control=next(k for k in lib['assets'] if k['id']=='demos/ph')
            profiles.append(dict(build=app.name,stageTrimmedSha256=hashlib.sha256((app/'data/stage.html').read_bytes().strip()).hexdigest(),
                unchangedDemoMetadataSha256=hashlib.sha256(json.dumps(control,sort_keys=True,ensure_ascii=False).encode()).hexdigest(),
                textbookJsSha256=sha(app/'pages/3/20.js'),readings=measured))
        finally:c.close()
    before,after=profiles
    for x,y in zip(before['readings'],after['readings'],strict=True):
        for field in ('base','immutableBaseHash','previewSha256'):assert x[field]==y[field]
    for field in ('unchangedDemoMetadataSha256','textbookJsSha256'):assert before[field]==after[field]
    assert before['stageTrimmedSha256']!=after['stageTrimmedSha256']
    assert read(profile.area/'current.json')['build']==current.name
    assert preserved(profile,seed)
    save(out,dict(before=OLD,after=NEW,preUpgradeRecords=7,
        independentControl=dict(createdBy=previous.name,when='after shell upgrade, via installed old program',base=CONTROL),
        observations=profiles,changedAssociationSamples=5,unchangedDemoSuspended=True,unattachedAndPageBoundPreserved=True,
        ok=True))
if __name__=='__main__':
    signal.alarm(480)
    compare(*get_options())
