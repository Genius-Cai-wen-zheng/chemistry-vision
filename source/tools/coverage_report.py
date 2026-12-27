"""Offline chapter and evidence directory, derived only from this build.

Checks each association against the released SQLite catalog and validates the
physical references. A valid link never establishes the accuracy of a claim.
Run from source after build.sh with python tools/coverage_report.py.
"""
from pathlib import Path
from collections import Counter,defaultdict
import argparse,csv,hashlib,json,sqlite3,re
from zipfile import ZipFile,ZIP_DEFLATED

def sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def check(ok,record):
    if not ok:raise ValueError(str(record)[:300])
def pick(data,fields):
    return {k:data[k] for k in fields.split() if data.get(k) is not None}
def excel(text):
    text=str(text)
    return "'"+text if text.lstrip().startswith(('=','+','-','@')) else text
def rows(path,head,values):
    with path.open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.writer(f,quoting=csv.QUOTE_ALL)
        writer.writerow(head)
        writer.writerows([[excel(v) for v in row]for row in values])
def pack(dist,out):
    out.mkdir(parents=True,exist_ok=True)
    data=dist/'data'
    doc=json.loads((data/'library.json').read_bytes())
    database=data/'chemistry.sqlite'
    conn=sqlite3.connect(database.resolve().as_uri()+'?mode=ro&immutable=1',uri=True)
    fetch=conn.execute
    check(fetch('pragma integrity_check').fetchall()==[('ok',)],'integrity')
    check(not fetch('pragma foreign_key_check').fetchall(),'foreign keys')
    def same(sql,actual):
        expected=Counter(fetch('SELECT '+sql).fetchall())
        found=Counter(actual)
        if found!=expected:
            raise ValueError((sql,list((found-expected).elements())[:3],list((expected-found).elements())[:3]))
    page={p['id']:p for p in doc['pages']}
    assets={v['id']:v for v in doc['assets']}
    lessons={l['id']:l for l in doc['lessons']}
    same('source,book,pdf,lesson,title FROM pages',((k,p['book'],p['pdf'],p['lesson'] or None,p['title'])for k,p in page.items()))
    same('id,book,title FROM lessons',((k,l['book'],l['title'])for k,l in lessons.items()))
    same('id,name,source,frame_count FROM visuals',((k,a['name'],a['source'],a.get('stepCount',0))for k,a in assets.items()))
    same('visual,source FROM visual_sources',((k,q)for k,a in assets.items()for q in set([a['source'],*a['additional']])))
    same('visual,lesson FROM visual_lessons',((k,q)for k,a in assets.items()for q in a['lessons']))
    same('visual,component FROM visual_parts',((k,q)for k,a in assets.items()for q in a.get('parts',[])))
    same('visual,model FROM related_models',((k,q)for k,a in assets.items()for q in a.get('linkedModels',[])))
    topics=[(k,i,t)for k,l in lessons.items()for i,t in enumerate(l['topics'],1)]
    same('lesson,seq,source,title,coverage FROM topics',((k,i,t['source'],t['text'],t['mode'])for k,i,t in topics))
    same('lesson,seq,visual FROM topic_visuals',((k,i,a)for k,i,t in topics for a in t['visuals']))
    figrows=[(f['code'],k,f['name'],f['kind'],f['caption'],f"previews/{p['book']}_{p['pdf']}_{i}.webp")for k,p in page.items()for i,f in enumerate(p['figures'],1)]
    same('code,source,name,category,caption,preview FROM figures',figrows)
    for k,p in page.items():
        check((dist/'pages'/str(p['book'])/(str(p['pdf'])+'.js')).stat().st_size>0,k)
        check(all(f['source']==k for f in p['figures']),k)
    for k,*_,path in figrows:check((dist/path).stat().st_size>0,k)
    for k,b in enumerate(doc['books'],1):
        check(sha(dist/'books'/b['asset'])==b['sha256'],b['short'])
        check(sorted(p['pdf'] for p in page.values() if p['book']==k)==list(range(1,b['pages']+1)),k)
    for k,i,t in topics:
        check(t['visuals'] and page[t['source']]['lesson']==k and all(a in assets for a in t['visuals']),(k,i,t))
    states=defaultdict(list)
    for k,i,n,s,preview in fetch('SELECT visual,seq,name,source,preview FROM states ORDER BY visual,seq'):
        check(s in page and (dist/preview).stat().st_size>0 and i==1+len(states[k]),(k,i))
        states[k].append([n,s])
    for k,a in assets.items():
        check(len(states.get(k,[]))==a.get('stepCount',0),k)
        check(a['source'] in page and all(q in page for q in a['additional']),k)
        check('html' in a['formats'] and (data/'stage.html').is_file(),k)
        for fmt in a['formats']:
            if fmt=='glb' and a.get('parts'):
                check(len(a['parts'])==2 and all('glb' in assets[q]['formats']for q in a['parts']),k)
            elif fmt in ('svg','glb','mp4','png','steps'):
                ext={'png':'webp','steps':'steps.json'}.get(fmt,fmt)
                check((data/'media'/(a['key']+'.'+ext)).stat().st_size>0,(k,fmt))
    # Compare the printed page actually visible in the exported drawing to
    # each step of the machine catalog. Checking only the parent visual hid
    # exercises that moved to the following page.
    labels=0
    cross=Counter()
    for k,a in assets.items():
        for name,source in states.get(k,[]):
            if source!=a['source']:cross[k]+=1
        if not re.fullmatch(r'explore/x[1-5]-walk[1-5][0-9]{2}',k) and k not in ('explore/x5-numbering','explore/x5-mass'):continue
        pattern=r'原题\s*(\d+)\s*页' if '-walk' in k else r'第\s*(\d+)\s*页'
        named=[('',a['source'])]+[('.s%02d'%i,s)for i,(_,s)in enumerate(states[k],1)]
        for suffix,source in named:
            svg=(data/'media'/(a['key']+suffix+'.svg')).read_text()
            match=re.search(pattern,svg)
            check(match and int(match[1])==page[source]['paper'],(k,suffix,source,'SVG reference'))
            labels+=1
    check(labels==280,('page labels',labels))
    nonlesson=[a for a in assets.values() if not a['lessons']]
    # Do not coerce the end-of-chapter questions into a numbered lesson.
    check(all('章末自我评价' in page[a['source']]['title'] for a in nonlesson),'review scope')
    counts=dict(books=len(doc['books']),chapters=len({l['cid']for l in lessons.values()}),lessons=len(lessons),
        pages=len(page),figures=len(figrows),themes=len(topics),links=sum(len(t['visuals'])for k,i,t in topics),
        direct=len({a for k,i,t in topics for a in t['visuals']}),assets=len(assets),
        review=len(nonlesson),reviewPages=len({a['source']for a in nonlesson}),
        steps=sum(map(len,states.values())),crossPageSteps=sum(cross.values()),crossPageAssets=len(cross),labels=labels,classes=dict(Counter(a['kind']for a in assets.values())))
    check([counts[x]for x in ['books','chapters','lessons','pages','figures','themes','assets','steps']]
          ==[5,15,65,778,4874,753,1369,3535],counts)
    stamp=dict(json.loads(Path('work/build/scene-version.json').read_bytes()),
        librarySHA=sha(data/'library.json'),databaseSHA=sha(database),appSHA=sha(dist/'app.js'))
    src=dict(stamp=stamp,counts=counts,
      books=[pick(b,'short name2 title pages') for b in doc['books']],
      lessons=[pick(l,'id book sec title ch chapter question')for l in lessons.values()],
      topics=[dict(lesson=k,ordinal=i,**pick(t,'source text visuals'))for k,i,t in topics],
      pages=[pick(p,'id book location title lesson pdf paper')for p in page.values()],
      figures=[dict(id=k,source=s,name=n,category=c,text=t)for k,s,n,c,t,_ in figrows],
      assets=[pick(a,'id name kind source additional category tip keywords origin formats lessons parts linkedModels') for a in assets.values()],
      states=states)
    template=Path(__file__).with_name('coverage.html').read_text()
    check(template.count('@@DATA@@')==1,'data placeholder')
    blob=json.dumps(src,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c').replace('>','\\u003e').replace('&','\\u0026')
    (out/'index.html').write_text(template.replace('@@DATA@@',blob),encoding='utf-8')
    rows(out/'topics.csv',['册次','章名','课目ID','课目名称','课内序号','主题','原页ID','纸书与PDF页码','相关素材名称','素材ID'],
        ((doc['books'][lessons[k]['book']-1]['short'],lessons[k]['chapter'],k,lessons[k]['title'],i,t['text'],t['source'],
          page[t['source']]['location'],' | '.join(assets[a]['name'] for a in t['visuals']),' | '.join(t['visuals']))for k,i,t in topics))
    rows(out/'assets.csv',['素材ID','名称','类型','主参考页ID','所在页','补充页','来源课目或章末','关联课目ID','可导出格式','步骤数','模型资料来源'],
        ((k,a['name'],a['category'],a['source'],page[a['source']]['location'],' | '.join(a['additional']),page[a['source']]['title'],
         ' | '.join(a['lessons']),' | '.join(a['formats']),a.get('stepCount',0),a.get('origin',''))for k,a in assets.items()))
    rows(out/'figures.csv',['素材编码','原页ID','册页位置','标识','类别','编目说明'],
         ((k,s,page[s]['location'],n,c,t)for k,s,n,c,t,_ in figrows))
    rows(out/'steps.csv',['素材ID','步骤','步骤名','原页ID','所在页'],
         ((k,i,n,s,page[s]['location'])for k,frames in states.items()for i,(n,s) in enumerate(frames,1)))
    info=dict(stamp=stamp,counts=counts,files={name:sha(out/name)for name in ['index.html','topics.csv','assets.csv','figures.csv','steps.csv']})
    (out/'summary.json').write_text(json.dumps(info,ensure_ascii=False,indent=1)+'\n')
    conn.close()
    print(counts,flush=True)
    return info
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--out',type=Path,default=Path('work/coverage'))
    ap.add_argument('--dist',type=Path,default=Path('dist'))
    ap.add_argument('--zip',type=Path)
    args=ap.parse_args()
    info=pack(args.dist,args.out)
    if args.zip:
        args.zip.parent.mkdir(exist_ok=True,parents=True)
        with ZipFile(args.zip,'w',ZIP_DEFLATED)as z:
            for name in [*info['files'],'summary.json']:z.write(args.out/name,name)
