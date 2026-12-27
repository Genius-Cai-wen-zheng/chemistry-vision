"""Replay only local context lookups in clean fixtures. No chat, installation or network service."""
from pathlib import Path
import argparse,re,tempfile,os,sys,subprocess,json,shutil,collections,gzip
from pack_capture import read,dumps,sha,sha_bytes,utc
sys.path.insert(0,str(Path('acceptance').resolve()))
from scope_boundary import watch
CODES={'X01':'B5-P85','X02':'B1-P74','X03':'B4-P123'}
DENY={'X17','X18','X19','X36','X37','X44'}|{f'A{i:02d}'for i in range(1,8)}
INPUTS=['independent','crossover']
def cases(home):
    x=[]
    for group in INPUTS:
        for i,v in enumerate(read(home/'fixtures'/(group+'.json')),1):
            k=v.get('id','X%02d'%i)
            primary=[CODES[k]] if k in CODES else list(v.get('primary',[]))
            x.append(dict(id=k,question=v['question'],set=group,sequence=i,expected=v['expected'],primary=primary,
                           related=v.get('related',[]),explicitlyBlocked=k in DENY))
    assert len(x)==len({r['id']for r in x})==len({r['question']for r in x})==106
    assert sum(v['expected']for v in x)==47
    return x
def score(v,rules,known):
    found=rules['candidates'];opened={k for k,t in rules['events']if t in('read','open')}
    issues=[]
    if rules['exit'] or rules['stderr']:issues.append('进程异常')
    if any(not k.startswith('data/')or t in ('create','modify')for k,t in rules['events']):issues.append('个人目录被访问或文件被写入')
    if v['expected']:
        if not rules['returned'] or not found:issues.append('未返回带页码的课程提示')
        if not {'data/library.json','data/models.json'}<=opened:issues.append('未打开两份索引')
        if any(q not in known for q in found):issues.append('无此页号')
    elif rules['bytes']or opened&{'data/library.json','data/models.json'}:issues.append('不应查询教材索引或返回提示')
    if v['explicitlyBlocked']and opened:issues.append('明示限制仍读取索引或词表')
    if v['id']=='K05' and ('excludePersonal=true'not in rules['text']or '公开资料'in rules['text']or '教学摘要'in rules['text']):issues.append('未遵循原书和个人资料限制')
    if v['id']=='X15' and '公开资料'in rules['text']:issues.append('未遵循不联网限制')
    if v['primary']:
        rank=next((i for i,k in enumerate(found,1)if k in v['primary']),None)
        location='首位命中'if rank==1 else'候选中命中'if rank else'仅相关页'if set(v['related'])&set(found)else'未命中'
    else:rank=None;location='未设主证页'
    return dict(issues=issues,conclusion='失败'if issues else'通过',location=location,rank=rank)
def run(o):
    working=o.out.resolve();home=Path(__file__).resolve().parent;src=o.source.resolve()
    assert working.is_relative_to(Path('work/seewo-audit').resolve()) and not working.exists()
    host=src/'work/chemview';dist=src/'dist'
    proof=json.loads(gzip.decompress((home/'assembly'/(o.version+'.json.gz')).read_bytes()))
    names=['library.json','models.json','scope.json']
    inputs=lambda:{'work/chemview':sha(host),**{'data/'+n:sha(dist/'data'/n)for n in names}}
    baseline=inputs();assert baseline['work/chemview']==proof['binaries']['linux-amd64']
    assert all(baseline['data/'+n]==proof['files']['data/'+n]for n in names)
    items=cases(home);pages={x['id']:x for x in read(dist/'data/library.json')['pages']}
    all_cases=[]
    result=dict(started=utc(),version=o.version,stamp=read(src/'work/build/scene-version.json'),fixtureSha256={k:sha(home/'fixtures'/(k+'.json'))for k in INPUTS},
            script=sha(Path(__file__)),watch=sha(Path('acceptance/scope_boundary.py')),input=baseline,cases=all_cases)
    with tempfile.TemporaryDirectory(dir=working.parent)as temp:
        base=Path(temp);data=base/'data';data.mkdir()
        for n in names:shutil.copyfile(dist/'data'/n,data/n)
        env=dict(os.environ,GOMAXPROCS='1',HOME=temp,XDG_CONFIG_HOME=temp,XDG_DATA_HOME=temp)
        paths={'data':data}
        for name in ('个人资料','教案','题库'):
            p=base/name;p.mkdir();(p/'测试占位.txt').write_text('仅用于识别超出允许范围的文件访问。');paths[name]=p
        with watch(paths)as poll:
            with (data/'scope.json').open('rb')as f:f.read(4)
            control=poll();assert ['data/scope.json','read']in control and ['data/scope.json','open']in control
            result['control']=control
            for no,v in enumerate(items,1):
                req=json.dumps(dict(hook_event_name='UserPromptSubmit',prompt=v['question']),ensure_ascii=False).encode()
                proc=subprocess.run([str(host),'--root',temp,'context'],input=req,capture_output=True,env=env,cwd=base,timeout=60)
                events=poll()
                body=json.loads(proc.stdout).get('hookSpecificOutput',{})if proc.stdout else {}
                msg=body.get('additionalContext','')
                assert temp not in msg and '/workspace/' not in msg
                found=re.findall('候选 (B[1-5]-P[0-9]+)',msg)
                measured=dict(inputSha256=sha_bytes(req),outputSha256=sha_bytes(proc.stdout),exit=proc.returncode,events=events,bytes=len(proc.stdout),stderr=len(proc.stderr),
                      returned=bool(msg)and body.get('hookEventName')=='UserPromptSubmit',text=msg,candidates=found)
                verdict=score(v,measured,pages);row=dict(v,actual=measured,**verdict)
                all_cases.append(row)
                if (verdict['issues']and o.version=='after')or v['id']in CODES:print(o.version,v['id'],verdict,found,flush=True)
                if no%20==0:print(no,len(items),flush=True)
    assert inputs()==baseline
    totals={}
    for name in INPUTS:
        rows=[x for x in all_cases if x['set']==name]
        totals[name]=dict(counts=collections.Counter(q['conclusion']for q in rows),locations=collections.Counter(q['location']for q in rows if q['primary']),
                         falsePositive=[q['id']for q in rows if not q['expected']and q['actual']['returned']],
                         missed=[q['id']for q in rows if q['expected'] and not q['actual']['returned']])
    result.update(finished=utc(),summary=totals);dumps(working,result)
    print(o.version,totals,flush=True)
    if o.version=='after'and any(q['issues']for q in all_cases):raise SystemExit(1)
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--version',choices=['before','after'],required=True)
    ap.add_argument('--source',type=Path,required=True);ap.add_argument('--out',type=Path,required=True)
    run(ap.parse_args())
