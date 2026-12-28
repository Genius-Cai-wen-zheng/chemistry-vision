"""Check the isolated profile, teacher-owned files, launchers and registries."""
from seed import *
import collections

LABELS={'demos/ions':'氯化银沉淀','demos/cell':'双液铜锌原电池','demos/cell/electrolysis':'电解熔融氯化钠',
        'demos/balance':'工业合成氨','table':'元素周期表','demos/ph':'强酸强碱滴定',WATER:'水分子键角'}
def setup(p):
    old=Path(read(p.folder/'old.json')['app'])
    app=Path(read(p.folder/'upgraded.json')['app'])
    data=read(p.folder/'seed.json')
    assert sha(old/'distribution.json')==OLD and sha(app/'distribution.json')==NEW
    assert old.parent==app.parent==p.area/'app' and read(p.area/'current.json')['build']==app.name
    assert {x['base'] for x in data['personal']}=={None,'B3-P14',*LABELS}
    assert len(data['personal'])==9 and all(x['approved'] for x in data['personal'])
    return old,app,data

def by_base(data):
    notes={r['base']:r for r in data['personal']}
    assert set(notes)=={*LABELS,None,'B3-P14'}
    return notes

def retained(p,data,initial=False):
    result={}
    for folder,rows in data['documents'].items():
        assert all(sha(p.area/folder/key)==h for key,h in rows.items())
        if initial or folder=='教案':assert tree(p.area/folder)==rows
        result[folder]=len(rows)
    old_attachment=read(p.folder/'old-attachment.json')
    assert tree(p.area/'备课素材'/old_attachment['folder'])==old_attachment['files']
    assert result=={'教案':2,'备课素材':1+len(old_attachment['files']),'个人资料':28}
    assert data['bankEmpty'] and tree(p.area/'题库')=={'说明.md':data['bankGuide']}
    for key,f in read(p.folder/'guide-copy.json').items():
        path=p.area/key
        assert sha(path)==f['sha'] and path.stat().st_ino==f['inode'] and path.stat().st_mtime_ns==f['mtime']
    assert '本班教师批注 CV49 已校对。' in (p.area/'使用指南.txt').read_text()
    return result

def check_settings(p,app):
    before=read(p.folder/'before.json')
    cfg=read(p.cfg/'mcp.json')
    code=cfg['mcpServers'].pop('chemview')
    assert cfg==before['mcp'] and cfg['notes']==dict(big=9007199254740993,dec=1.05)
    assert code['command']==str(app/'chemview') and code['args']==['mcp']
    user=tomllib.loads((p.cfg/'config.toml').read_text())
    assert user['telemetry'] is False and len(user['hooks'])==2
    assert user['hooks'][0]==dict(event='SessionStart',command='echo teacher')
    assert user['hooks'][1]['event']=='UserPromptSubmit' and app.name in user['hooks'][1]['command']
    assert sha(p.cfg/'skills/teacher/SKILL.md')==before['config']['skills/teacher/SKILL.md']
    assert tree(p.cfg/'skills/high-school-chemistry')==tree(app/'skill')
    launchers=list(p.area.glob('*.command'))
    assert len(launchers)==11 and all(app.name in f.read_text() for f in launchers)
    return len(launchers)

