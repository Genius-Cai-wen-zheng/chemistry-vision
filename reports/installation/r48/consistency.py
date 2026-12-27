"""Read-only comparison of installed binaries, resources, relational data, and primary sources."""
import sqlite3,unicodedata
from contextlib import closing
import fitz
from inspect_upgrade import *
def normalize(value):
    return ''.join(unicodedata.normalize('NFKC',value).replace('\ufeff','').split())

PROOFS={
    'B2-P14':(2,14,'在元素周期表中，横行称为周期','横行称周期，纵列称族。图示含元素名称、符号、原子序数和相对原子质量。'),
    'B3-P120':(3,120,'几种难溶电解质的Ksp','表 3-3-1 首行列出氯化银在 18 至 25 摄氏度范围内的溶度积，支持沉淀溶解平衡判据。'),
    'B3-P84':(3,84,'反应的限度和反应速率两个方面','工业合成氨同时考虑限度和速率。'),
    'B3-P85':(3,85,'平衡混合物中氨的含量与温度、压强的关系','图 2-4-2 比较温度与压强对平衡氨含量的影响，另列催化剂对速率的影响。'),
    'B3-P87':(3,87,'合成氨生产的适宜条件','权衡转化率与反应速率所需条件。'),
    'B3-P88':(3,88,'合成氨工业生产流程示意图','工业投料与催化剂、温度和压强的选择。'),
    'B4-P16':(4,16,'核外电子排布与周期的划分','能级组与周期的对应关系。'),
    'B4-P18':(4,18,'核外电子排布与元素周期表的分区','核外电子排布与元素周期表分区。'),
    'B4-P21':(4,21,'原子半径及其变化规律','原子半径与核外电子排布的周期性。'),
    'B4-P23':(4,23,'元素的电离能及其变化规律','第一电离能定义与变化规律。'),
    'B4-P26':(4,26,'元素的电负性及其变化规律','电负性与原子吸引电子能力。'),
    'B1-P58':(1,58,'NaCl溶液与AgNO3溶液','交流研讨第4组明确列出两种混合溶液。'),
    'B1-P61':(1,61,'再滴加稀硝酸时白色沉淀不溶解','列出氯离子检验与生成氯化银沉淀的离子方程式。'),
    'B3-P14':(3,14,'盐桥中的阴离子','双液铜锌原电池的盐桥迁移和两极反应。'),
    'B3-P24':(3,24,'熔融氯化钠中的','熔融氯化钠的阳极、阴极与总反应。'),
    'B3-P25':(3,25,'阴极发生还原反应，阳极发生氧化反应','首段比较原电池与电解池，说明两极反应和铜锌电池的阴阳极。下方为食盐水电解。')
}
def db_of(app):
    return sqlite3.connect((app/'data/chemistry.sqlite').resolve().as_uri()+'?mode=ro&immutable=1',uri=True)
def signature(db,table):
    assert table.replace('_','').isalnum()
    checks=[]
    for row in db.execute('select * from "'+table+'"'):
        # Multiset comparison retains duplicate rows and ignores physical row ordering.
        encoded=json.dumps(row,ensure_ascii=False,separators=(',',':'),default=lambda v:v.hex()).encode()
        checks.append(hashlib.sha256(encoded).digest())
    return dict(rows=len(checks),sha256=hashlib.sha256(b''.join(sorted(checks))).hexdigest())
