"""Compare the original eight approved records under both installed builds."""
from inspect_upgrade import *

CONTROL='B3-P14'

def compare(profile,out):
    previous,current,seed=setup(profile)
    original=by_base(seed)
    profiles=[]
    for app in (previous,current):
        assert app.resolve().is_relative_to(profile.home)
        c=Session(profile,dict(command=str(app/'chemview'),args=['mcp']),profile.home)
        try:
            assert Path(c.call('library_overview')['application'])==app
            expected=original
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
                assert preview==note['previewSha256']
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
    save(out,dict(before=OLD,after=NEW,preUpgradeRecords=8,
        independentControl=dict(createdBy=previous.name,when='before shell upgrade, on original installation',base=CONTROL),
        observations=profiles,changedAssociationSamples=5,unchangedDemoSuspended=True,unattachedAndPageBoundPreserved=True,
        ok=True))
if __name__=='__main__':
    signal.alarm(480)
    compare(*get_options())
