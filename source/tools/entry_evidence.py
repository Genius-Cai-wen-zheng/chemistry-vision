"""Verify two independent offline HTML runs against the actual installed SQLite and page bytes.

Compare either two fresh entryqa.py --open-pages --all reports or archived
Chromium / Firefox reports. Only the elapsed time and callback order may vary.
Each frame number, embedded-page hash, title, decoded size, and link must agree.
Run inside a restored source tree. Does not contact external services.
"""
from base64 import b64decode
from contextlib import closing
from collections import Counter
from pathlib import Path
from io import BytesIO
import argparse
import hashlib
import json
import sqlite3
import string
from PIL import Image

def sha(b):
    return hashlib.sha256(b).hexdigest()

def verify_file(data,repo):
    manifest=(repo/'distribution.json').read_bytes()
    table={key:v for v,key in (l.split('  ',1) for l in (repo/'SHA256SUMS').read_text().splitlines())}
    assert sha(manifest)==table['distribution.json']
    release=json.loads(manifest)
    def get(name):
        b=(data/name).read_bytes()
        assert sha(b)==release['files'][name],name
        return b
    database='data/chemistry.sqlite'
    get(database)
    catalog=json.loads(get('data/library.json'))
    state={}
    db=(data/database).resolve().as_uri()+'?mode=ro&immutable=1'
    with closing(sqlite3.connect(db,uri=True))as sql:
        assert sql.execute('pragma integrity_check').fetchall()==[('ok',)]
        pages={x[0]:x[1:] for x in sql.execute('select source,book,pdf,paper from pages')}
        ref=set(sql.execute('select visual,source,primary_ref from visual_sources'))
        lessons={i:(source,frames) for i,source,frames in sql.execute('select id,source,frame_count from visuals')}
    assert len(pages)==778 and len(lessons)==1369 and len(ref)==2833
    assert len(catalog['pages'])==len(pages) and len(catalog['assets'])==len(lessons)
    for page in catalog['pages']:
        book,pdf,paper=pages[page['id']]
        assert (page['book'],page['pdf'])==(book,pdf)
        if paper is None:
            # No numbered page on covers / inserts. The JSON contract uses
            # zero where the SQL export has NULL. There is never a page P0.
            assert page['paper']==0 and page['id']==f'B{book}-D{pdf}'
            assert '纸书' not in page['location']
        else:
            assert paper>0 and page['paper']==paper and page['id']==f'B{book}-P{paper}'
    visual_sources=set()
    for a in catalog['assets']:
        k=a['id']
        assert (a['source'],a.get('stepCount',0))==lessons[k]
        visual_sources.add((k,a['source'],1))
        secondary=a.get('additional',[])
        assert a['source'] not in secondary and len(secondary)==len(set(secondary))
        for extra in secondary:visual_sources.add((k,extra,0))
        state[k]=dict(count=a.get('stepCount',0),pages={a['source'],*secondary})
    assert ref==visual_sources
    sheets={}
    for key in sorted({page for _,page,_ in ref}):
        book,pdf,paper=pages[key]
        assert key==f'B{book}-P{paper}'
        prefix=f'window.chemPage("{book}/{pdf}","'.encode()
        data_uri=get(f'pages/{book}/{pdf}.js')
        assert data_uri.startswith(prefix) and data_uri.endswith(b'");')
        payload=data_uri[len(prefix):-3]
        uri,encoded=payload.split(b',',1)
        assert uri==b'data:image/webp;base64'
        image=b64decode(encoded,validate=True)
        with Image.open(BytesIO(image)) as im:
            assert im.format=='WEBP'
            size=list(im.size)
        sheets[key]=dict(uri=sha(payload),file=sha(image),pdf=pdf,size=size,
                         button=f'direct/page:{book-1}:{paper}')
    return state,sheets,table['distribution.json'],release['binaries']

