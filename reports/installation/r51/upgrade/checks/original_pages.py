"""Verify the frozen direct-answer references in the installed PDFs, database, JSON index and MCP."""
from state import *
from contextlib import ExitStack,closing
import sqlite3,fitz,unicodedata

def clean(v):return ''.join(unicodedata.normalize('NFKC',v).replace('\ufeff','').split())

def audit(p,key,out):
    old,app,data=setup(p)
    lib=read(app/'data/library.json')
    items={r['id']:r for r in lib['pages']}
    assert sha(key)=='188846adefdfa2f15a982c222b566e86afbc6202e0a3dc00fd7b8e4ac3734b69'
    sources=read(key)['evidence']
    checks=[]
    with ExitStack() as group:
        db=group.enter_context(closing(sqlite3.connect((app/'data/chemistry.sqlite').as_uri()+'?mode=ro&immutable=1',uri=True)))
        client=group.enter_context(interface(p))
        assert Path(client.call('library_overview')['application'])==app
        books={i:group.enter_context(fitz.open(app/'books'/b['asset'])) for i,b in enumerate(lib['books'],1)}
        for source,quotes in sources.items():
            idx=items[source]
            raw=db.execute('select paper,pdf,body from pages where source=?',(source,)).fetchone()
            page=client.call('read_chemistry_page',source=source)
            assert raw[:2]==(page['paper'],page['pdf'])==(idx['paper'],idx['pdf'])
            pdf=books[idx['book']][idx['pdf']-1].get_text()
            texts=[clean(t) for t in (pdf,raw[2],idx['text'],page['text'])]
            assert all(clean(q) in text for text in texts for q in quotes),source
            checks.append(dict(source=source,paper=idx['paper'],pdf=idx['pdf'],book=idx['book'],
                normalizedPdfOffsets=[texts[0].index(clean(q)) for q in quotes],shortQuotes=len(quotes),
                allPdfSqliteIndexMcp=True))
            print('Confirmed',source,len(quotes),flush=True)
    assert len(checks)==18 and sum(t['shortQuotes'] for t in checks)==37
    assert retained(p,data)
    save(out,dict(manifest=NEW,criterionSha256=sha(key),pages=len(checks),fragments=37,
        normalization='NFKC, remove BOM and whitespace',sources=checks))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--session',type=Path,required=True)
    p.add_argument('--key',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    audit(Profile(a.session),a.key,a.out)
