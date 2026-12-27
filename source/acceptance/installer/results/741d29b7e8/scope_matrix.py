"""Count each unique released input once and report the frozen subgroups separately."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json,shutil,subprocess
from release_check import options,isolated,save,digest

HERE=Path(__file__).resolve().parent

def main():
    repo,out,spec=options()
    source=(repo/'source/server/testdata/scope.json').read_bytes()
    official=json.loads(source)
    expected={row['question']:row['expected'] for row in official}
    assert len(expected)==len(official)
    distinct=set(expected)
    frozen=json.loads((HERE/'fixed_280.json').read_bytes())
    added=json.loads((HERE/'neighbors.json').read_bytes())
    pairs=json.loads((HERE/'minimal-pairs.json').read_bytes())
    groups={}
    for group,records in [('original280',frozen),('independent20',added)]:
        for row in records:
            q=row['question']
            assert q in expected and q not in groups and expected[q]==row['expected'],q
            groups[q]=group
    assert len(frozen)==280 and len(added)==20
    for q in distinct:
        groups.setdefault(q,'newCases')
    independent_pairs={row['question'] for row in pairs}
    for row in pairs:
        q=row['question']
        assert row['expected'] and expected.get(q,True) is True,q
        if q not in distinct:
            expected[q]=True
            groups[q]='additionalControls'
    plugin=json.loads((repo/'kimi-work/kimi.plugin.json').read_bytes())
    hook=plugin['hooks'][0]
    assert hook['event']=='UserPromptSubmit'
    code='const [m,qs]=JSON.parse(require("fs").readFileSync(0,"utf8"));const r=new RegExp(m,"u"); process.stdout.write(JSON.stringify(qs.map(q=>r.test(q))))'
    node=shutil.which('node')
    assert node
    probes=[]
    with isolated(repo,out,spec) as (root,prefix,env):
        def command(argv,data=None):
            raw=None if data is None else json.dumps(data,ensure_ascii=False).encode()
            return subprocess.run(argv,input=raw,cwd=root,env=env,timeout=50,check=True,stdout=subprocess.PIPE).stdout
        matched=json.loads(command([node,'-e',code],[hook['matcher'],list(expected)]))
        def examine(item):
            pos,(q,outer)=item
            target=expected[q]
            scope=json.loads(command(prefix+['scope',q]))
            signal={'hook_event_name':'UserPromptSubmit','prompt':q if pos%2 else [{'type':'text','text':q}]}
            reply=command(prefix+['context'],signal)
            if reply:
                ctx=json.loads(reply)['hookSpecificOutput']
                assert ctx['hookEventName']=='UserPromptSubmit' and 'chemview' in ctx['additionalContext']
            ok=scope['matched']==bool(reply)==target and bool(outer and reply)==target
            return dict(row=pos,group=groups[q],question=q,prefilter=outer,expected=target,scope=scope['matched'],
                        reason=scope['reason'],emits=bool(reply),ok=ok)
        with ThreadPoolExecutor(max_workers=2) as workers:
            for rec in workers.map(examine,enumerate(zip(expected,matched,strict=True),1)):
                probes.append(rec)
                if not rec['ok']:
                    print('Failure',rec,flush=True)
                if len(probes)%50==0:
                    print('Checked',len(probes),'of',len(expected),flush=True)
    def summary(items):
        return dict(total=len(items),positive=sum(r['expected'] for r in items),negative=sum(not r['expected'] for r in items),
                    correct=sum(r['ok'] for r in items))
    stats={group:summary([r for r in probes if r['group']==group]) for group in sorted(set(groups.values()))}
    assert len(probes)==len(expected) and digest(source)==digest((repo/'source/server/testdata/scope.json').read_bytes())
    prior={added[i-1]['question'] for i in [1,9]}
    save(out,dict(casesSha256=digest(source),indexSha256=spec['files']['data/scope.json'],matcherSha256=digest(hook['matcher'].encode()),
        official=summary([r for r in probes if r['question'] in distinct]),groups=stats,unique=summary(probes),
        priorMisses=[r for r in probes if r['question'] in prior],
        controls=[r for r in probes if r['question'] in independent_pairs],
        failures=[r for r in probes if not r['ok']],ok=all(r['ok'] for r in probes)))
if __name__=='__main__':
    main()
