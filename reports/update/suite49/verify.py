"""Python 3.11+ standard-library audit of the archived R49 evidence."""
from pathlib import Path
import csv,json,collections,io,gzip,lzma,re,html,argparse,sys
from pack_capture import sha,sha_bytes,read,delta,OLD,NEW,checked
from comparisons import instruments
from ratings import compare as score
from cross_steps import connect
from page_compare import compare_all
from teacher_checks import archive
from compare_delivery import compare as compare_exports
from matrix import evaluate as compare_history

def clean(p):
    f=p.as_posix();checked(f)
    assert not p.is_absolute() and not any(s.endswith(' ')or s.endswith('.')for s in p.parts)
    return f
def inventory(root):
    paths={clean(p.relative_to(root))for p in root.rglob('*')if p.is_file()and '__pycache__'not in p.parts}
    assert len(paths)==len({v.casefold()for v in paths})
    return paths
def hashes(root):
    f=root/'SHA256SUMS.txt';actual=inventory(root)-{'SHA256SUMS.txt'}
    listed={s[66:]:s[:64]for s in f.read_text().splitlines()}
    assert len(listed)==len(f.read_text().splitlines())and set(listed)==actual
    for k,v in listed.items():assert sha(root/k)==v,k
    return listed
def sheet(f):return list(csv.DictReader(f.open(encoding='utf-8-sig')))
def normalized(rows):
    return [{key:str(value)for key,value in r.items()}for r in rows]
def assembly(root,sc):
    a=root/'assembly';document=read(a/'result.json')
    assert document['script']==sha(root/'pack_capture.py')
    assert sha(a/'assembly-checksums.txt')==document['assemblySha256']
    assert document['tableSha256']==sha(a/'contents.csv.gz')
    checksums={r[66:]:r[:64]for r in (a/'assembly-checksums.txt').read_text().splitlines()}
    assert len(checksums)==document['assemblyEntries']==18
    prior={}
    for name,key,id in [('before','old',OLD),('after','new',NEW)]:
        b=gzip.decompress((a/(name+'.json.gz')).read_bytes())
        assert sha_bytes(b)==id==document[key]
        prior[name]=json.loads(b)
    m=prior['after'];old=prior['before']
    assert document['science']==sha(sc/'dist.sha256.xz')
    assert old['files']=={r[66:]:r[:64]for r in lzma.open(sc/'dist.sha256.xz','rt').read().splitlines()}
    assert document['changes']=={k:delta(old[k],m[k])for k in ('files','payload','binaries')}
    assert set(document['changes']['files'])=={'app.css','app.js','data/scope.json'}
    assert document['binaries']==m['binaries'] and len(m['binaries'])==6
    for arch,v in m['binaries'].items():
        assert checksums['runtime/'+arch+'/chemview'+('.exe' if arch.startswith('windows-')else'')]==v
    keys=set(); bypkg=collections.Counter(); sizes=collections.Counter()
    allgroups=collections.Counter();same=collections.Counter()
    with gzip.open(a/'contents.csv.gz','rt',encoding='utf-8-sig',newline='')as f:
        csvfile=csv.reader(f);next(csvfile)
        for file,pkg,n,crc,payload,project,label in csvfile:
            assert checked(file) not in keys and pkg in m['payload'] and re.fullmatch('[0-9a-f]{8}',crc)
            keys.add(file);bypkg[pkg]+=1;sizes[pkg]+=int(n)
            assert m['files'][file]==payload==project
            kind='data/media/'+Path(file).suffix if file.startswith('data/media/')else file.split('/')[0]
            allgroups[kind]+=1
            if m['files'][file]==old['files'][file]:same[kind]+=1;assert label=='相同'
            else:assert label=='有变化'
    assert set(keys)==set(m['files'])and len(keys)==document['files']==17215
    assert dict(allgroups)==document['allGroups']and dict(same)==document['sameByGroup']
    assert sum(same.values())==document['unchanged']==17212
    assert len(document['payload'])==len(bypkg)==len(m['payload'])==49
    assert sum(sizes.values())==document['expanded']
    assert sum(x['bytes']for x in document['payload'])==document['zipped']
    for p in document['payload']:
        file=p['file'];assert p['sha256']==m['payload'][file] and p['members']==bypkg[file]and p['total']==sizes[file]
    src=read(root/'differences.json');fixture=read(root/'replica.json')
    assert src['script']==sha(root/'diff_source.py')and src['versions'][1]==document['stamp']==fixture['stamp']
    assert src['app.js']['otherwiseIdenticalBytes']and src['app.css']['otherwiseIdenticalBytes']
    assert set(src['src']['differences'])=={'src/reader.js','src/reader.css'}
    assert fixture['manifest']==NEW and fixture['script']==sha(root/'replica.py')
    assert fixture['sourcePageHashes']==sha(sc/'page-bytes.json')
    assert fixture['rootEntries']==len(keys) and fixture['pageBytes']==778
    return document,m,fixture
