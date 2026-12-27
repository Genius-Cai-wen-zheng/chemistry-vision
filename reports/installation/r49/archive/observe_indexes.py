"""Linux-only audit of isolated hook opens for attachment-only prompts and positive controls."""
from isolated_query import *
import re

def observe(home,tests,out):
    assert __debug__ and shutil.which('strace'),'Linux strace required'
    profile=Local(home)
    all_cases={c['id']:c for c in obj(tests)}
    keys=[q for q in all_cases if q.startswith('A')]+['K03','K05','N03']
    rows=[]
    command=[shutil.which('strace'),'-f','-qq','-s','4096','-e','trace=open,openat,openat2']
    files=profile.metadata['indexDigests']
    for key in keys:
        case=all_cases[key]
        request=dict(hook_event_name='UserPromptSubmit',prompt=case['question'])
        r=subprocess.run(command+profile.prefix+['context'],env=profile.env,cwd=profile.home,timeout=100,
                         input=json.dumps(request,ensure_ascii=False).encode(),capture_output=True)
        assert r.returncode==0,r.stderr.decode(errors='replace')[:100]
        lines=[]
        for trace in r.stderr.decode().splitlines():
            if not any('/'+f+'"' in trace or '"'+f+'"' in trace for f in files):continue
            trace=re.sub(r'^\[pid\s+\d+\]\s*','',trace).replace(str(profile.home)+'/','')
            assert not any(k in trace for k in ['/workspace/','/tmp/','/home/','/dev/shm/'])
            lines.append(trace)
        opened=sorted(f for f in files if any('"'+f+'"' in s for s in lines))
        text=json.loads(r.stdout)['hookSpecificOutput']['additionalContext'] if r.stdout else ''
        row=dict(id=key,expected=case['expected'],indexOpenCalls=lines,observed=opened,
            textbookIndexRequested='data/library.json' in opened,hook=bool(text),
            excludePersonalInstruction='excludePersonal=true' in text,onlySourceInstruction='原文和原图' in text,
            hasSummary='教学摘要' in text,hookStdout=r.stdout.decode())
        print(key,opened,row['hook'],row['excludePersonalInstruction'],row['onlySourceInstruction'],flush=True)
        rows.append(row)
    assert next(r['textbookIndexRequested'] and r['hook'] for r in rows if r['id']=='K03')
    save(out,dict(**profile.metadata,testsSha256=sha(tests.read_bytes()),results=rows,
        method='Local CLI context. strace open/openat/openat2 output filtered to staged data files, stripping PID and test root.',
        scope='Index opens only. No inference about any other process, cloud model, attachment access or network.'))
if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--home',type=Path,required=True)
    cli.add_argument('--tests',type=Path,required=True)
    cli.add_argument('--out',type=Path,required=True)
    a=cli.parse_args()
    observe(a.home,a.tests,a.out)
