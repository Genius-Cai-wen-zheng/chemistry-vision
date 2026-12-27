"""Independently cross-check the five source PDFs, playback/export lookup tables,
lesson citations, textbook graphics and model of record. No network or production code imports.
"""
from collections import Counter,defaultdict
from pathlib import Path
import json,sqlite3,re,math,subprocess
from PIL import Image
import pymupdf as fitz
from rdkit.Chem import GetPeriodicTable
from evidence import BASE,SRC,DIST,read,sha,Evidence,cmdline,dump
from checks import require

PAGES=[152,146,161,145,174]
OFFSETS=[6,7,6,6,7]
def compact(t):return ''.join(t.split())
ANCHORS={
'B4-P44':('180','104.5','107.3','键角'),
'B4-P49':('109','28','正四面体'),
'B4-P51':('正六边形','120','107.3','三角锥形'),
'B4-P57':('分子的极性','水分子','极性分子'),
'B4-P101':('氯化钠','氯化铯'),
'B4-P95':('金属镁','晶胞','铜'),
'B4-P98':('Mg','Zn','并非立方体'),
'B4-P106':('干冰','6.06','分子间作用力','立方体'),
'B4-P109':('BaTiO3','压电材料','黑磷','磷烯'),
'B4-P111':('硅晶体','紧邻','单个的分子'),
'B3-P138':('过量Ba(OH)2','AgNO3','过量NaOH','过量盐酸','离子方程式'),
'B5-P117':('官能团','转化'),
'B5-P55':('溴丙烷','水溶液','取代反应'),
'B5-P56':('乙醇溶液','消去反应','丙烯'),
'B3-P14':('原电池','盐桥'),
'B3-P24':('电解','熔融'),
'B3-P78':('基元反应','碰撞'),
'B1-P61':('离子','沉淀')
}

def inspect_elements(db,e):
    elements=read(SRC/'elements.json')
    closed={};pt=GetPeriodicTable()
    e.record('table/size','元素周期表共 118 种元素，符号无重复',len(elements),
             len(elements)==len({x['s']for x in elements})==118)
    for i,x in enumerate(elements,1):
        actual={k:x[k]for k in ('z','s','n','shells','c','p','g')}
        try:
            require(i==x['z'] and x['s']==pt.GetElementSymbol(i),'原子序数或元素符号错误')
            require(len(x['shells'])==x['p'] and sum(x['shells'])==i,'各层电子数与核电荷不一致')
            cfg=x['c']
            noble=re.match(r'^\[(\w+)\]',cfg)
            base=closed[noble.group(1)] if noble else {}
            if noble:cfg=cfg[noble.end():]
            slots=dict(base)
            for token in re.finditer(r'([1-7])([spdf])(\d+)',cfg):
                n,t,occ=token.groups();n=int(n);occ=int(occ);l='spdf'.index(t)
                require(0<=l<n and 1<=occ<=2*(2*l+1) and (n,l) not in slots,'占据数超出亚层容量')
                slots[n,l]=occ
            shells=[sum(v for (k,_),v in slots.items() if k==n)for n in range(1,x['p']+1)]
            require(shells==x['shells'],'电子排布与分层显示不一致')
            if x['g']==18:closed[x['s']]=slots
            ok=True
        except Exception as err:ok=False;actual['error']=str(err)
        e.record('table/'+x['s'],'RDKit 周期表按核电荷匹配元素符号。展开稀有气体简写后层数、总电子数及亚层上限一致。',actual,ok,
                 steps='打开 #table，选择 '+x['s']+'。对照 src/elements.json 的 z、s、shells、c。')
    e.data['elementCoverage']='仅核对符号、原子序数、电子排布计数和亚层容量。价态实际稳定性、超重元素理论预测、各种定义下的半径与能量表值另需资料核对。'

