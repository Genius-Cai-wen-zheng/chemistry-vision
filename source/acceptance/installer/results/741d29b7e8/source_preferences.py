"""Verify the full instructions returned to the client on a subset of scope cases."""
import json, subprocess
from release_check import isolated,options,save,digest

REQUESTS=[
    ('不读取个人资料，只查原书里分子的空间结构。','original'),
    ('请按课本讲解水的电解，排除我的个人素材。','exclude'),
    ('请用鲁科版的原书讲解化学平衡，不要联网，不要读个人库。','offlineAndExclude'),
    ('请做铜锌原电池的 HTML 互动演示，保持模板的版式。','ordinary'),
    ('不读个人资料，也不要查原书。讲原电池。','blocked'),
    ('只用原书，讲烯烃命名。','original'),
    ('不要只查教材，也看网络资料，解释分子极性。','ordinary'),
    ('仅查教材原文，解释氯化钠溶液的导电性。','original'),
    ('不读个人资料，请用鲁科版解释分子极性。','exclude'),
    ('请勿调用 chemview。解释氯化钠溶液的导电性。','blocked'),
    ('这次只用附件，不访问本地库，讲碳酸钠和碳酸氢钠。','blocked'),
    ('本次禁止联网，按课本核实氨分子键角。','offline'),
]

def main():
    repo,out,spec=options()
    source=json.loads((repo/'source/server/testdata/scope.json').read_bytes())
    positions={row['question']:i for i,row in enumerate(source,1)}
    probes=[]
    with isolated(repo,out,spec) as (root,prefix,env):
        for q,category in REQUESTS:
            row=positions[q]
            expected=category!='blocked'
            assert source[row-1]['expected']==expected
            replies=[]
            for form in [q,[{'type':'text','text':q}]]:
                data=json.dumps(dict(hook_event_name='UserPromptSubmit',prompt=form)).encode()
                raw=subprocess.check_output(prefix+['context'],input=data,cwd=root,env=env,timeout=50)
                replies.append(raw)
            assert replies[0]==replies[1],row
            note=json.loads(replies[0])['hookSpecificOutput']['additionalContext'] if replies[0] else ''
            adjusted='excludePersonal=true' in note
            mentions=all(tool in note for tool in ('get_lesson','search_chemistry','prepare_lesson'))
            original='只以核对过的教材原文和原图为依据' in note
            offline='不联网取材' in note
            suggests_web='检索公开资料' in note
            hints=any(k in note for k in ['教学摘要','注意 ','主题 '])
            ok=(bool(note)==expected and original==(category=='original') and offline==(category in ['offline','offlineAndExclude'])
                and adjusted==mentions==(category in ['original','exclude','offlineAndExclude'])
                and suggests_web==(category in ['ordinary','exclude']) and not (original and hints)
                and (not note or ('read_chemistry_page' in note and '候选' in note)))
            probes.append(dict(sourceRow=row,category=category,sameTextAndArray=True,triggered=bool(note),
                excludePersonal=adjusted,mentionsAllThreeTools=mentions,textbookOnly=original,offline=offline,
                suggestsPublicSearch=suggests_web,teachingHints=hints,contextSha256=digest(replies[0]),ok=ok))
            if not ok:
                print('Mismatch',row,category,probes[-1],flush=True)
    save(out,dict(total=len(probes),correct=sum(r['ok'] for r in probes),ok=all(r['ok'] for r in probes),cases=probes))
if __name__=='__main__':
    main()
