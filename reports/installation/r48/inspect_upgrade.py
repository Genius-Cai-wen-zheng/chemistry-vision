"""Check the new routing, unchanged user files, and actual selected status before recovery."""
from seed import *
from guide_check import verify_guides

TARGETS={
    'demos/ions':('B1-P61',['B1-P58','B3-P120']),
    'demos/cell':('B3-P14',['B3-P24','B3-P25']),
    'demos/cell/electrolysis':('B3-P24',['B3-P14','B3-P25']),
    'demos/balance':('B3-P84',['B3-P87','B3-P88','B3-P85']),
    'table':('B4-P16',['B4-P18','B4-P21','B4-P23','B4-P26','B2-P14']),
}
LABELS={'demos/ions':'氯化银沉淀','demos/cell':'双液铜锌原电池','demos/cell/electrolysis':'电解熔融氯化钠',
        'demos/balance':'工业合成氨','table':'元素周期表','demos/ph':'强酸强碱滴定'}
def by_base(original):
    notes={x['base']:x for x in original['personal']}
    assert len(notes)==8 and set(notes)=={*TARGETS,None,'demos/ph','B3-P14'}
    return notes
def setup(profile):
    old=Path(read(profile.folder/'old.json')['app'])
    app=Path(read(profile.folder/'upgraded.json')['app'])
    original=read(profile.folder/'seed.json')
    assert sha(old/'distribution.json')==OLD and sha(app/'distribution.json')==NEW
    assert read(profile.area/'current.json')['build']==app.name
    return old,app,original

def preserved(profile,original):
    for sub,items in original['documents'].items():
        for name,value in items.items():
            assert sha(profile.area/sub/name)==value,(sub,name)
    assert tree(profile.area/'题库')=={'说明.md':original['bankGuide']}
    return {sub:len(items) for sub,items in original['documents'].items()}

def connected(profile,app):
    baseline=read(profile.folder/'before.json')
    mcp=read(profile.cfg/'mcp.json')
    cmd=mcp['mcpServers'].pop('chemview')
    assert mcp==baseline['mcp']
    assert cmd['command']==str(app/'chemview') and cmd['args']==['mcp']
    settings=tomllib.loads((profile.cfg/'config.toml').read_text())
    assert len(settings['hooks'])==2 and app.name in settings['hooks'][-1]['command']
    assert settings['hooks'][0]=={'event':'SessionStart','command':'echo teacher'}
    assert sha(profile.cfg/'skills/teacher/SKILL.md')==baseline['config']['skills/teacher/SKILL.md']
    assert tree(profile.cfg/'skills/high-school-chemistry')==tree(app/'skill')
    launchers=list(profile.area.glob('*.command'))
    assert len(launchers)==11
    assert all(app.name in f.read_text() for f in launchers),[f.name for f in launchers if app.name not in f.read_text()]
    return len(launchers)

def check(profile,out):
    old,app,original=setup(profile)
    stats=preserved(profile,original)
    starts=connected(profile,app)
    docs=verify_guides(profile,old,app)
    notes=by_base(original)
    rejected_exports=[]
    unchanged={notes[None]['id'],read(profile.folder/'paper.json')['id']}
    with interface(profile) as c:
        assert 'CV-UPGRADE-48' in c.call('read_plan',name=PLAN)['text']
        active=c.call('search_personal_materials')['items']
        assert {x['id'] for x in active}==unchanged
        items=c.call('search_personal_materials',allVersions=True)['items']
        assert len(items)==8
        statuses=[]
        for base,item in notes.items():
            expected='底稿有更新' if base in LABELS else '已选用'
            rec=c.call('read_personal_material',id=item['id'],image=True)
            assert rec['summary']['status']==expected
            assert hashlib.sha256(c.last_image).hexdigest()==item['previewSha256']
            print('Preserved',base,expected,flush=True)
            statuses.append(dict(base=base,before='已选用',after=expected,previewPreserved=True,previewSha256=item['previewSha256']))
        storage=profile.area/'备课素材'
        before=tree(storage)
        directories=sorted(x.name for x in storage.iterdir())
        for base in LABELS:
            tag=notes[base]['id']
            result=c.rpc('tools/call',dict(name='export_materials',arguments=dict(title='应当拒绝旧稿',personal=[tag])))
            assert result.get('isError'),base
            error=result['content'][0]['text']
            assert '尚未选用' in error and tag in error,(base,error[:160])
            assert tree(storage)==before and directories==sorted(x.name for x in storage.iterdir())
            rejected_exports.append(dict(base=base,error=error.replace(tag,'<原稿编号>'),noFileCreated=True))
            print('Refused stale export',base,flush=True)
    with synthetic_review(profile,app) as review:
        for tag,v in notes.items():
            if tag not in LABELS:continue
            prior=review('read',id=v['id'],image=True)
            for ref in [t['ref'] for t in prior['revision']['input']['evidence']]+[tag]:
                assert review('evidence',ref=ref)['preview']
            try:
                review('choose',id=v['id'],digest=prior['digest'],use=True,note='隔离测试旧版直接选用应被阻止。')
            except RuntimeError as err:
                assert '底稿已变动' in str(err) and '另存' in str(err),str(err)
                print('Direct re-selection declined',tag,flush=True)
            else:raise AssertionError('Stale unchanged version was made active')
    host_results=[]
    batches=[]
    entries=[('Code',app.name),('Work',app.name),('Work',old.name)]
    for i,demo in enumerate(TARGETS):
        kind,which=entries[i%3]
        with interface(profile,kind,which) as c:
            overview=c.call('library_overview')
            assert Path(overview['application'])==app and Path(overview['workspace'])==profile.area
            primary,additional=TARGETS[demo]
            info=c.call('read_visual',id=demo,image=True)
            assert info['visual']['source']==primary and info['visual']['additional']==additional
            print(kind,which,'application',app.name,'read_visual',demo,list(info),flush=True)
            result=c.call('export_materials',title='升级验收'+str(i+1),visuals=[demo],visualFormats=['html'])
            folder=Path(result['folder'])
            assert folder.resolve().parent==profile.area/'备课素材'
            manifest=read(folder/'materials.json')
            item=next(x for x in manifest['materials'] if x['id']==demo)
            assert item['source']==primary and item['related']==additional,item.get('related')
            page=folder/item['files']['html']
            assert page.is_file() and (folder/'资料说明.md').exists()
            batches.append(dict(demo=demo,name=page.name,file=str(page),sha256=sha(page)))
            host_results.append(dict(client=kind,bridgeBuild=which if kind=='Work' else None,application=app.name,tools=len(c.tools),export=demo,readVisualPixels=list(c.image_size)))
    save(profile.folder/'batches.json',batches)
    save(out,dict(before=OLD,after=NEW,normalShellInstall=True,workspaceReused=True,
          userFilesPreserved=stats,planReadable=True,bankInitiallyEmpty=True,bankAfterUpgrade=['说明.md'],
          configPreserved=True,launchersUpdated=starts,bindings=host_results,personal=statuses,directReuseOfStaleBlocked=True,directReuseRejections=len(LABELS),
          staleExportRejections=rejected_exports,installedGuides=docs,
          bytesAtCheck=profile.cap(),ok=True))

def get_options():
    p=argparse.ArgumentParser()
    p.add_argument('--session',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    o=p.parse_args()
    assert not o.out.exists()
    return Profile(o.session),o.out
if __name__=='__main__':
    signal.alarm(620)
    check(*get_options())
