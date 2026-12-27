"""Verify archived responses and count retrievable direct answers separately from triggers."""
from isolated_query import *
import collections,gzip,re

def verify_file(path,tests):
    summary=obj(path)
    logs=path.with_suffix('.jsonl.gz')
    assert sha(logs.read_bytes())==summary['recordsSha256']
    assert sha(tests.read_bytes())==summary['testsSha256']
    corpus=obj(tests)
    is_mcp=summary.get('tool')=='search_chemistry'
    if is_mcp:corpus=[q for q in corpus if q['expected']]
    assert len(corpus)==summary['count']==len(summary['results'])
    with gzip.open(logs,'rt',encoding='utf8') as f:
        for n,(line,row,q) in enumerate(zip(f,summary['results'],corpus,strict=True),1):
            assert not any(marker in line for marker in ['/workspace/','/tmp/','/home/','/dev/shm/','Bearer ']),'Redact or omit paths before sharing'
            raw=json.loads(line)
            assert row['id']==raw['id']==q.get('id','R%03d'%n)
            if is_mcp:
                assert raw['arguments']==dict(query=q['question'],excludePersonal=True) and q['expected']
                response=json.loads(raw['toolText'])
                assert not response.get('personal')
                assert row['pages']==[p['source'] for p in response['pages']]
            else:
                assert raw['question']==q['question'] and raw['scopeResult']['matched']==row['scope']
                context=json.loads(raw['hookStdout'])['hookSpecificOutput']['additionalContext'] if raw['hookStdout'] else ''
                assert bool(context)==row['hook']
                assert row['pages']==re.findall(r'候选\s+(B[1-5]-P\d+)',context)
                assert row['effective']==bool(row['matcher'] and row['hook'])
                assert row['ok']==(row['scope']==row['hook']==row['effective']==q['expected'])
    return summary

def metric(cases):
    if not cases:return {}
    p=[r for r in cases if r['expected']]
    neg=[r for r in cases if not r['expected']]
    r=dict(count=len(cases),positive=len(p),negative=len(neg),passed=sum(t['ok'] for t in cases),
           missed=[t['id'] for t in p if not t['effective']],wronglyTriggered=[t['id'] for t in neg if t['effective']],
           pipelineDisagreements=[t['id'] for t in cases if not t['scope']==t['hook']==t['effective']])
    if p and 'manual' in p[0]:
        for f in ['automatic','manual']:
            r[f]=dict(first=sum(t[f]['rank']==1 for t in p),top3=sum(0<(t[f]['rank'] or 99)<=3 for t in p),
                anyDirect=sum(bool(t[f]['rank']) for t in p),noDirect=[t['id'] for t in p if not t[f]['rank']],
                lateDirect=[t['id'] for t in p if (t[f]['rank'] or 0)>3],
                expandedChangesRank=[t['id'] for t in p if t[f]['rank']!=t[f]['originalRank']])
    return r

def score(directory,out,base=HERE):
    assert __debug__
    tests=base/'independent.json'
    history=base/'original-347.json'
    loaded={name:verify_file(directory/(name+'.json'),history if name=='historical' else tests)
             for name in ['historical','focus','mcp']}
    loaded['keywords']=verify_file(directory/'keywords.json',base/'keyword-probes.json')
    loaded['opens']=obj(directory/'opens.json')
    assert loaded['opens']['testsSha256']==sha(tests.read_bytes())
    key=obj(base/'cross-volume-key.json')
    for source,fn in [('source','page-key.json'),('cross-volume-source','cross-volume-key.json')]:
        src=obj(directory/(source+'.json'))
        assert src['keySha256']==sha((base/fn).read_bytes())
        assert {t['source'] for t in src['results']}==set(obj(base/fn)['evidence'])
        loaded[source]=src
    for attr in ['manifest','binary','indexDigests','matcher']:
        assert all(d[attr]==src[attr] for d in loaded.values()),attr
    met={a:src[a] for a in ['manifest','binary','indexDigests','matcher']}
    mcps={r['id']:r['pages'] for r in loaded['mcp']['results']}
    rows=[]
    for q,h in zip(obj(tests),loaded['focus']['results'],strict=True):
        ident=q['id']
        assert ident==h['id']
        targets=list(q['primary'])+key['alsoDirect'].get(ident,[])
        def evaluate(pages):
            primary=[i for i,p in enumerate(pages,1) if p in targets]
            first=primary[0] if primary else None
            original=next((i for i,p in enumerate(pages,1) if p in q['primary']),None)
            related=[p for p in pages if p in q['related'] and p not in targets]
            if ident=='K10' and 'B2-P109' in pages:related.append('B2-P109')
            state='直接' if first else ('相关但不足' if related else '未见直接依据' if pages else '无候选')
            return dict(pages=pages,rank=first,originalRank=original,state=state,related=related)
        entry=dict(id=ident,group=q['group'],expected=q['expected'],ok=h['ok'],scope=h['scope'],hook=h['hook'],
                   matcher=h['matcher'],effective=h['effective'],reason=h['reason'])
        if q['expected']:
            entry.update(accepted=targets,automatic=evaluate(h['pages'] if h['effective'] else []),manual=evaluate(mcps[ident]))
        else:
            assert ident not in mcps
            entry.update(unwantedCandidates=h['pages'])
        rows.append(entry)
    historyGroups={g:metric([row for row,c in zip(loaded['historical']['results'],obj(history),strict=True) if c['group']==g]) for g in dict.fromkeys(r['group'] for r in obj(history))}
    hist=metric(loaded['historical']['results'])
    followup=[]
    for r in loaded['keywords']['results']:
        item=next(t for t in rows if t['id']==r['id'])
        best=next((i for i,p in enumerate(r['pages'],1) if p in item['accepted']),None)
        followup.append(dict(id=r['id'],naturalRank=item['manual']['rank'],keywordRank=best,pages=r['pages']))
    groups={k:metric([r for r in rows if r['group']==k]) for k in dict.fromkeys(r['group'] for r in rows)}
    trace={r['id']:r for r in loaded['opens']['results']}
    assert set(trace)=={q['id'] for q in rows if q['id'].startswith('A')}|{'N03','K03','K05'}
    assert all(t['hook']==next(q['hook'] for q in rows if q['id']==i) for i,t in trace.items())
    audit=dict(attachmentOnly=[i for i in trace if i.startswith('A')],
               attachmentTextbookOpens=[i for i,t in trace.items() if i.startswith('A') and t['textbookIndexRequested']],
               attachmentScopeOpens=[i for i,t in trace.items() if i.startswith('A') and 'data/scope.json' in t['observed']],
               childScienceTextbookOpened=trace['N03']['textbookIndexRequested'],
               positiveControl=trace['K03']['textbookIndexRequested'],
               originalOnlyControl=trace['K05']['textbookIndexRequested'] and trace['K05']['excludePersonalInstruction'] and trace['K05']['onlySourceInstruction'] and not trace['K05']['hasSummary'])
    summary=metric(rows)
    save(out,dict(**met,history=hist,historyGroups=historyGroups,indexAudit=audit,focus=summary,groups=groups,keywordProbes=followup,sourcePages=src['count'],sourceFragments=src['fragments'],
        criteriaSha256=src['keySha256'],historicalSha256=sha(history.read_bytes()),focusSha256=sha(tests.read_bytes()),results=rows))
    print(json.dumps({'history':hist,'focus':summary},ensure_ascii=False,indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--evidence',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    score(a.evidence,a.out)
