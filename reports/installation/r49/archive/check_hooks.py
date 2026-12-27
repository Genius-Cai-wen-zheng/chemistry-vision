"""Use the release matcher, scope and hook directly. Record unmodified context replies in gzip JSONL."""
import gzip,re
from isolated_query import *

def check(p,tests,output,both):
    client=Local(p)
    cases=obj(tests)
    assert len(set(c['question'] for c in cases))==len(cases)
    matched=client.prefilter([c['question'] for c in cases])
    logs=output.with_suffix('.jsonl.gz')
    output.parent.mkdir(parents=True,exist_ok=True)
    assert not logs.exists() and not output.exists()
    rows=[]
    with gzip.open(logs,'xt',encoding='utf8') as log:
        for i,(case,match) in enumerate(zip(cases,matched,strict=True),1):
            question=case['question']
            scope=client.scope(question)
            raw=client.hook_reply(question,i%2==0)
            if both:assert raw==client.hook_reply(question,i%2!=0)
            meta=json.loads(raw)['hookSpecificOutput'] if raw else {}
            context=meta.get('additionalContext','')
            assert not raw or (meta['hookEventName']=='UserPromptSubmit' and 'chemview' in context)
            pages=re.findall(r'候选\s+(B[1-5]-P\d+)',context)
            goal=case['expected']
            trigger=bool(match and context)
            aligned=scope['matched']==bool(raw)==trigger==goal
            key=case.get('id','R%03d'%i)
            info=dict(id=key,matcher=match,scope=scope['matched'],reason=scope['reason'],
                      hook=bool(raw),effective=trigger,expected=goal,ok=aligned,pages=pages)
            log.write(json.dumps(dict(**info,question=question,scopeResult=scope,hookStdout=raw.decode()),ensure_ascii=False)+'\n')
            rows.append(info)
            if not aligned or both:print(key,goal,match,scope['matched'],trigger,pages,question,flush=True)
            if i%25==0:print('Checked',i,'of',len(cases),flush=True);log.flush()
    data=dict(**client.metadata,testsSha256=sha(tests.read_bytes()),recordsSha256=sha(logs.read_bytes()),forms='both' if both else 'alternating',
       count=len(rows),positive=sum(c['expected'] for c in cases),passed=sum(r['ok'] for r in rows),
       misses=[r['id'] for r in rows if not r['ok']],results=rows)
    save(output,data)
    print('Completed',len(rows),'misses',data['misses'],flush=True)
if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--home',type=Path,required=True)
    cli.add_argument('--tests',type=Path,required=True)
    cli.add_argument('--out',type=Path,required=True)
    cli.add_argument('--both',action='store_true')
    a=cli.parse_args()
    check(a.home,a.tests,a.out,a.both)
