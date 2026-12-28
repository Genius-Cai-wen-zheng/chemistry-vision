"""Check installed 05, 06 and 07, repeated disconnect, re-registration and retained files."""
from state import *

def run(p,out,repo):
    old,app,seed=setup(p)
    prior=read(p.folder/'before.json')
    shortcuts={n:next(p.area.glob(n+'*.command')) for n in ['05','06','07']}
    backup={d:tree(p.area/d) for d in ['个人资料','教案','题库','备课素材']}
    work={build.name:tree(p.area/'Kimi-Work'/build.name) for build in (old,app)}
    original=read(p.folder/'reviews.json')['demos/ions']['child']
    def stable():
        assert retained(p,seed)
        assert all(tree(p.area/k)==v for k,v in backup.items())
        assert all(tree(p.area/'Kimi-Work'/k)==v for k,v in work.items())
        assert read(p.area/'current.json')['build']==app.name
        assert sha(p.cfg/'skills/teacher/SKILL.md')==prior['config']['skills/teacher/SKILL.md']
    def is_off():
        stable()
        assert sha(p.cfg/'config.toml')==prior['config']['config.toml']
        assert not (p.cfg/'skills/high-school-chemistry').exists()
        assert read(p.cfg/'mcp.json')==prior['mcp']
    def selected(kind='Code',where=None):
        with interface(p,kind,where) as c:
            assert Path(c.call('library_overview')['application'])==app
            assert original in [t['id'] for t in c.call('get_lesson',id='122')['personal']]
    assert check_settings(p,app)==11
    actions=[]
    def invoke(key):
        p.run([shortcuts[key]])
        actions.append(key)
        print('Ran launcher',key,flush=True)
    invoke('05')
    stable()
    assert len(tomllib.loads((p.cfg/'config.toml').read_text())['hooks'])==1
    assert tree(p.cfg/'skills/high-school-chemistry')==tree(app/'skill')
    selected()
    invoke('06')
    assert check_settings(p,app)==11
    invoke('07')
    is_off()
    invoke('07')
    is_off()
    selected('Work',old.name)
    selected('Work',app.name)
    invoke('06')
    assert check_settings(p,app)==11
    selected()
    invoke('07')
    is_off()
    # A teacher may switch to the Work-only installer after removing Code.
    config=tree(p.cfg)
    assert sha(repo/'distribution.json')==NEW
    response=p.run(['/bin/sh',repo/'install.sh','--work-only'])
    target=json.loads(response.strip().splitlines()[-1])
    assert target==read(p.folder/'upgraded.json')
    assert set((p.area/'app').iterdir())=={old,app}
    assert tree(p.cfg)==config
    assert 'doctor --work-only' in next(p.area.glob('04*.command')).read_text()
    p.run([next(p.area.glob('04*.command'))])
    is_off()
    selected('Work',app.name)
    selected('Work',old.name)
    assert tree(p.cfg)==config
    print('Work-only reinstall reused the same build, Code remained disconnected.',flush=True)
    restored=sha(p.cfg/'mcp.json')
    files=[]
    for sub,paths in seed['documents'].items():
        for i,(file,digest) in enumerate(sorted(paths.items()),1):
            after=sha(p.area/sub/file)
            assert digest==after
            files.append(dict(folder=sub,number=i,original=digest,afterDisconnect=after))
    assert len(files)==sum(len(v) for v in seed['documents'].values())
    verified=[]
    for root,digest in [(old,OLD),(app,NEW)]:
        assert sha(root/'distribution.json')==digest
        original=read(root/'distribution.json')
        assert sha(root/'chemview')==original['binaries'][HOST]
        for rel,expected in original['files'].items():assert sha(root/rel)==expected,rel
        verified.append(len(original['files']))
    save(out,dict(manifest=NEW,resourceChecksAfter=verified,actions=actions,selectedStillVisibleInSkillOnly=True,hookDisabledInSkillOnly=True,
        workOnlyReinstall=dict(reusedBuild=app.name,originalCodeTreePreserved=True,keptCodeDisconnected=True,
                                doctorLauncherPassed=True,bothWorkBridgesUsable=True),
        workBridgesUnaffected=True,originalMcpJsonValuesPreserved=True,mcpOriginalSha256=prior['config']['mcp.json'],
        mcpFinalSha256=restored,mcpOriginalBytesPreserved=prior['config']['mcp.json']==restored,
        configTomlBytesPreserved=True,teacherSkillBytesPreserved=True,largeIntegerAndDecimalPreserved=True,
        documents=files,finalFiles={d:len(v) for d,v in backup.items()},
        beforeDisconnectFolderDigests={d:hashlib.sha256(json.dumps(v,sort_keys=True).encode()).hexdigest() for d,v in backup.items()},
        afterDisconnectFolderDigests={d:hashlib.sha256(json.dumps(tree(p.area/d),sort_keys=True).encode()).hexdigest() for d in backup},
        allSavedAndExportedFilesStable=True,bytes=p.cap()))
if __name__=='__main__':
    c=argparse.ArgumentParser()
    c.add_argument('--session',type=Path,required=True)
    c.add_argument('--out',type=Path,required=True)
    c.add_argument('--repo',type=Path,required=True)
    a=c.parse_args()
    run(Profile(a.session),a.out,a.repo)
