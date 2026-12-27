"""Run synthetic intent cases through the actual library classifier and prompt hook.
This test reads no real prompt, account, key or client configuration.
"""
from pathlib import Path
import argparse,json,subprocess,hashlib,re
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('cases',nargs='+',type=Path)
p.add_argument('--exe',type=Path,default=Path('work/chemview'))
p.add_argument('--app',type=Path,default=Path('dist'))
p.add_argument('--out',type=Path,default=Path('work/scopeqa.json'))
args=p.parse_args()
def digest(path):
    with path.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
doc=dict(binary=digest(args.exe),index=digest(args.app/'data/scope.json'),cases=[])
commands=[str(args.exe.resolve()),'--root',str(args.app.resolve())]
cases=[item for path in args.cases for item in json.loads(path.read_bytes())]
prefilter=re.search('const hookPrefilter = '+chr(96)+'([^'+chr(96)+']+)',Path('server/scope.go').read_text())[1]
matched=json.loads(subprocess.check_output(['node','-e','const [r,c]=JSON.parse(require("fs").readFileSync(0,"utf8")); const re=new RegExp(r,"u"); process.stdout.write(JSON.stringify(c.map(v=>re.test(v.question))))'],input=json.dumps([prefilter,cases]).encode()))
for n,(row,host) in enumerate(zip(cases,matched,strict=True)):
    q=row['question'];target=row['expected']
    result=json.loads(subprocess.check_output([*commands,'scope',q],timeout=30))
    inp={'prompt':q if n%2 else [{'type':'text','text':q}], 'hook_event_name':'UserPromptSubmit'}
    out=subprocess.check_output([*commands,'context'],input=json.dumps(inp,ensure_ascii=False).encode(),timeout=60)
    if out:assert json.loads(out)['hookSpecificOutput']['hookEventName']=='UserPromptSubmit'
    case=dict(question=q,expected=target,match=host,decision=result['matched'],reason=result['reason'],
              emits=bool(out),ok=(result['matched']==bool(out)==target and bool(host and out)==target))
    doc['cases'].append(case)
    if not case['ok']:print('Mismatch',case,flush=True)
doc['failed']=sum(not q['ok'] for q in doc['cases'])
print(len(doc['cases']),'cases,',doc['failed'],'failures',flush=True)
args.out.parent.mkdir(parents=True,exist_ok=True)
args.out.write_text(json.dumps(doc,ensure_ascii=False,indent=1)+'\n')
if doc['failed']:raise SystemExit(1)