def docs(p,old,app,repo):
    user=p.area
    folder='skills/high-school-chemistry'
    skills,previous=tree(app/'skill'),tree(old/'skill')
    code=tree(p.cfg/folder)
    work=tree(p.area/'Kimi-Work'/app.name/folder)
    prior_work=tree(p.area/'Kimi-Work'/old.name/folder)
    starting=read(p.folder/'seed.json')['oldConfig']
    assert tree(p.area/'Kimi-Work'/old.name)==read(p.folder/'old-work.json')
    assert len(skills)==len(previous)==7 and skills.keys()==previous.keys()
    assert code==skills==tree(repo/'kimi-work'/folder)==work
    assert prior_work==previous
    assert [k for k in sorted(previous) if previous[k]!=skills[k]]==['references/html.md','references/visuals.md']
    refs=[]
    for build in (old,app):
        inst=p.area/'Kimi-Work'/build.name
        expected=read(build/'distribution.json')['files']
        assert read(inst/'kimi.plugin.json')['skills']==['./skills']
        svc=read(inst/'kimi.plugin.json')['mcpServers']['chemview']
        assert (svc['command'],svc['args'],svc['transport'])==('./cv-link',['mcp'],'stdio')
        assert sha(inst/'cv-link')==expected['workplugin/'+HOST]
        assert sha(inst/'kimi.plugin.json')==expected['workplugin/unix.json']
        for path,digest in tree(build/'skill').items():
            assert expected['skill/'+path]==digest
            if build==old:assert starting[folder+'/'+path]==digest
    for name in skills:
        refs.append(dict(file=name,before=previous[name],after=skills[name],changed=skills[name]!=previous[name],
                    originalCode=starting[folder+'/'+name],currentCode=code[name],currentWork=work[name],
                    previousWork=prior_work[name],repositoryWork=sha(repo/'kimi-work'/folder/name)))
    for rel in ['guides/个人资料.md','guides/题库.md','skill/references/pptx.md','skill/references/extension.md']:
        assert sha(old/rel)==sha(app/rel)==read(app/'distribution.json')['files'][rel]
    assert sha(app/'guides/个人资料.md')==sha(user/'个人资料/说明.md')
    guide='guides/使用指南.md'
    preserved=(user/'使用指南.txt').read_bytes().removeprefix(b'\xef\xbb\xbf')
    assert preserved.startswith((old/guide).read_bytes()) and not preserved.startswith((app/guide).read_bytes())
    assert sha(old/guide)!=sha(app/guide)
    for name in ('html','visuals'):
        assert '(references/'+name+'.md)' in (app/'skill/SKILL.md').read_text()
    checks={
        'skill/references/html.md':['演示空间角和投影','正视','侧视','转回','横看','沿轴','打开完整实验室','104.5°','lab/mol/H2O'],
        'skill/references/visuals.md':['把视角变化用在课堂上','正交投影','正视','侧视','转回','横看','沿轴','同一模型','原生 GLB','lab/mol/H2O/NH3'],
        'guides/使用指南.md':['正视','侧视','转回','底稿有更新','核对并另存新版','核对 PPTX 或 GLB','查看网格'],
        'guides/个人资料.md':['所有版本','底稿有更新','共享播放器','默认检索和正式导出暂停','核对并另存新版'],
        'skill/references/extension.md':['allVersions=true','底稿有更新','核对并另存新版','共享播放器','保留原稿'],
        'skill/references/pptx.md':['核对 PPTX 或 GLB','rows[].slide','hidden','sha256','解析失败时不要写成通过'],
        'skill/SKILL.md':['只根据附件','只查原书','不读个人资料','excludePersonal','不要联网','不发起相应的本地查询','不能声称平台已提供']}
    for path,terms in checks.items():
        assert all(t in (app/path).read_text() for t in terms),(path,[t for t in terms if t not in (app/path).read_text()])
        if path in CHANGED:
            assert '正视' not in (old/path).read_text() and '侧视' not in (old/path).read_text()
    rootchecks={'README.md':['使用指南.txt','个人资料/说明.md','核对并另存新版','只根据附件','不要联网','已选用','重新安装'],
                'AGENTS.md':['只看到桥接程序能调用新库','--work-only','--skill-only','doctor','library_overview','B4-P57#1','lab/mol/H2O','个人资料/说明.md','核对并另存新版']}
    for name,terms in rootchecks.items():
        assert all(t in (repo/name).read_text() for t in terms),(name,[t for t in terms if t not in (repo/name).read_text()])
    verifiedTerms=checks
    lib=read(app/'data/library.json')
    groups=collections.Counter(r['kind'] for r in lib['assets'])
    tally=dict(books=len(lib['books']),chapters=len(set(t['cid'] for t in lib['lessons'])),
        pages=len(lib['pages']),lessons=len(lib['lessons']),topics=sum(len(t['topics']) for t in lib['pages']),
        figures=sum(len(t['figures']) for t in lib['pages']),visuals=len(lib['assets']),
        steps=sum(t.get('stepCount',0) for t in lib['assets'] if t['kind'] in ['demo','extra']),
        glb=sum(k.endswith('.glb') for k in read(app/'distribution.json')['files']),**groups)
    assert tally==dict(books=5,chapters=15,pages=778,lessons=65,topics=753,figures=4874,visuals=1369,steps=3535,
        glb=438,extra=488,mol=414,demo=210,compare=208,solid=24,board=17,cloud=7,table=1)
    readme=(repo/'README.md').read_text()
    checks=['五册原书','15 章','778 个 PDF','65 个课目','753 个主题','4,874 个','1,369 项','3,535 个','438 个单体','488 个主题','414 个分子','210 个动态','208 组','24 个晶体','17 个常用','7 个轨道']
    assert all(t in readme for t in checks),[t for t in checks if t not in readme]
    return dict(skillFiles=refs,codeAndCurrentWorkMatchNew=True,priorWorkStillOriginal=True,repositoryWorkSkillEqual=True,
        upgradedGuide=dict(original=sha(old/guide),current=sha(app/guide),annotatedCopy=sha(user/'使用指南.txt'),
        teacherCopyStartsWithOriginal=True),verifiedTerms=verifiedTerms,
        defaultPersonalGuideUnchanged=True,userGuideAnnotationPreserved=True,guideDirectory='app/'+app.name+'/guides',
        rootFiles={k:sha(repo/k) for k in rootchecks},catalog=tally,allDisplayCountsMatched=True,registeredWorkGuiChecked=False)