def rows(path,expected,sheets):
    raw=path.read_bytes()
    run=json.loads(raw)
    rows={row['id']:row for row in run['checks']}
    assert set(rows)==set(expected) and len(rows)==len(run['checks'])==run['resources']
    assert not run['errors'] and run['pages']['open'] and run['pages']['strict']
    counts=Counter()
    responses=Counter()
    for ident,row in rows.items():
        item=expected[ident]
        assert all(c in string.hexdigits for c in row['sha256']) and len(row['sha256'])==64
        n=item['count']
        assert n==row['length']==row['confirmed'] and not row['errors'] and not row['gaps'],ident
        assert set(row['images'])==item['pages']
        assert [i for act,i,_ in row['events'] if act=='step']==([n]+list(range(1,n)) if n else []),ident
        events=Counter(act for act,_,_ in row['events'])
        assert events['load']==1 and not (set(events)-{'step','load','invalidStep'})
        responses.update(events)
        targets={}
        for key,value in row['images'].items():
            assert value==sheets[key]['uri'],(ident,key)
            targets['guide/source:'+key]=key
        for key,steps in row['buttons'].items():
            assert key in item['pages'] and steps==sorted(set(steps)) and steps
            assert all((1<=s<=n if n else s==0)for s in steps)
            targets[sheets[key]['button']]=key
            counts['directStates']+=len(steps)
        assert set(row['opened'])==set(targets),ident
        for action,key in targets.items():
            opening=row['opened'][action]
            assert opening['ref']==key and 'error' not in opening
            assert all(opening[k]==sheets[key][k]for k in ['pdf','size'])
            assert 'PDF' in opening['title'] and str(opening['pdf']) in opening['title']
            if action.startswith('direct/'):
                assert opening['step'] in row['buttons'][key]
            else:assert opening['step']==n
        counts.update(dict(images=len(item['pages']),direct=len(row['buttons']),opened=len(targets)))
    assert run['steps']==responses['step']==run['requested']
    assert run['injections']==responses['invalidStep']
    counts['unique']=len(sheets)
    assert not run['pages']['gaps'] and all(run['pages'][k]==v for k,v in counts.items())
    summary=dict(file=path.name,sha256=sha(raw),snapshot=run['snapshot'],browser=run['browser'],
                 transport=run.get('transport','earlier format'),runtime=run.get('runtimeSHA256'),
                 responses=dict(responses),pages=dict(counts))
    return rows,summary

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('reports',type=Path,nargs='+')
    p.add_argument('--repo',type=Path,default=Path('..'))
    p.add_argument('--dist',type=Path,default=Path('dist'))
    p.add_argument('--out',type=Path,default=Path('work/entry-comparison.json'))
    a=p.parse_args()
    expected,sheets,release,executables=verify_file(a.dist,a.repo)
    previous=None
    digest=hashlib.sha256()
    records=[]
    for path in a.reports:
        trace,summary=rows(path,expected,sheets)
        if summary['runtime']:assert summary['runtime'] in executables.values()
        records.append(summary)
        if previous is not None:
            for k in expected:
                for field in ('sha256','bytes','length','confirmed','images','buttons','opened'):
                    assert trace[k][field]==previous[k][field],(k,field)
                assert sorted(x[0]for x in trace[k]['events'])==sorted(x[0]for x in previous[k]['events'])
        else:
            for k in sorted(trace):
                digest.update((k+' '+trace[k]['sha256']+'\n').encode())
        previous=trace
    assert records
    result=dict(release=release,htmlSetDigest=digest.hexdigest(),htmlCount=len(expected),
                evidence=records,images=sheets)
    a.out.parent.mkdir(exist_ok=True,parents=True)
    a.out.write_text(json.dumps(result,ensure_ascii=False,indent=1)+'\n',encoding='utf-8')
    print(release[:10],len(records),'reports',len(expected),'documents,',len(sheets),'page URIs verified',digest.hexdigest())
if __name__=='__main__':main()
