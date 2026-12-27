"""Test whether two real MCP tools can recover declared catalog links by title.

Titles, page IDs and visual IDs come from library.json. Repeated chapter task
names are ambiguous and are tested with their lesson IDs. This is a record
lookup test, not evaluation of free-form teaching advice or page semantics.
"""
import argparse
import asyncio
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import random
from tools.session import chem,release_binary

def h(raw):return hashlib.sha256(raw).hexdigest()

def requests(db):
    topics=Counter(t['text'] for l in db['lessons']for t in l['topics'])
    for lesson in db['lessons']:
        for i,t in enumerate(lesson['topics'],1):
            title=t['text']
            yield dict(key='lesson/'+lesson['id']+'/'+str(i),title=title,source=t['source'],
                category='topic',expectedVisuals=t['visuals'],lesson=lesson['id']if topics[title]>1 else '')
    for a in db['assets']:
        yield dict(key=a['id'],title=a['name'],source=a['source'],category='asset',expectedVisuals=[a['id']],lesson='')

def make_query(r,plain):
    if plain:return r['title']
    if r['category']=='topic':
        return '请为高中化学备课，主题是「'+r['title']+'」，推荐能在课上展示的素材。'
    return '高中化学课要讲「'+r['title']+'」，帮我查资料并做一页课件。'

def rank(want,got):
    return next((i+1 for i,k in enumerate(got)if k in want),None)

async def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--app',type=Path,default=Path('dist'))
    p.add_argument('--release',type=Path,default=Path('..'))
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--exe',type=Path,help='local candidate instead of a verified release')
    p.add_argument('--plain',action='store_true')
    p.add_argument('--limit',type=int,default=0)
    p.add_argument('--resume',action='store_true')
    o=p.parse_args()
    lib=(o.app/'data/library.json').read_bytes()
    if o.exe:
        exe=o.exe.resolve();release=None
    else:
        exe=release_binary(o.release)
        manifest=(o.release/'distribution.json').read_bytes()
        release=h(manifest)
        assert h(lib)==json.loads(manifest)['files']['data/library.json']
    meta=dict(release=release,exe=h(exe.read_bytes()),index=h(lib),plain=o.plain,limit=o.limit)
    cases=list(requests(json.loads(lib)))
    assert Counter(r['category']for r in cases)==dict(topic=753,asset=1369)
    random.Random(49).shuffle(cases)
    initial={'lesson/523/19','explore/x4-structuredb','explore/x1-walk123'}
    cases.sort(key=lambda r:r['key'] not in initial)
    if o.limit:cases=cases[:o.limit]
    o.out.parent.mkdir(parents=True,exist_ok=True)
    if o.resume and o.out.exists():
        doc=json.loads(o.out.read_bytes())
        assert doc['meta']==meta
    else:
        assert not o.out.exists()
        doc=dict(meta=meta,checked=[],complete=False)
    records=doc['checked']
    def save():
        tmp=o.out.with_suffix('.part')
        doc['counts']={}
        for kind in ['topic','asset','total']:
            rows=[r for r in records if kind=='total'or r['category']==kind]
            doc['counts'][kind]=dict(total=len(rows),source1=sum(r['pageRank']==1 for r in rows),
                visual1=sum(r['visualRank']==1 for r in rows),source3=sum(bool(r['pageRank'])for r in rows),
                visual5=sum(bool(r['visualRank'])for r in rows),joint=sum(bool(r['pageRank']and r['visualRank'])for r in rows))
        tmp.write_text(json.dumps(doc,ensure_ascii=False,indent=1)+'\n',encoding='utf-8')
        tmp.replace(o.out)
        print(doc['counts']['total'],flush=True)
    try:
        async with chem(o.app,exe)as tool:
            for i,r in enumerate(cases):
                query=make_query(r,o.plain)
                if i<len(records):
                    assert all(records[i][k]==v for k,v in r.items()) and records[i]['query']==query
                    continue
                params=dict(query=query)
                if r['lesson']:params['lesson']=r['lesson']
                pages=await tool('search_chemistry',**params,excludePersonal=True,limit=3)
                visual=await tool('find_visuals',**params,limit=5)
                assert not pages['personal']
                ps=[a['source']for a in pages['pages']or []]
                vs=[a['id']for a in visual or []]
                assert len(ps)<=3 and len(vs)<=5
                row=dict(**r,query=query,pages=ps,visuals=vs,pageRank=rank([r['source']],ps),visualRank=rank(r['expectedVisuals'],vs))
                records.append(row)
                if i<3:print(r['key'],ps,vs,flush=True)
                if i==2 or (i+1)%100==0:save()
        assert len(records)==len(cases)
        doc['complete']=True
    finally:save()
    assert doc['counts']['total']['joint']==len(cases),'missing declared page or related visual in lookup window'
if __name__=='__main__':asyncio.run(main())