def compare(profile,out):
    previous,current,_=setup(profile)
    old=read(previous/'distribution.json');new=read(current/'distribution.json')
    changed={part:sorted(k for k in set(old[part])|set(new[part]) if old[part].get(k)!=new[part].get(k))
             for part in ('files','binaries','payload')}
    assert changed=={'files':['app.css','app.js','data/chemistry.sqlite','data/library.json','data/stage.html','examples/polarity.html','examples/powerpoint.zip','guides/个人资料.md','guides/使用指南.md','skill/references/extension.md','skill/references/pptx.md'],'binaries':[],
                    'payload':['payload/examples-01.zip','payload/guides-01.zip','payload/skill-01.zip','payload/viewer-01.zip','payload/viewer-02.zip']}
    assert len(old['files'])==len(new['files'])==17215
    for app,manifest in [(previous,old),(current,new)]:
        assert sha(app/'chemview')==manifest['binaries'][HOST]
        for rel,value in manifest['files'].items():
            assert (app/rel).resolve().is_relative_to(app) and sha(app/rel)==value,rel
        print('Verified installed files',app.name,len(manifest['files']),flush=True)
    oldlib=read(previous/'data/library.json');newlib=read(current/'data/library.json')
    assert [k for k in oldlib if oldlib[k]!=newlib[k]]==['assets']
    additions=[]
    for a,b in zip(oldlib['assets'],newlib['assets'],strict=True):
        if a==b:continue
        key=a['id']
        assert key in TARGETS and b['source']==TARGETS[key][0] and b['additional']==TARGETS[key][1]
        assert b['additional'][:len(a['additional'])]==a['additional'] and b=={**a,'additional':b['additional']}
        additions.extend((key,page,0) for page in b['additional'][len(a['additional']):])
    assert len(additions)==6 and len({k for k,_,_ in additions})==5
    with closing(db_of(previous)) as db1,closing(db_of(current)) as db2:
        for app,db in [(previous,db1),(current,db2)]:
            assert db.execute('PRAGMA quick_check').fetchall()==[('ok',)]
            assert not db.execute('PRAGMA foreign_key_check').fetchone()
            assert db.execute("SELECT v FROM metadata WHERE k='library_sha256'").fetchone()==(sha(app/'data/library.json'),)
        rows=lambda db: sorted((t,kind) for s,t,kind,*_ in db.execute('pragma table_list')
                if s=='main' and not t.startswith('sqlite') and kind!='shadow')
        tables=rows(db1)
        assert tables==rows(db2)
        diff={};same=[]
        for name,kind in tables:
            a=signature(db1,name);b=signature(db2,name)
            if a!=b: diff[name]={'old':a,'new':b}
            else:same.append(name)
        print('Database delta',list(diff),flush=True)
        assert set(diff)=={'metadata','visual_sources'}
        before=dict(db1.execute('select * from metadata'));after=dict(db2.execute('select * from metadata'))
        assert [k for k in after if before.get(k)!=after[k]]==['library_sha256']
        sources=lambda db:set(db.execute('select visual,source,primary_ref from visual_sources'))
        a=sources(db1);b=sources(db2)
        assert not a-b and b-a==set(additions)
        assert len(b)==2833 and len(a)==2827
        for item in newlib['assets']:
            references=[item['source'],*item.get('additional',[])]
            bound=list(db2.execute('select source,primary_ref from visual_sources where visual=?',(item['id'],)))
            assert set(bound)=={(ref,int(n==0)) for n,ref in enumerate(references)},item['id']
        records=[]
        with interface(profile) as client:
            for key,(book,paper,quote,meaning) in PROOFS.items():
                page=next(x for x in newlib['pages'] if x['id']==key)
                sql=db2.execute('select book,paper,pdf,body from pages where source=?',(key,)).fetchone()
                credit=db2.execute('select paper,pdf,pdf_file from source_credits where source=?',(key,)).fetchone()
                mcp=client.call('read_chemistry_page',source=key,image=True)
                original=next((current/'books').glob(f'*-{book:02}.pdf'))
                pdf=paper+(7 if book==2 else 6)
                assert (book,paper,pdf)==sql[:3]==(page['book'],page['paper'],page['pdf'])==(mcp['book'],mcp['paper'],mcp['pdf'])
                assert credit[:2]==(paper,pdf) and Path(credit[2]).name==original.name
                with fitz.open(original) as doc:actual=doc[pdf-1].get_text()
                found=[normalize(quote) in normalize(txt) for txt in [actual,sql[3],page['text'],mcp['text']]]
                print('Page match',key,found,flush=True)
                assert all(found),key
                if key=='B3-P120':
                    for data in (actual,sql[3],page['text'],mcp['text']):
                        assert 'AgCl(s)Ag+(aq)+Cl-(aq)1.8×10-10mol2·L-2' in normalize(data)
                if key=='B2-P14':
                    for data in (actual,sql[3],page['text'],mcp['text']):
                        assert '横行称为周期(period),纵列称为族(group)' in normalize(data)
                records.append(dict(source=key,book=book,paper=paper,pdf=pdf,quoteSha256=hashlib.sha256(quote.encode()).hexdigest(),
                    pdfTextMatch=True,libraryMatch=True,databaseMatch=True,mcpMatch=True,analysis=meaning,
                    mcpImagePixels=list(client.image_size),originalPdfSha256=sha(original)))
            accepted=[]
            for start in range(0,len(PROOFS),5):
                yes=client.call('check_citations',citations=[dict(source=k,quote=v[2]) for k,v in list(PROOFS.items())[start:start+5]])
                assert yes['ok'],yes
                accepted.extend(yes['checked'])
            assert len(accepted)==len(PROOFS)
            no=client.call('check_citations',citations=[dict(source='B1-P61',quote=PROOFS['B1-P58'][2]),
                    dict(source='B3-P14',quote=PROOFS['B3-P25'][2])])
            assert yes['ok'] and not no['ok'] and all(not v['ok'] for v in no['checked'])
    save(out,dict(old=OLD,new=NEW,changes=changed,installedFilesVerifiedPerBuild=len(new['files']),
        unchangedLogicalTablesAndViews=same,modifiedLogicalTables=diff,metadataOnlyUpdatedKey='library_sha256',
        visualSourcesAdded=[dict(visual=v,source=s,primary=bool(p)) for v,s,p in additions],
        referenceSetsChecked=len(newlib['assets']),sourceChecks=records,correctAccepted=len(accepted),
        incorrectRejected=len(no['checked']),ok=True))
if __name__=='__main__':
    signal.alarm(620)
    compare(*get_options())
