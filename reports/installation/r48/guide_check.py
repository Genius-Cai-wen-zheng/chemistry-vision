"""Verify the updated teacher instructions, old default documents and both local plugin copies."""
from isolated import *

TERMS={
    'guides/使用指南.md':['底稿有更新','核对并另存新版','核对 PPTX 或 GLB','查看网格','[个人资料](个人资料.md)'],
    'guides/个人资料.md':['所有版本','底稿有更新','共享播放器','原稿预览仍在','默认检索和正式导出暂停','核对并另存新版','至少八个字','确认选用'],
    'skill/references/extension.md':['allVersions=true','底稿有更新','核对并另存新版','默认检索和正式导出','共享播放器','保留原稿','parent'],
    'skill/references/pptx.md':['核对 PPTX 或 GLB','rows[].slide','hidden','sha256','state=same','other','external','broken','invalid','large','解析失败时不要写成通过']
}
def verify_guides(profile,old,app):
    origin=read(profile.folder/'seed.json')
    folder='skills/high-school-chemistry'
    code=profile.cfg/folder
    work=profile.area/'Kimi-Work'
    plugin=work/app.name
    previous=work/old.name
    assert read(profile.area/'current.json')['build']==app.name
    for build in (plugin,previous):
        assert read(build/'kimi.plugin.json')['skills']==['./skills']
    source=tree(app/'skill')
    assert len(source)==7
    assert tree(code)==source==tree(plugin/folder)
    assert tree(previous/folder)==tree(old/'skill')
    assert tree(previous/folder)!=source
    result=[]
    for name,terms in TERMS.items():
        current=app/name
        text=current.read_text()
        before=sha(old/name)
        after=sha(current)
        assert before!=after
        assert all(w in text for w in terms),(name,[w for w in terms if w not in text])
        assert after==read(app/'distribution.json')['files'][name]
        item=dict(current='app/'+app.name+'/'+name,priorSha256=before,currentSha256=after,terms=terms)
        if name.startswith('skill/'):
            path=name.removeprefix('skill/')
            assert before==origin['oldConfig'][folder+'/'+path]==sha(previous/folder/path)
            assert after==sha(code/path)==sha(plugin/folder/path)
            item.update(codeUpdated=True,newWorkMatches=True,oldWorkStillHistorical=True)
        else:
            installed='使用指南.txt' if '使用指南' in name else '个人资料/说明.md'
            path=profile.area/installed
            default=path.read_bytes()
            clean=default.removeprefix(b'\xef\xbb\xbf')
            assert clean==(old/name).read_bytes() and clean!=current.read_bytes()
            item.update(existingTeacherPath=installed,keptOldUserFile=True,teacherFileSha256=sha(path),newEntryLabelInPreservedFile=('核对并另存新版' in clean.decode()))
        print('Guide',name,before[:10],after[:10],flush=True)
        result.append(item)
    return dict(files=result,skillFilesCompared=len(source),code='~/.kimi-code/'+folder,
        userRoot='~/ChemistryVision',guideDirectory='app/'+app.name+'/guides',
        currentWork='Kimi-Work/'+app.name+'/'+folder,historicalWork='Kimi-Work/'+old.name+'/'+folder,
        registeredWorkClientObserved=False)

def probe_prompts(profile,old,app):
    """Call only the installed synthetic Code and Work hook commands. No client or account."""
    import shlex
    routes=[('Code',profile.home,tomllib.loads((profile.cfg/'config.toml').read_text())['hooks'][-1])]
    for build in (old.name,app.name):
        cwd=profile.area/'Kimi-Work'/build
        routes.append((build,cwd,read(cwd/'kimi.plugin.json')['hooks'][0]))
    tests=[('给我做一页氯化银沉淀的高中化学互动课件',True),('这次不要查询化学视界资料库，直接解释电解池。',False),('周末出游路线怎么安排',False)]
    rows=[]
    for name,cwd,hook in routes:
        assert hook['event']=='UserPromptSubmit'
        command=shlex.split(hook['command'])
        approved=[str(app/'chemview'),'context'] if name=='Code' else ['./cv-link','context']
        assert command==approved and cwd.resolve().is_relative_to(profile.home)
        for text,expected in tests:
            incoming={'hook_event_name':'UserPromptSubmit','prompt':text}
            resp=subprocess.run(command,input=json.dumps(incoming),text=True,env=profile.env,cwd=cwd,
                                check=True,capture_output=True,timeout=60).stdout.strip()
            assert bool(resp)==expected,(name,text)
            if resp:
                data=json.loads(resp)['hookSpecificOutput']
                assert data['hookEventName']=='UserPromptSubmit'
                body=data['additionalContext']
                assert all(v in body for v in ('high-school-chemistry','chemview','B3-P120'))
            rows.append(dict(entry=name,prompt=text,expected=expected,contextEmitted=bool(resp)))
        print('Synthetic hook',name,'three cases matched',flush=True)
    return rows
