"""Verify preselected page quotations with independent text reads, without requesting PDF pictures."""
from read_candidates import *

def verify(home,tests,key,out):
    assert __debug__
    c=Local(home)
    check=obj(key)
    refs=check['evidence']
    primary=set().union(*(set(r['primary']) for r in obj(tests)))
    assert primary.union(*check['alsoDirect'].values())==set(refs)
    pages={p['id']:p for p in obj(c.home/'data/library.json')['pages']}
    rows=[]
    with closing(Stdio(c)) as api:
        for k,quotes in refs.items():
            page=json.loads(api.call('read_chemistry_page',source=k))
            indexed=pages[k]
            for name in ['id','book','pdf','paper','location','title','lesson','text']:
                assert indexed[name]==page[name],(k,name)
            text=''.join(page['text'].split())
            assert all(q in text for q in quotes),(k,[q for q in quotes if q not in text])
            rows.append(dict(source=k,location=page['location'],lesson=page['lesson'],title=page['title'],
                             textSha256=sha(page['text'].encode()),quoteOffsets=[text.index(q) for q in quotes]))
            print(k,page['location'],len(quotes),flush=True)
    save(out,dict(**c.metadata,keySha256=sha(key.read_bytes()),count=len(rows),
        fragments=sum(len(q) for q in refs.values()),method='MCP read_chemistry_page text equals indexed text. Offsets remove Unicode whitespace.',
        results=rows))
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--home',type=Path,required=True)
    p.add_argument('--tests',type=Path,required=True)
    p.add_argument('--key',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    verify(a.home,a.tests,a.key,a.out)
