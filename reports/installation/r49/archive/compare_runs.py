"""Compare two reports on the identical frozen test corpus and page criteria."""
from isolated_query import *

def compare(first,last,out):
    assert __debug__
    a,b=obj(first),obj(last)
    assert all(a[f]==b[f] for f in ['historicalSha256','focusSha256','criteriaSha256'])
    assert a['manifest']!=b['manifest']
    diffs=[]
    for before,after in zip(a['results'],b['results'],strict=True):
        assert all(before[k]==after[k] for k in ['id','group','expected'])
        if before==after:continue
        d=dict(id=before['id'],correct=[before['ok'],after['ok']],effective=[before['effective'],after['effective']])
        if before['expected']:
            assert before['accepted']==after['accepted']
            for kind in ['automatic','manual']:
                d[kind]=[before[kind]['rank'],after[kind]['rank']]
        diffs.append(d)
    digest=[f for f in a['indexDigests'] if a['indexDigests'][f]!=b['indexDigests'].get(f)]
    summary=dict(first=a['manifest'],last=b['manifest'],changedInputs=digest,matcherChanged=a['matcher']!=b['matcher'],
        history=[a['history'],b['history']],focus=[a['focus'],b['focus']],indexAudit=[a['indexAudit'],b['indexAudit']],
        fixedTrigger=[d['id'] for d in diffs if d['correct']==[False,True]],
        regressedTrigger=[d['id'] for d in diffs if d['correct']==[True,False]],
        lostAutomaticEvidence=[d['id'] for d in diffs if d.get('automatic') and d['automatic'][0] and not d['automatic'][1]],
        lostManualEvidence=[d['id'] for d in diffs if d.get('manual') and d['manual'][0] and not d['manual'][1]],
        differences=diffs)
    save(out,summary)
    print(json.dumps({k:v for k,v in summary.items() if k not in ['differences','history','focus','indexAudit']},ensure_ascii=False))
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--baseline',required=True,type=Path)
    p.add_argument('--candidate',required=True,type=Path)
    p.add_argument('--out',required=True,type=Path)
    a=p.parse_args()
    compare(a.baseline,a.candidate,a.out)