def main():
    cli=argparse.ArgumentParser()
    cli.add_argument('--session',required=True,type=Path)
    cli.add_argument('--repo',required=True,type=Path)
    cli.add_argument('--out',required=True,type=Path)
    a=cli.parse_args()
    p=Profile(a.session)
    old,app,data=setup(p)
    persisted=retained(p,data,initial=True)
    launchers=check_settings(p,app)
    notes=docs(p,old,app,a.repo)
    earlier,now=[read(r/'distribution.json') for r in (old,app)]
    diff={kind:sorted(k for k in set(earlier[kind])|set(now[kind])
                      if earlier[kind].get(k)!=now[kind].get(k)) for kind in ('files','payload','binaries')}
    assert diff==dict(files=CHANGED,payload=SHARDS,binaries=[])
    assert set(earlier['files'])==set(now['files'])
    for root,dist in [(old,earlier),(app,now)]:
        assert len(dist['files'])==17215
        for key,digest in dist['files'].items():
            item=root/key
            assert item.resolve().is_relative_to(root) and item.is_file() and not item.is_symlink()
            assert sha(item)==digest,key
            assert not (old/key).samefile(app/key)
        print('Independent installed files',root.name,len(dist['files']),flush=True)
    stages=[hashlib.sha256((b/'data/stage.html').read_bytes().strip()).hexdigest() for b in (old,app)]
    assert stages[0]!=stages[1]
    for k in ('data/library.json','data/chemistry.sqlite','data/scope.json'):
        assert earlier['files'][k]==now['files'][k]
    books={k:v for k,v in now['files'].items() if k.startswith('books/') and k.endswith('.pdf')}
    models={k:v for k,v in now['files'].items() if k.endswith('.glb')}
    assert len(books)==5 and len(models)==438
    report=dict(before=OLD,after=NEW,stagesTrimmedSha256=stages,installedFilesVerifiedPerBuild=len(now['files']),
        noCrossBuildResourceHardLinks=True,delta=diff,changes={k:[earlier['files'][k],now['files'][k]] for k in CHANGED},
        databaseSha256=sha(app/'data/chemistry.sqlite'),librarySha256=sha(app/'data/library.json'),
        bookSha256=books,unchangedGlb=len(models),userFilesPreserved=persisted,userConfigSettingsPreserved=True,
        launchers=launchers,emptyQuestionBankRestoredGuideOnly=True,documentation=notes,bytes=p.cap())
    save(a.out,report)
    print('All profile checks passed',persisted,launchers,flush=True)
if __name__=='__main__':main()
