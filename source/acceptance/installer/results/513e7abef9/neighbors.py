"""Test both the JavaScript prompt prefilter and the real scope/context executables."""
import json,shutil,subprocess
from release_check import options,isolated,save,digest

def main():
    repo,out,spec=options()
    source=__import__('pathlib').Path(__file__).with_name('neighbors.json')
    rows=json.loads(source.read_bytes())
    assert len(rows)==len({v['question'] for v in rows})==20
    plugin=json.loads((repo/'kimi-work/kimi.plugin.json').read_bytes())
    hook=plugin['hooks'][0]
    assert hook['event']=='UserPromptSubmit'
    code='const [m,qs]=JSON.parse(require("fs").readFileSync(0,"utf8")); const r=new RegExp(m,"u"); process.stdout.write(JSON.stringify(qs.map(q=>r.test(q))))'
    node=shutil.which('node')
    assert node, 'Node.js is required'
    mismatches=[]
    with isolated(repo,out,spec) as (root,prefix,env):
        def command(argv, data=None):
            buf=None if data is None else json.dumps(data,ensure_ascii=False).encode()
            return subprocess.run(argv,input=buf,cwd=root,env=env,timeout=45,check=True,stdout=subprocess.PIPE).stdout
        outer=json.loads(command([node,'-e',code],[hook['matcher'],[s['question'] for s in rows]]))
        for i,(row,prefilter) in enumerate(zip(rows,outer,strict=True),1):
            q=row['question']
            target=row['expected']
            scope=json.loads(command(prefix+['scope',q]))
            event={'hook_event_name':'UserPromptSubmit','prompt':q if i%2 else [{'type':'text','text':q}]}
            value=command(prefix+['context'],event)
            if value:
                parsed=json.loads(value)['hookSpecificOutput']
                assert parsed['hookEventName']=='UserPromptSubmit' and 'chemview' in parsed['additionalContext']
            if not (scope['matched']==bool(value)==target and bool(prefilter and value)==target):
                mismatches.append(dict(row=i,expected=target,prefilter=prefilter,scope=scope['matched'],context=bool(value)))
            if i%5==0:
                print('Checked',i,'mismatches',len(mismatches),flush=True)
    save(out,dict(casesSha256=digest(source.read_bytes()),indexSha256=spec['files']['data/scope.json'],
        matcherSha256=digest(hook['matcher'].encode()),total=len(rows),positive=sum(q['expected'] for q in rows),
        negative=sum(not q['expected'] for q in rows),correct=len(rows)-len(mismatches),mismatches=mismatches,ok=not mismatches))
if __name__=='__main__':
    main()
