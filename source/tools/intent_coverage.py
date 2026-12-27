"""Exercise the release's prompt gate for explicit teaching requests with real catalog names.

Scope-only. This does not send any text over a network, run a model, load a
teacher configuration, or count these template variants as free-form prompts.
Use tools/scopeqa.py separately for full UserPromptSubmit events.
"""
import argparse
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
from tools.session import release_binary

def sha(b):
    return hashlib.sha256(b).hexdigest()

def cases(index):
    for lesson in index['lessons']:
        for i,t in enumerate(lesson['topics'],start=1):
            yield dict(category='topic',id=lesson['id']+'/'+str(i),source=t['source'],
                prompt='请为高中化学备课，主题是「'+t['text']+'」，推荐能在课上展示的素材。')
    for a in index['assets']:
        yield dict(category='asset',id=a['id'],source=a['source'],
            prompt='高中化学课要讲「'+a['name']+'」，帮我查资料并做一页课件。')

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--release',type=Path,default=Path('..'))
    p.add_argument('--out',type=Path,default=Path('work/intent-catalog.json'))
    opt=p.parse_args()
    exe=release_binary(opt.release)
    manifest=(opt.release/'distribution.json').read_bytes()
    files=json.loads(manifest)['files']
    catalog=Path('dist/data/library.json').read_bytes()
    lexicon=Path('dist/data/scope.json').read_bytes()
    assert sha(catalog)==files['data/library.json'] and sha(lexicon)==files['data/scope.json']
    records=list(cases(json.loads(catalog)))
    assert Counter(r['category'] for r in records)=={'topic':753,'asset':1369}
    prefix='这次只根据附件。'
    text=list(dict.fromkeys(q for r in records for q in (r['prompt'],prefix+r['prompt'])))
    pattern=re.search('const hookPrefilter = '+chr(96)+'([^'+chr(96)+']+)',Path('server/scope.go').read_text())[1]
    js="""const [regex,data]=JSON.parse(require('fs').readFileSync(0,'utf8'))
    const test=new RegExp(regex,'u')
    process.stdout.write(JSON.stringify(data.map(x=>test.test(x))))"""
    host=json.loads(subprocess.check_output(['node','-e',js],input=json.dumps([pattern,text]).encode()))
    assert len(text)==len(host)
    report=dict(release=sha(manifest),program=sha(exe.read_bytes()),catalog=sha(catalog),lexicon=sha(lexicon),
        node=subprocess.check_output(['node','-v'],text=True).strip(),prefilter=sha(pattern.encode()),
        prefix=prefix,records=records,decisions=[],exceptions=[],complete=False)
    opt.out.parent.mkdir(parents=True,exist_ok=True)
    assert not opt.out.exists(),'Choose a fresh result file'
    by_query={q:i for i,q in enumerate(text)}
    for r in records:
        q=r.pop('prompt')
        r['teaching']=by_query[q];r['restricted']=by_query[prefix+q]
    def save():
        tmp=opt.out.with_suffix('.part')
        tmp.write_text(json.dumps(report,ensure_ascii=False,indent=1)+'\n',encoding='utf-8')
        tmp.replace(opt.out)
    cli=[str(exe.resolve()),'--root',str(Path('dist').resolve()),'scope']
    for n,(q,prefilter)in enumerate(zip(text,host,strict=True)):
        decision=json.loads(subprocess.check_output(cli+[q],env=dict(os.environ,GOMAXPROCS='1'),timeout=30))
        expected=not q.startswith(prefix)
        row=dict(question=q,prefilter=prefilter,expected=expected,**decision)
        report['decisions'].append(row)
        if decision['matched']!=expected or expected and not prefilter:
            print('unexpected',n,row,flush=True)
            report['exceptions'].append(n)
        if (n+1)%250==0:
            print(n+1,'of',len(text),'flags',len(report['exceptions']),flush=True)
            save()
    report['complete']=True
    report['totals']={'entries':len(records),'questions':len(text),'expectedLibrary':sum(r['expected']for r in report['decisions']),
                      'actualLibrary':sum(r['matched']for r in report['decisions']),
                      'omittedOrUnwanted':len(report['exceptions'])}
    save()
    print(report['totals'])
    assert not report['exceptions'],report['exceptions'][:10]
if __name__=='__main__':main()
