"""Independent tables for local hook invocation, direct searches, and lesson context."""
import argparse,csv,json,collections,gzip
from pathlib import Path
from pack_capture import sha,sha_bytes,read,dumps,OLD,NEW
def instruments(home):
    hook={};lookup={};records={};targets={}
    for v,version in [('before',OLD),('after',NEW)]:
        m=gzip.decompress((home/'assembly'/(v+'.json.gz')).read_bytes());assert sha_bytes(m)==version
        manifest=json.loads(m);doc=read(home/'raw'/(v+'.json'))
        assert doc['version']==v
        assert doc['input']['work/chemview']==manifest['binaries']['linux-amd64']
        assert doc['script']==sha(home/'hook_replay.py')
        assert doc['control'] and ('data/scope.json','open') in map(tuple,doc['control'])
        for label,h in doc['fixtureSha256'].items():assert sha(home/'fixtures'/(label+'.json'))==h
        for k,h in doc['input'].items():
            if k.startswith('data/'):assert manifest['files'][k]==h
        rows=hook[v]={r['id']:r for r in doc['cases']};assert len(rows)==len(doc['cases'])==106
        slots=collections.Counter()
        for k,r in rows.items():
            a=r['actual'];ev=a['events']; opened={f for f,t in ev if t in ('open','read')}
            assert all(f.startswith('data/') and t in ('read','open')for f,t in ev)
            assert not a['exit'] and not a['stderr']
            if a['returned']:assert a['bytes']>0 and a['candidates'] and {'data/library.json','data/models.json'}<=opened
            else:assert not a['bytes']and not a['candidates'] and opened<= {'data/scope.json'}
            ok=a['returned']==r['expected']
            slots['shouldRun' if r['expected']else 'skip']+=1
            slots['matched'if ok else'missed'if r['expected']else 'falsePositive']+=1
            if r['explicitlyBlocked']:slots['blocked']+=1
            denied=(r['explicitlyBlocked'] and bool(opened))
            if denied:slots['lexiconWhenBlocked']+=1
            strict=ok and not denied
            assert (not r['issues'])==(r['conclusion']=='通过')==strict,k
            slots['strictPass'if strict else'strictFail']+=1
        assert slots['shouldRun']==47 and slots['skip']==59 and slots['blocked']==13
        folder=home/('look-'+v);z=read(folder/'lookup.json')
        assert z['script']==sha(home/'lookup.py') and z['hooks']==sha(home/'raw'/(v+'.json'))
        assert not z['issues']and z['host']==manifest['binaries']['linux-amd64'] and z['stamp']==doc['stamp']
        rank=collections.Counter()
        cases=lookup[v]={q['id']:q for q in z['cases']};assert len(cases)==len(z['cases'])==34
        for k,c in cases.items():
            meta=rows[k];q=c['command'];assert q['arguments']==dict(query=meta['question'],limit=3,excludePersonal=True)
            assert q['tool']=='search_chemistry'and not q['events']
            assert c['primary']==meta['primary']and c['hook']==meta['actual']['candidates']
            pages=[p['id']for p in c['hits']]
            assert len(set(pages))==3 and all(p['matches'] and p['verbatimAfterWhitespace']for p in c['hits'])
            if c['hook']:assert c['hook']==pages
            n=next((i for i,p in enumerate(pages,1)if p in c['primary']),None)
            assert n==c['rank'];rank[str(n or 0)]+=1
        vtargets=targets[v]={x['id']:x for x in z['triples']};assert len(vtargets)==3
        for k,a in vtargets.items():
            text=rows[k]['question'];found=a['find'];plan=a['plan']
            assert not found['events']and not plan['events']and not a['personal']
            assert found['tool']=='find_visuals' and found['arguments']==dict(query=text,limit=5)
            assert plan['tool']=='prepare_lesson' and plan['arguments']==dict(segments=[text],excludePersonal=True)
            assert a['search']==[p['id']for p in cases[k]['hits']]
            first=(a['found'][0]==a['plannedMedia'][0]==a['visual'] and a['plannedPages'][0]==a['search'][0]==a['desired'])
            assert first==a['firstChoices']
        imgs={}
        for p in z['pages']:
            q=p['trace'];k=p['id'];assert q['arguments']==dict(source=k,image=True) and q['tool']=='read_chemistry_page'
            assert p['matches']and not q['events'] and p['sourceSha256']==manifest['files'][p['reference']]
            assert min(p['size'])>=400
            if p['image']:assert sha(folder/p['image'])==p['imageSha256']
            imgs[k]=p['imageSha256']
        assert len(imgs)==4
        records[v]=dict(hook=dict(slots),directRanks=dict(rank),images=imgs,lessonHits=sum(a['firstChoices']for a in vtargets.values()),
                        firsts31=sum(q['rank']==1 for k,q in cases.items()if rows[k]['set']=='independent'))
    assert records['before']['images']==records['after']['images']
    table=[];ranks=[]
    def yes(v):return '是'if v else'否'
    def cite(v):return ' '.join(z['id']for z in v['hits'])
    assert list(hook['before'])==list(hook['after'])
    for k,a in hook['before'].items():
        b=hook['after'][k]
        assert a['actual']['inputSha256']==b['actual']['inputSha256']
        assert all(a[t]==b[t]for t in ('set','question','expected','primary','related','explicitlyBlocked'))
        line={'编号':k,'问题':a['question'],'应查教材':yes(a['expected']),'明确限制':yes(a['explicitlyBlocked'])}
        for q,label in ((a,'R48'),(b,'R49')):
            r=q['actual'];line[label+'返回']=yes(r['returned']);line[label+'出页']=' '.join(r['candidates'])
            line[label+'打开项']=' '.join(sorted({f for f,t in r['events'] if t=='open'}))
            line[label+'实测']=q['conclusion'];line[label+'异常']='、'.join(q['issues'])
        table.append(line)
        if k in lookup['before']:
            line={'编号':k,'问题':a['question'],'主引页':' '.join(a['primary'])}
            for ver,label in [('before','R48'),('after','R49')]:
                c=lookup[ver][k];line[label+'主动检索']=cite(c);line[label+'主引页排序']=c['rank']or '前三未见'
                t=targets[ver].get(k)
                line[label+'首项素材']=t['found'][0]if t else''
                line[label+'备课首项教材']=t['plannedPages'][0]if t else''
                line[label+'备课首项素材']=t['plannedMedia'][0]if t else''
            ranks.append(line)
    return records,table,ranks
def write(rows,file):
    with file.open('x',newline='',encoding='utf-8-sig')as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    o=p.parse_args();stats,tbl,ranks=instruments(o.root)
    dumps(o.out/'search.json',stats);write(tbl,o.out/'hook.csv');write(ranks,o.out/'direct.csv')
    print({v:{k:x for k,x in r.items()if k!='images'}for v,r in stats.items()})
