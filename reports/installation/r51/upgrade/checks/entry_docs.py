"""Compare two root documents with archived upgrade evidence and the packaged guides."""
from isolated import *
import argparse
import re

def verify(root,evidence):
    assert __debug__ and sha(root/'distribution.json')==NEW
    files=read(root/'distribution.json')['files']
    docs=read(evidence/'state.json')['documentation']
    original=docs['rootFiles']
    current={name:sha(root/name) for name in original}
    assert original['AGENTS.md']==current['AGENTS.md']
    teacher=(root/'README.md').read_text(encoding='utf8')
    operator=(root/'AGENTS.md').read_text(encoding='utf8')
    terms=['只根据附件','不要联网','Kimi Work','Plugin Builder','--work-only','--skill-only','sh install.sh',
           '使用指南.txt','个人资料/说明.md','核对并另存新版','底稿有更新','复核并选用','内容有改动',
           '「版本」','「两版对照」','「依据」','讲稿与排版','是否选用由老师决定','重新开会话',
           'PPTX 和内嵌的 7 个三维对象保持原样','正视、侧视和转回','更新样课时请复制整个文件夹']
    for phrase in terms:assert phrase in teacher,phrase
    for phrase in ['--work-only','--skill-only','doctor --work-only','library_overview','B4-P57#1',
                   'lab/mol/H2O','核对并另存新版','只看到桥接程序能调用新库','无法证明已登记的 Skill 也更新了']:
        assert phrase in operator,phrase
    commands=[json.loads(v) for v in re.findall(r'`(\{"[^\n`]+?\})`',operator)]
    assert commands==[{'query':'分子极性','book':4},{'figure':'B4-P57#1','image':True},
                      {'id':WATER,'geometry':True,'image':True}]
    probes=read(evidence/'clients.json')['routes']
    assert len(probes)==3 and all(r['figure']['code']==commands[1]['figure'] and abs(r['water']['angle']-104.5)<.1 for r in probes)
    links=set(re.findall(r'\]\(([^)]+)\)',teacher+operator))
    assert {'AGENTS.md','source/pack/guides/使用指南.md','source/pack/guides/个人资料.md',
            'kimi-work/'+SKILL+'/SKILL.md'}<=links
    resolved={}
    for name,path in [('source/pack/guides','guides'),('kimi-work/'+SKILL,'skill')]:
        for k,h in files.items():
            if not k.startswith(path+'/'):continue
            if path=='guides' and k not in ['guides/使用指南.md','guides/个人资料.md']:continue
            item=name+'/'+k.removeprefix(path+'/')
            assert sha(root/item)==h,item
            resolved[item]=h
    assert len(resolved)==9
    for i in docs['skillFiles']:
        assert resolved['kimi-work/'+SKILL+'/'+i['file']]==i['currentWork']==i['currentCode']
    captions=read(evidence/'tabs.json')
    assert all('「'+name+'」' in teacher for name in ('版本','两版对照','依据'))
    assert captions['sequence']==['版本','两版对照','回到当前版','依据']
    assert captions['refs']==['B1-P61','B1-P58']
    old,new=read(evidence/'attachments.json')['examples']
    assert old['modelLinks']==new['modelLinks'] and old['pptxSha256']==new['pptxSha256']
    assert len(new['modelLinks'])==7 and len(new['companions'])==7
    return dict(manifest=NEW,originalRootFiles=original,reviewedRootFiles=current,
                readmeTerms=terms,documentedProbes=commands,checkedProbesPerClient=3,
                comparedGuideAndSkillFiles=resolved,reviewSequence=captions['sequence'],
                nativePptxObjects=7,updatedHtmlInSample=7)

if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--repo',required=True,type=Path)
    cli.add_argument('--evidence',required=True,type=Path)
    opt=cli.parse_args()
    print(json.dumps(verify(opt.repo.resolve(),opt.evidence.resolve()),ensure_ascii=False,indent=2))
