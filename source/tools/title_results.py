"""Reconcile CLI and MCP lookup artifacts with two specific releases.

A direct CLI (--exe) capture is accepted only with an exact binary digest.
Recompute ranks from returned IDs and independently verify the expected
catalog links and complete set of input requests. No model quality inference.
"""
from pathlib import Path
import argparse,json,hashlib
from collections import Counter
from tools.title_recall import requests, make_query

def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def verify(file,release,lib,items,plain):
    report=json.loads(file.read_bytes())
    info=report['meta']
    m=json.loads(release.read_bytes())
    assert report['complete']and info['index']==sha(lib)==m['files']['data/library.json']
    assert info['release']in (None,sha(release)) and info['exe']==m['binaries']['linux-amd64']
    assert info['plain']==plain and info['limit']==0
    seen=set();topic=Counter();visual=Counter()
    for r in report['checked']:
        key=r['key']
        assert key not in seen
        seen.add(key)
        expected=items[key]
        assert all(r[k]==v for k,v in expected.items())
        assert r['query']==make_query(expected,plain)
        page=next((i+1 for i,s in enumerate(r['pages'])if s==r['source']),None)
        picture=next((i+1 for i,s in enumerate(r['visuals'])if s in r['expectedVisuals']),None)
        assert page==r['pageRank']and picture==r['visualRank']
        summary=topic if r['category']=='topic'else visual
        summary.update(total=1,source1=int(page==1),visual1=int(picture==1),
            source3=int(page is not None),visual5=int(picture is not None),joint=int(bool(page and picture)))
    assert seen==items.keys()
    for k,scores in [('topic',topic),('asset',visual),('total',topic+visual)]:
        assert scores==report['counts'][k]
    return dict(file=file.name,digest=sha(file),distribution=sha(release),exe=info['exe'],
                viaExecutable=not bool(info['release']),plain=plain,counts=report['counts'])
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('folder',type=Path)
    p.add_argument('--index',type=Path,default=Path('dist/data/library.json'))
    p.add_argument('--release',type=Path,default=Path('../distribution.json'))
    p.add_argument('--out',type=Path,default=Path('work/title-results.json'))
    o=p.parse_args()
    ids={r['key']:r for r in requests(json.loads(o.index.read_bytes()))}
    assert len(ids)==2122
    baseline=o.folder/'r48-distribution.json'
    out=dict(index=sha(o.index),script=sha(Path(__file__)),repeatedLessonEntries=sum(bool(r['lesson']) for r in ids.values()),
        baseline=verify(o.folder/'before-recall.json',baseline,o.index,ids,False),
        quoted=verify(o.folder/'candidate-recall.json',o.release,o.index,ids,False),
        plain=verify(o.folder/'plain.json',o.release,o.index,ids,True))
    for v in ['quoted','plain']:
        totals=out[v]['counts']['total']
        assert totals['total']==totals['source1']==totals['visual1']==2122
    o.out.parent.mkdir(exist_ok=True,parents=True)
    o.out.write_text(json.dumps(out,indent=1,ensure_ascii=False)+'\n')
    for k in ('baseline','quoted','plain'):print(k,out[k]['counts']['total'])
if __name__=='__main__':main()
