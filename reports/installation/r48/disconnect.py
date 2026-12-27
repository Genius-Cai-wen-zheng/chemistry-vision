"""Check guard behavior, reversibility, and independent old/new Work bridge routing."""
from inspect_upgrade import *
from guide_check import probe_prompts

def check(profile,out):
    previous,current,seed=setup(profile)
    hooks=probe_prompts(profile,previous,current)
    box=profile.folder
    notes=by_base(seed)
    events=read(box/'reviews.json')
    child=(box/'new-version.txt').read_text()
    assert child==events['demos/ions']['child']
    rejected=[]
    with synthetic_review(profile,current) as review:
        for base in LABELS:
            oldkey=notes[base]['id']
            newkey=events[base]['child']
            parent=read(profile.area/'个人资料'/(oldkey+'.json'))
            revision=read(profile.area/'个人资料'/(newkey+'.json'))
            assert parent['previewDigests']==revision['previewDigests']
            same_style=lambda x: {k:(v.lower() if isinstance(v,str) and v.startswith('#') else v) for k,v in x['input']['style'].items()}
            assert same_style(parent)==same_style(revision)
            try:
                review('preflight',parent=oldkey,styleOnly=True,style=parent['input']['style'],
                       reason='隔离测试外观修改路径',verified='完整核对父版与底稿图文后检查程序阻止外观捷径。',
                       evidence=parent['input']['evidence'])
            except RuntimeError as e:
                assert '完整复核后另存' in str(e),str(e)
                rejected.append(base)
            else:raise AssertionError('Changing style alone must not re-activate outdated source data.')
            print('Style-only branch declined',base,flush=True)
    before=read(box/'before.json')
    shortcut=next(profile.area.glob('07*.command'))
    docs={d:tree(profile.area/d) for d in ('个人资料','教案','题库','备课素材')}
    def stable():
        preserved(profile,seed)
        for folder,snapshot in docs.items():assert tree(profile.area/folder)==snapshot
        assert read(profile.area/'current.json')['build']==current.name
    def disconnected():
        assert read(profile.cfg/'mcp.json')==before['mcp']
        assert sha(profile.cfg/'config.toml')==before['config']['config.toml']
        assert sha(profile.cfg/'skills/teacher/SKILL.md')==before['config']['skills/teacher/SKILL.md']
        assert not (profile.cfg/'skills/high-school-chemistry').exists()
        stable()
    connected(profile,current)
    profile.run([shortcut]);disconnected()
    exact=sha(profile.cfg/'mcp.json')==before['config']['mcp.json']
    profile.run([shortcut]);disconnected()
    with interface(profile,'Work',previous.name) as c:
        assert Path(c.call('library_overview')['application'])==current
        assert child in [r['id'] for r in c.call('search_chemistry',query='氯化银沉淀')['personal']]
    print('Repeated disconnect preserved classroom data and left the independent Work bridge functional.',flush=True)
    profile.run([current/'chemview','register','--v2'])
    connected(profile,current)
    with interface(profile) as c:
        assert Path(c.call('library_overview')['application'])==current
        assert child in [r['id'] for r in c.call('get_lesson',id='122')['personal']]
    stable()
    profile.run([shortcut]);disconnected()
    save(out,dict(manifest=NEW,hookChecks=hooks,styleOnlyBlocked=True,rejectedBases=rejected,styleColorsAndLayoutEqual=True,reviewSnapshotsByteIdentical=True,
        mcpSettingsRestored=True,mcpByteIdentical=exact,originalTomlByteIdentical=True,originalSkillByteIdentical=True,
        launcher='07',disconnectChecks=3,secondDisconnectIdempotent=True,workIndependentAfterDisconnect=True,
        codeReconnected=True,recoveredVersionFoundAfterReconnect=True,teacherAndExportFilesRetained=sum(len(x) for x in docs.values()),
        bytesAtCheck=profile.cap(),ok=True))
if __name__=='__main__':
    signal.alarm(720)
    check(*get_options())
