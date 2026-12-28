"""Build the historical testcase key list from evidence, without executing the old reports."""
from pathlib import Path
import json,sys,hashlib,csv,argparse,collections,zipfile
from relay import primary,result_name,expected
from publish import record_type,TITLES
from run import SUITES
from evidence import sha,read,dump
def extract(old, dst, sci):
    match={v:k for k,v in (line.split('  ')for line in (old/'SHA256SUMS.txt').read_text().splitlines())}
    for name in ('summary.json','records.js','raw.zip'):
        assert match[name]==sha(old/name)
    summary=read(old/'summary.json')
    text=(old/'records.js').read_text()
    prefix='window.recordsArchive='
    assert text.startswith(prefix) and text.endswith(';\n')
    payload=json.loads(text[len(prefix):-2]); assert payload['summary']['version']==summary['version']
    batches={'science50':list(SUITES['science'])+['baseline'],**primary}
    index={result_name(k):batch for batch,seq in batches.items()if batch!='native' for k in seq}
    data={}; n=collections.Counter(); statuses=collections.Counter()
    for c in payload['records']:
        g=c['group']; key=(g,c['id']);typ=c['type']
        assert record_type(*key)==typ
        category=index.get(g)
        if g=='simulation':category='模拟性能'
        if g=='on-site':category='真机'
        assert category and key not in data
        value={field:c[field]for field in ('group','id','severity','type','conclusion')}
        value.update(batch=category,criterion_sha256=hashlib.sha256(c['expected'].encode()).hexdigest())
        data[key]=value;n[category,typ]+=1;statuses[typ,c['conclusion']]+=1
    assert dict(statuses)=={(k,a):b for k,v in summary['status'].items() for a,b in v.items()}
    assert n['science50','项目']==4113 and statuses['项目','通过']==11224
    groups={g:[v for (k,_),v in data.items() if k==g]for g in dict.fromkeys(key[0] for key in data)}
    live=[]
    for cmd in batches['science50']:
        grp=result_name(cmd)
        w=read(sci/(grp+'.json'))
        if grp=='baseline':cases=w
        else:
            cases=w['cases']
            assert w['versionAtStart']==w['versionAtFinish']==expected
        for c in cases:
            assert (grp,c['id'])in data
            oldrow=data[grp,c['id']]
            if 'severity'in c:assert c['severity']==oldrow['severity']
            assert c.get('ok') or c.get('conclusion')=='通过'
            live.append((grp,c['id']))
    assert len(set(live))==4113+38
    dst.mkdir(exist_ok=True,parents=True)
    with zipfile.ZipFile(old/'raw.zip')as z:
        archived=z.read('control/history.json');assert len(json.loads(archived))==181
        (dst/'history.json').write_bytes(archived)
    with (dst/'historical-keys.csv').open('w',encoding='utf-8-sig',newline='')as f:
        writer=csv.DictWriter(f,fieldnames=list(next(iter(data.values()))));writer.writeheader();writer.writerows(data.values())
    meta=dict(before=summary['version'],after=expected,counts=summary['status'],sha256={k:match[k]for k in ('summary.json','records.js','raw.zip')},keysSha256=sha(dst/'historical-keys.csv'),currentScience=len(live)-38,
        remaining=11224-4113,groups={g:dict(title=TITLES.get(g,g),batch=rows[0]['batch'],counts=dict(collections.Counter(v['type'] for v in rows))) for g,rows in groups.items()},
        batches={k:dict((typ,num)for (grp,typ),num in n.items()if grp==k)for k,_ in n})
    dump(dst/'catalog.json',meta);print(json.dumps(meta['batches'],ensure_ascii=False))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--old',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--science',type=Path,required=True);a=p.parse_args();extract(a.old,a.out,a.science)
