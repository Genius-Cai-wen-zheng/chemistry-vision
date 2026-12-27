"""Check the isolated profile, teacher-owned files, launchers and registries."""
from seed import *
import collections

LABELS={'demos/ions':'氯化银沉淀','demos/cell':'双液铜锌原电池','demos/cell/electrolysis':'电解熔融氯化钠',
        'demos/balance':'工业合成氨','table':'元素周期表','demos/ph':'强酸强碱滴定'}
def setup(p):
    old=Path(read(p.folder/'old.json')['app'])
    app=Path(read(p.folder/'upgraded.json')['app'])
    data=read(p.folder/'seed.json')
    assert sha(old/'distribution.json')==OLD and sha(app/'distribution.json')==NEW
    assert old.parent==app.parent==p.area/'app' and read(p.area/'current.json')['build']==app.name
    assert {x['base'] for x in data['personal']}=={None,'B3-P14',*LABELS}
    assert len(data['personal'])==8 and all(x['approved'] for x in data['personal'])
    return old,app,data

def retained(p,data):
    result={}
    for folder,rows in data['documents'].items():
        assert all(sha(p.area/folder/key)==h for key,h in rows.items())
        assert folder=='备课素材' or tree(p.area/folder)==rows
        result[folder]=len(rows)
    assert result=={'教案':2,'备课素材':1,'个人资料':25}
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
    skills=tree(app/'skill')
    assert len(skills)==7 and tree(old/'skill')==skills
    assert tree(p.cfg/folder)==skills==tree(repo/'kimi-work'/folder)
    for build in (old.name,app.name):
        inst=p.area/'Kimi-Work'/build
        assert read(inst/'kimi.plugin.json')['skills']==['./skills']
        assert tree(inst/folder)==skills
    for rel in ['guides/个人资料.md','guides/使用指南.md','guides/题库.md','skill/references/pptx.md','skill/references/extension.md']:
        assert sha(old/rel)==sha(app/rel)==read(app/'distribution.json')['files'][rel]
    assert sha(app/'guides/个人资料.md')==sha(user/'个人资料/说明.md')
    assert (user/'使用指南.txt').read_bytes().removeprefix(b'\xef\xbb\xbf').startswith((app/'guides/使用指南.md').read_bytes())
    checks={
        'guides/使用指南.md':['底稿有更新','核对并另存新版','核对 PPTX 或 GLB','查看网格'],
        'guides/个人资料.md':['所有版本','底稿有更新','共享播放器','默认检索和正式导出暂停','核对并另存新版'],
        'skill/references/extension.md':['allVersions=true','底稿有更新','核对并另存新版','共享播放器','保留原稿'],
        'skill/references/pptx.md':['核对 PPTX 或 GLB','rows[].slide','hidden','sha256','解析失败时不要写成通过'],
        'skill/SKILL.md':['只根据附件','只查原书','不读个人资料','excludePersonal','不要联网','不发起相应的本地查询','不能声称平台已提供']}
    for path,terms in checks.items():
        assert all(t in (app/path).read_text() for t in terms),path
    rootchecks={'README.md':['使用指南.txt','个人资料/说明.md','核对并另存新版','只根据附件','不要联网','已选用','重新安装'],
                'AGENTS.md':['--work-only','--skill-only','doctor','library_overview','B4-P57#1','lab/mol/H2O','个人资料/说明.md','核对并另存新版']}
    for name,terms in rootchecks.items():
        assert all(t in (repo/name).read_text() for t in terms),(name,[t for t in terms if t not in (repo/name).read_text()])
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
    return dict(unchangedSkillSha256=skills,codeAndBothLocalWorkCopiesEqual=True,repositoryWorkSkillEqual=True,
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
    persisted=retained(p,data)
    launchers=check_settings(p,app)
    notes=docs(p,old,app,a.repo)
    stages=[sha(b/'data/stage.html') for b in (old,app)]
    assert stages[0]==stages[1]
    assert sha(old/'data/library.json')==sha(app/'data/library.json')
    assert sha(old/'data/chemistry.sqlite')==sha(app/'data/chemistry.sqlite')
    report=dict(before=OLD,after=NEW,stageSha256=stages[0],databaseSha256=sha(app/'data/chemistry.sqlite'),
        userFilesPreserved=persisted,userConfigSettingsPreserved=True,launchers=launchers,emptyQuestionBankRestoredGuideOnly=True,
        documentation=notes,sharing=read(p.folder/'sharing.json'),bytes=p.cap())
    save(a.out,report)
    print('All profile checks passed',persisted,launchers,flush=True)
if __name__=='__main__':main()
