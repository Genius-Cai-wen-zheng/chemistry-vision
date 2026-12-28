"""Exercise registered hook commands and local doctor calls without any client or credentials."""
from state import *
import shlex,re

def run(p,tests,out):
    old,app,data=setup(p)
    assert sha(tests)=='9af6c11b660fc6f941662c4ae228055f2c5c52dca56ee6772f67ed189d86a0b4'
    expected={c['id']:c['question'] for c in read(tests)}
    checks=[]
    routes=[('Code',p.home,tomllib.loads((p.cfg/'config.toml').read_text())['hooks'][-1])]
    for build in (app,old):
        work=p.area/'Kimi-Work'/build.name
        routes.append((build.name,work,read(work/'kimi.plugin.json')['hooks'][0]))
    for name,cwd,hook in routes:
        assert hook['event']=='UserPromptSubmit'
        command=shlex.split(hook['command'])
        assert command==([str(app/'chemview'),'context'] if name=='Code' else ['./cv-link','context'])
        for key,yes in [('K01',True),('A01',False),('A03',False),('N03',False),('K05',True)]:
            request=dict(hook_event_name='UserPromptSubmit',prompt=expected[key])
            raw=subprocess.run(command,env=p.env,cwd=cwd,input=json.dumps(request,ensure_ascii=False),text=True,
                               capture_output=True,check=True,timeout=120).stdout
            assert bool(raw)==yes,(name,key)
            context=json.loads(raw)['hookSpecificOutput']['additionalContext'] if raw else ''
            pages=re.findall(r'候选\s+(B[1-5]-P\d+)',context)
            if yes:assert 'B1-P70' in pages and 'chemview' in context
            if key=='K05':assert 'excludePersonal=true' in context and '原文和原图' in context and '教学摘要' not in context
            checks.append(dict(route=name,case=key,emitted=bool(raw),pages=pages,excludePersonal='excludePersonal=true' in context))
        print('Five installed hook calls passed',name,flush=True)
    probes=[]
    for args in [[],['--work-only']]:
        response=p.run([app/'chemview','doctor',*args])
        display=response.replace(str(p.home),'$HOME').replace(str(p.folder),'$PROFILE').strip()
        assert '/dev/shm/' not in display and '/workspace/' not in display
        probes.append(dict(doctor=args,exit=0,output=display[:550]))
        print('Doctor returned success',args,flush=True)
    assert retained(p,data)
    save(out,dict(manifest=NEW,criterionSha256=sha(tests),checks=checks,doctor=probes,clientProgramInvoked=False))
if __name__=='__main__':
    c=argparse.ArgumentParser()
    c.add_argument('--session',type=Path,required=True)
    c.add_argument('--tests',type=Path,required=True)
    c.add_argument('--out',type=Path,required=True)
    a=c.parse_args()
    run(Profile(a.session),a.tests,a.out)