def checks(root,sc,project,full=True):
    assemblyDoc,m,fixture=assembly(root,sc)
    files={'dist/'+k:v for k,v in {**m['files'],**fixture['routeSha256']}.items()}
    files.update({'work/chemview':m['binaries']['linux-amd64'],'dist/chemview.exe':m['binaries']['windows-amd64']})
    names={'launchers':7,'scope-boundary':20}
    if full:names.update({'review-sources':47,'step-pages':108})
    for name,count in names.items():
        doc=read(root/'raw'/(name+'.json'))
        assert doc['versionAtStart']==doc['versionAtFinish']==assemblyDoc['stamp']
        assert len(doc['cases'])==count and doc['counts']=={'通过':count}
        assert all(c['conclusion']=='通过'for c in doc['cases'])
        for k,v in doc['input'].items():assert files[k]==v,k
        if project:
            for k,v in doc['probeSha256'].items():assert sha(project/'acceptance'/k)==v,k
    evidence=read(sc/'page-bytes.json')['pages']
    stats,table,ranks=instruments(root)
    assert read(root/'search.json')==stats and sheet(root/'hook.csv')==normalized(table)
    assert sheet(root/'direct.csv')==normalized(ranks)
    cases,meta=score(root);stored=read(root/'d07/comparison.json')
    assert meta=={k:v for k,v in stored.items()if k!='references'}
    assert sheet(root/'d07/ratings.csv')==normalized(cases)
    for g in stored['references']:
        raw=evidence[g['source'][6:-3]]
        assert sha(root/'d07'/g['file'])==g['sha256']==raw['decoded']
        assert raw['js']==m['files'][g['source']]==g['sourceSha256']
    assert meta['changed']==['D07'] and meta['identicalPageOrders']==61 and meta['positive']==31
    assert [len(meta[k][str(n)])for k in ['primary','direct'] for n in range(4)]==[0,25,6,0,0,26,5,0]
    assert stats['after']['hook']['strictPass']==106 and stats['before']['hook']['strictPass']==76
    return names
def gui(root,prior,sc):
    rows,stats=connect(root,prior/'steps.csv',sc/'page-bytes.json')
    assert normalized(rows)==sheet(root/'steps.csv')
    assert json.loads(json.dumps(stats))==read(root/'steps.json')
    assert [stats[k]for k in ('projects','otherSourceProjects','states','exerciseSteps','buttons','resets')]==[107,68,434,219,868,107]
    pages,points,body=compare_all(root,prior)
    assert normalized(pages)==sheet(root/'controls.csv')
    assert points==read(root/'controls.json') and body==(root/'controls.html').read_text()
    def resolve_link(u):
        base=prior if u.startswith('../suite48/') else root
        target=(base/u.removeprefix('../suite48/')).resolve()
        assert target.is_relative_to(base.resolve())and target.is_file(),u
        return target
    for u in re.findall(r'(?:src|href)="([^"]+)"',body):
        resolve_link(u)
    for row in pages:
        assert sha(resolve_link(row['旁证']))==row['SHA-256']
    return stats,points['summary']
def main():
    assert __debug__, '请移除 -O 参数'
    p=argparse.ArgumentParser()
    p.add_argument('--project',type=Path)
    p.add_argument('--prior',type=Path);p.add_argument('--science',type=Path)
    o=p.parse_args()
    root=Path(__file__).resolve().parent;sc=o.science or root.parent/'science48';prior=o.prior or root.parent/'suite48'
    checksums=hashes(root);commands=checks(root,sc,o.project)
    metrics,controls=gui(root,prior,sc)
    rows,exports,teaching=archive(root,prior,sc,o.project)
    assert sheet(root/'teaching.csv')==normalized(rows)
    assert sheet(root/'exported.csv')==normalized(exports)
    assert read(root/'teaching.json')==teaching
    for k,v in read(root/'relative.json')['logs'].items():assert checksums[k]==v['relative']
    web,selected,delta=compare_exports(root,prior)
    assert sheet(root/'html.csv')==normalized(web)
    assert sheet(root/'selected.csv')==normalized(selected)
    assert read(root/'delivery.json')==delta
    historical,grouped,sources=compare_history(root,prior,sc)
    assert read(root/'groups.json')==grouped and normalized(historical)==sheet(root/'groups.csv')
    if o.project:
        for key,h in sources.items():assert sha(o.project/key)==h,key
    print('旧项目分类',grouped['counts'],'同字节网页',delta['sameHTML'],'重导选步',delta['exportedPairs'])
    print('课堂入口及导出',teaching['samples'],'条。原件比对',teaching['unchanged'],'/',teaching['files'])
    print('归档',len(checksums),'文件。发行内容 17215 项，逐项同版 17212 项。')
    print('两轮各 106 项提示、34 项主动检索、三项课件和四张教材图。安装员 61 条出页顺序一致。')
    print('实测组',commands,'原页点击',metrics['buttons'],'页码绘制',controls)
if __name__=='__main__':main()