def run(o):
    base=DIST/'data';books=sorted((BASE/'books').glob('*-Chemistry-*.pdf'));data=read(base/'library.json')
    models=read(base/'models.json');e=Evidence('books',o.out,[*books,base/'library.json',base/'models.json',base/'chemistry.sqlite',SRC/'elements.json'])
    e.data['scope']='纸书页与 PDF 页双向定位，课时全部证据短句逐条查原书，核对图框边界及本地资源、SQLite 展示字段与 JSON。全文释义、图片裁剪取舍及所有交互组合没有逐项人工审定。'
    db=sqlite3.connect((base/'chemistry.sqlite').as_uri()+'?mode=ro',uri=True)
    md=dict(db.execute('select * from metadata'))
    e.record('data/chemistry.sqlite','数据库结构完整，外键无错误，版本指纹与本次导出 JSON 相同。',md,
       md['library_sha256']==sha(base/'library.json') and md['models_sha256']==sha(base/'models.json')
       and db.execute('pragma quick_check').fetchone()==('ok',) and not db.execute('pragma foreign_key_check').fetchall())
    def mapping(query):return {k:t for k,*t in db.execute(query)}
    def group(query):
        d=defaultdict(list)
        for k,*t in db.execute(query):d[k].append(t)
        return d
    refs=group('select * from visual_sources')
    cross=group('select * from visual_lessons')
    parts=group('select * from visual_parts order by visual,position')
    figures=mapping('select * from figures')
    pages=mapping('select * from pages')
    lesson_steps=group('select * from lesson_steps order by lesson,seq')
    topics=group('select * from topics order by lesson,seq')
    curation=group('select * from lesson_visuals')
    assets=mapping('select * from visuals')
    geo=mapping('select * from models')
    atoms=group('select * from atoms order by visual,idx')
    bonds=group('select * from bonds')
    angles=group('select * from angles')
    reactions=mapping('select * from reactions')
    species=group('select * from reaction_species')
    tables=mapping('select * from table_data')
    cells=group('select * from cells order by figure,row_no,column_no')
    pg={x['id']:x for x in data['pages']};lessons={x['id']:x for x in data['lessons']}
    actual={x['id']:x for x in data['assets']};docs={}
    e.data['inventory']=dict(books=len(books),pages=len(pg),anchors=len(ANCHORS),lessons=len(lessons),assets=len(actual),
        kinds=dict(Counter(x['kind']for x in actual.values())),figures=len(figures),tables=len(tables),
        cells=sum(map(len,cells.values())),modelRows=len(geo),atomRows=sum(map(len,atoms.values())),
        bondRows=sum(map(len,bonds.values())),angleRows=sum(map(len,angles.values())),
        citations=sum(map(len,lesson_steps.values())),topics=sum(map(len,topics.values())),
        curationLinks=sum(map(len,curation.values())),reactionRows=len(reactions),speciesRows=sum(map(len,species.values())))
    e.record('library/distinct','五册 778 页、65 课时，逐件查询表中无多余或缺失资源。',e.data['inventory'],
       len(books)==len(data['books'])==5 and len(pg)==len(data['pages'])==sum(PAGES) and set(pg)==set(pages)
       and len(lessons)==65 and set(lessons)==set(lesson_steps) and set(assets)==set(actual) and len(assets)==len(data['assets'])
       and set(geo)==set(models) and set(tables)==set(data['tables']) and set(figures)=={f['code']for p in pg.values()for f in p['figures']})
    for i,b in enumerate(data['books'],1):
        original=BASE/'books'/b['asset'];deployed=DIST/'books'/b['asset']
        doc=fitz.open(original);docs[i]=doc
        record=dict(file=original.name,sha256=sha(original),deployed=sha(deployed) if deployed.is_file()else None,pages=doc.page_count,offset=b['offset'])
        e.record(b['asset'],'原件与本地交付件同一版本，页数和纸书页偏移正确。',record,record['sha256']==record['deployed']==b['sha256']
                 and b['pages']==doc.page_count==PAGES[i-1] and b['offset']==OFFSETS[i-1])
    for key,p in pg.items():
        d=dict(book=p['book'],pdf=p['pdf'],paper=p['paper'],title=p['title'],nFigures=len(p['figures']),lesson=p['lesson'])
        try:
            b,pdf,paper=p['book'],p['pdf'],p['paper']
            require(key=='B'+str(b)+('-P'+str(paper)if paper else '-D'+str(pdf)) and 1<=pdf<=PAGES[b-1],'双页码或卷号错误')
            require(not paper or pdf-paper==OFFSETS[b-1],'纸书页与 PDF 偏移不符')
            require(pages[key][:7]==[b,pdf,paper or None,p['lesson']or None,p['location'],p['title'],p['text']],'数据库与目录文字或页次不同')
            if p['lesson']:require(lessons[p['lesson']]['start']<=paper<=lessons[p['lesson']]['end'],'课时范围错误')
            filename=DIST/'pages'/str(b)/(str(pdf)+'.webp')
            with Image.open(filename)as im:d['size']=list(im.size);require(min(im.size)>500 and im.format=='WEBP','整页文件规格异常')
            for f in p['figures']:
                code=f['code'];row=figures[code];x,y,w,h=f['crop']
                require(f['source']==key==row[0] and row[2:4]==[f['name'],f['caption']] and row[5:9]==[x,y,w,h],code+' 图框或图题不一致')
                require(x>=0 and y>=0 and w>0 and h>0 and x+w<=1000 and y+h<=1000,code+' 图框越界')
                with Image.open(DIST/row[9]) as im:require(min(im.size)>0 and im.format=='WEBP',code+' 缩略图错误')
            ok=True
        except Exception as err:d['error']=str(err);ok=False
        e.record(key,'原书页码、课时、正文索引与图表位置一致，图框在本页内，页面及预览文件可读。',d,ok,
                 steps=f'查 data/library.json 的 pages[id={key}] 及 data/chemistry.sqlite 的 pages、figures，打开书页核对。')
        if key in ANCHORS:
            text=compact(docs[b][pdf-1].get_text())
            missing=[t for t in ANCHORS[key] if t not in text]
            evidence=None
            if o.render:
                where=e.out/'pages'/key;where.parent.mkdir(exist_ok=True)
                subprocess.run(['pdftoppm','-f',str(pdf),'-l',str(pdf),'-scale-to','1050','-singlefile','-png',str(books[b-1]),str(where)],check=True)
                evidence='pages/'+key+'.png'
            e.record('text/'+key,'高风险教材表述在原件可定位。',dict(terms=ANCHORS[key],missing=missing,pdf=pdf),
                     not missing,steps=f'打开 {books[b-1].name} 第 {pdf} 页。',evidence=evidence)
    for key,l in lessons.items():
        d=dict(name=l['title'],book=l['book'],paper=[l['start'],l['end']],chapter=l['chapter'],steps=[],topics=len(l['topics']),curation=l['curation'])
        try:
            require(l['board'] and l['pitfall'] and len(l['steps'])==len(lesson_steps[key])==3,'板书、易错点或教学步骤缺失')
            for i,t in enumerate(l['steps'],1):
                loc=t['source'];p=pg[loc]
                hits=compact(t['evidence']) in compact(docs[l['book']][p['pdf']-1].get_text())
                d['steps'].append(dict(seq=i,source=loc,pdf=p['pdf'],text=t['evidence'],matched=hits))
                require(t['evidence'] and hits and p['paper']==t['page'] and l['start']<=t['page']<=l['end'] and p['book']==l['book'],'教材短句不存在或超出本课时')
                require(lesson_steps[key][i-1]==[i]+[t[k]for k in ('source','title','point','task','note','evidence')],'步骤内容与 SQLite 不一致')
            require(sorted(curation[key])==sorted([x['step'],x['visual']]for x in l['curation']) and all(1<=row['step']<=3 and row['visual']in actual for row in l['curation']),'课时素材或顺序错误')
            require(len(topics[key])==len(l['topics']),'专题数量不符')
            for i,t in enumerate(l['topics'],1):
                require(t['source']in pg and all(k in actual for k in t['visuals']),'专题资源引用错误')
                require(topics[key][i-1]==[i,t['source'],t['text'],t['mode'],t.get('hint','')],'专题条目不同')
            ok=True
        except Exception as err:d['error']=str(err);ok=False
        e.record('lesson/'+key,'本课三个教学步骤的证据短句均可回查相应 PDF 页。备课素材与专题引用存在。',d,ok,
                 steps='打开 #prep/'+key+'，按步骤中的纸书页核对原文。')
    for code,row in data['tables'].items():
        actualcells=[[i,j,row['columns'][j-1],v]for i,values in enumerate(row['rows'],1)for j,v in enumerate(values,1)]
        mode,notes,headings,rows=tables[code];v=mode==row['mode'] and json.loads(notes)==row['notes'] and json.loads(headings)==row['columns'] and json.loads(rows)==row['rows']and actualcells==cells[code] and code in figures
        e.record('table-data/'+code,'结构化行、列、单位、脚注和单元格与本地查询内容一致。',dict(mode=mode,rows=len(row['rows']),cells=len(actualcells)),v)
    for k,a in actual.items():
        refs_expected=[a['source'],*a.get('additional',[])]
        d=dict(name=a['name'],type=a['kind'],asset_key=a['key'],source=refs_expected,lessons=a['lessons'],origin=a.get('origin',''),
               context=a.get('guide') or a['tip'],formats=a['formats'])
        try:
            require(a['source']==f"B{a['ref'][0]+1}-P{a['ref'][1]}" and all(v in pg for v in refs_expected),'教材定位不一致')
            require(sorted(refs[k])==sorted([v,int(i==0)]for i,v in enumerate(refs_expected)),'数据库教材指向不同')
            require(all(x in lessons for x in a['lessons']) and sorted(t[0]for t in cross[k])==sorted(a['lessons']),'课时指向不同')
            raw=assets[k]
            require(raw[:4]==[a[t]for t in ('kind','category','name','source')] and json.loads(raw[4])==a['keywords'],'数据库类型、名称、来源或检索词不一致')
            require([v or ''for v in raw[5:9]]==[a.get(t)or ''for t in ('question','tip','guide','origin')],'教材提示或适用范围不一致')
            require(json.loads(raw[9])==a['formats'] and raw[10:]==[a.get('stepCount',0),a['key'],'data/media/'+a['key']+'.webp','index.html#'+k],'导出格式、帧数、预览或播放路由不符 '+str(raw[9:]))
            if a['kind']=='compare':
                require([m for _,m in parts[k]]==['lab/mol/'+x for x in k.split('/')[2:]],'对比模型顺序错误')
            if k in models:
                m=models[k];d['sourceURL']=m.get('url','');d['units']=m.get('conventions')or m.get('unit')or m.get('meaning')
                require(json.loads(geo[k][-1])==m,'模型 JSON 与 SQLite 结构载荷不同')
                if k.startswith('lab/mol/'):
                    require(geo[k][:-1]==[m.get(t) or None for t in ('name','formula','shape','source','url','InChIKey','smiles','guide')],'分子名称、式子或来源不符')
                    require(atoms[k]==[[i,*r]for i,r in enumerate(m['positions'],1)],'原子或坐标不符')
                    require(sorted(bonds[k])==sorted([i,j,str(label),pm]for i,j,label,pm in m['bonds']),'键连接、级别或长度不符')
                    require(sorted(angles[k])==sorted(m['angles']),'键角不符')
                    d['nAtoms']=len(atoms[k]);d['nBonds']=len(bonds[k]);d['nAngles']=len(angles[k])
            if k in reactions:
                r=a['reaction'];d['equation']=r['equation'];d['conditions']=r['conditions']
                require(reactions[k][:4]==[r[t]for t in ('group','type','equation','conditions')] and json.loads(reactions[k][4])==r['sources'],'方程式、条件或出处不符')
                listed=[[side,i,*[s.get(t)for t in ('name','label','coefficient','formula','symbol','model')]] for side in ('reactant','product') for i,s in enumerate(r[side+'s'],1)]
                require(sorted(species[k])==sorted(listed),'物质、模型或系数不符')
            ok=True
        except Exception as err:d['error']=str(err);ok=False
        e.record(k,'来源与本地资源可追溯，数据库和导出目录一致。分子附原子、键、角，反应附物种及条件。',d,ok,
             steps='在 data/library.json 中找 id='+k+'，对照 data/chemistry.sqlite 对应条目及列出的教材页。')
    inspect_elements(db,e)
    for doc in docs.values():doc.close()
    db.close();e.save()
if __name__=='__main__':
    p=cmdline();p.add_argument('--render',action='store_true',help='另存抽查教材原件的本地核对图，仅限授权用途。');run(p.parse_args())
