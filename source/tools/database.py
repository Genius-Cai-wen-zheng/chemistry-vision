"""Portable, queryable SQLite projection of the versioned JSON catalog (no user data)."""
from pathlib import Path
import json,sqlite3,os,sys,unicodedata,re,hashlib
from collections import Counter
D=Path('dist/data')
target=D/'chemistry.sqlite'
read=lambda p:json.loads(p.read_text('utf-8'))
pack=lambda v:json.dumps(v,ensure_ascii=False,separators=(',',':'))
fold=lambda t:re.sub(r'[\s\u200b\ufeff]+','',unicodedata.normalize('NFKC',t)).replace('−','-')
def hashfile(path):
 with path.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def make():
 doc=read(D/'library.json');geo=read(D/'models.json')
 tmp=target.with_suffix('.tmp')
 tmp.unlink(missing_ok=True)
 db=sqlite3.connect(tmp)
 db.executescript("""
 PRAGMA page_size=4096;
 PRAGMA foreign_keys=ON;
 PRAGMA user_version=1;
 CREATE TABLE metadata(k TEXT PRIMARY KEY,v TEXT NOT NULL);
 CREATE TABLE books(book INTEGER PRIMARY KEY,title TEXT,short TEXT,pages INTEGER,printed_offset INTEGER,printed_last INTEGER,periodic_pdf INTEGER,file TEXT,sha256 TEXT,public_catalog TEXT);
 CREATE TABLE chapters(id INTEGER PRIMARY KEY,book INTEGER REFERENCES books,ordinal INTEGER,title TEXT,UNIQUE(book,ordinal));
 CREATE TABLE lessons(id TEXT PRIMARY KEY,chapter INTEGER REFERENCES chapters,book INTEGER REFERENCES books,section TEXT,title TEXT,start_page INTEGER,end_page INTEGER,topic TEXT,question TEXT,terms TEXT,pitfall TEXT,takeaway TEXT,board TEXT);
 CREATE TABLE pages(source TEXT PRIMARY KEY,book INTEGER REFERENCES books,pdf INTEGER,paper INTEGER,lesson TEXT REFERENCES lessons,location TEXT,title TEXT,body TEXT,keywords TEXT,folded TEXT,UNIQUE(book,pdf),UNIQUE(book,paper));
 CREATE TABLE annotations(source TEXT PRIMARY KEY REFERENCES pages,tags TEXT,brief TEXT,caution TEXT,authority TEXT,also TEXT,links TEXT);
 CREATE TABLE lesson_steps(lesson TEXT REFERENCES lessons,seq INTEGER,source TEXT REFERENCES pages,title TEXT,point TEXT,task TEXT,note TEXT,evidence TEXT,PRIMARY KEY(lesson,seq));
 CREATE TABLE topics(lesson TEXT REFERENCES lessons,seq INTEGER,source TEXT REFERENCES pages,title TEXT,coverage TEXT,hint TEXT,PRIMARY KEY(lesson,seq));
 CREATE TABLE relations(origin TEXT REFERENCES lessons,destination TEXT REFERENCES lessons,relation TEXT,note TEXT,PRIMARY KEY(origin,destination,relation));
 CREATE TABLE figures(code TEXT PRIMARY KEY,source TEXT REFERENCES pages,category TEXT,name TEXT,caption TEXT,keywords TEXT,crop_x INTEGER,crop_y INTEGER,crop_w INTEGER,crop_h INTEGER,preview TEXT,rotation INTEGER);
 CREATE TABLE table_data(figure TEXT PRIMARY KEY REFERENCES figures,mode TEXT,notes TEXT,headings TEXT,rows_json TEXT);
 CREATE TABLE cells(figure TEXT REFERENCES table_data,row_no INTEGER,column_no INTEGER,heading TEXT,value TEXT,PRIMARY KEY(figure,row_no,column_no));
 CREATE TABLE visuals(id TEXT PRIMARY KEY,kind TEXT,category TEXT,name TEXT,source TEXT REFERENCES pages,keywords TEXT,question TEXT,tip TEXT,guide TEXT,origin TEXT,formats TEXT,frame_count INTEGER,asset_key TEXT UNIQUE,preview TEXT,viewer TEXT);
 CREATE TABLE reactions(visual TEXT PRIMARY KEY REFERENCES visuals,category TEXT,kind TEXT,equation TEXT,conditions TEXT,sources TEXT);
 CREATE TABLE reaction_species(visual TEXT REFERENCES reactions,side TEXT CHECK(side IN ('reactant','product')),seq INTEGER,name TEXT,label TEXT,coefficient TEXT,formula TEXT,symbol TEXT,model TEXT REFERENCES visuals,PRIMARY KEY(visual,side,seq));
 CREATE TABLE visual_sources(visual TEXT REFERENCES visuals,source TEXT REFERENCES pages,primary_ref INTEGER,PRIMARY KEY(visual,source));
 CREATE TABLE visual_lessons(visual TEXT REFERENCES visuals,lesson TEXT REFERENCES lessons,PRIMARY KEY(visual,lesson));
 CREATE TABLE related_models(visual TEXT REFERENCES visuals,position INTEGER,model TEXT REFERENCES models,context TEXT NOT NULL,PRIMARY KEY(visual,position),UNIQUE(visual,model));
 CREATE TABLE visual_parts(visual TEXT REFERENCES visuals,position INTEGER,component TEXT REFERENCES visuals,PRIMARY KEY(visual,position));
 CREATE TABLE lesson_visuals(lesson TEXT REFERENCES lessons,step INTEGER,visual TEXT REFERENCES visuals,PRIMARY KEY(lesson,step,visual));
 CREATE TABLE topic_visuals(lesson TEXT,seq INTEGER,visual TEXT REFERENCES visuals,PRIMARY KEY(lesson,seq,visual),FOREIGN KEY(lesson,seq) REFERENCES topics);
 CREATE TABLE states(visual TEXT REFERENCES visuals,seq INTEGER,name TEXT,parameters TEXT,observations TEXT,explanation TEXT,caption TEXT,preview TEXT,svg TEXT,source TEXT NOT NULL REFERENCES pages,question TEXT,PRIMARY KEY(visual,seq));
 CREATE TABLE models(visual TEXT PRIMARY KEY REFERENCES visuals,name TEXT,formula TEXT,shape TEXT,source TEXT,url TEXT,inchikey TEXT,smiles TEXT,guide TEXT,geometry TEXT);
 CREATE TABLE atoms(visual TEXT REFERENCES models,idx INTEGER,symbol TEXT,x_A REAL,y_A REAL,z_A REAL,PRIMARY KEY(visual,idx));
 CREATE TABLE bonds(visual TEXT,atom1 INTEGER,atom2 INTEGER,bond_label TEXT,pm REAL,PRIMARY KEY(visual,atom1,atom2),FOREIGN KEY(visual,atom1) REFERENCES atoms,FOREIGN KEY(visual,atom2) REFERENCES atoms);
 CREATE TABLE angles(visual TEXT,atom1 INTEGER,vertex INTEGER,atom3 INTEGER,degrees REAL,PRIMARY KEY(visual,atom1,vertex,atom3),FOREIGN KEY(visual,atom1) REFERENCES atoms,FOREIGN KEY(visual,vertex) REFERENCES atoms,FOREIGN KEY(visual,atom3) REFERENCES atoms);
 CREATE TABLE vocabulary(group_id INTEGER,form TEXT,PRIMARY KEY(group_id,form));
 CREATE TABLE paths(id INTEGER PRIMARY KEY,theme TEXT,title TEXT,question TEXT,summary TEXT);
 CREATE TABLE path_steps(path INTEGER REFERENCES paths,seq INTEGER,lesson TEXT REFERENCES lessons,visual TEXT REFERENCES visuals,PRIMARY KEY(path,seq));
 CREATE VIRTUAL TABLE fulltext USING fts5(kind UNINDEXED,ref UNINDEXED,heading,body,tokenize='trigram case_sensitive 1');
 CREATE VIEW source_credits AS SELECT p.source,b.title AS book,p.paper,p.pdf,p.location,b.file AS pdf_file,b.public_catalog,a.caution,a.authority,a.also FROM pages p JOIN books b ON p.book=b.book LEFT JOIN annotations a USING(source);
 CREATE VIEW topic_guide AS SELECT t.lesson,t.seq,t.source,t.title,t.coverage,t.hint,v.id AS visual,v.name,v.formats FROM topics t LEFT JOIN topic_visuals m USING(lesson,seq) LEFT JOIN visuals v ON m.visual=v.id;
 CREATE VIEW media_files AS SELECT id,name,preview,CASE WHEN instr(formats,'"glb"')>0 AND kind<>'compare' THEN 'data/media/'||asset_key||'.glb' END AS glb,CASE WHEN instr(formats,'"svg"')>0 THEN 'data/media/'||asset_key||'.svg' END AS svg,CASE WHEN instr(formats,'"mp4"')>0 THEN 'data/media/'||asset_key||'.mp4' END AS mp4,viewer FROM visuals;
 """)
 def row(table,*values):
  db.execute('INSERT INTO '+table+' VALUES ('+','.join('?'for x in values)+')',values)
 def fts(table,key,head,*parts):
  row('fulltext',table,key,fold(head),fold('|'.join(x or ''for x in parts)))
 for k,v in [('schema','chemistry-vision/1'),('library_sha256',hashfile(D/'library.json')),('models_sha256',hashfile(D/'models.json')),('license','仅用于获授权的教学备课。原教材、个人材料与演示应分别说明来源。'),('units','atoms 为分子笛卡尔坐标 Å，bonds 为 pm，angles 为度。晶体与轨道使用 models.geometry 内说明。'),('citation','纸书页为 paper，PDF 页为 pdf，均从 1 起。先查 source_credits 核对版本、条件与编校提示。')]:row('metadata',k,v)
 for i,b in enumerate(doc['books'],1):row('books',i,b['title'],b['short'],b['pages'],b['offset'],b['last'],b['periodic'],'books/'+b['asset'],b['sha256'],b['page'])
 chs=set()
 for l in doc['lessons']:
  c=l['cid']+1
  if c not in chs:row('chapters',c,l['book'],l['ch'],l['chapter']);chs.add(c)
  row('lessons',l['id'],c,l['book'],l['sec'],l['title'],l['start'],l['end'],l['topic'],l['question'],pack(l['terms']),l['pitfall'],l['takeaway'],l['board'])
  fts('lesson',l['id'],l['title'],l['topic'],l['question'],' '.join(l['terms']),l['takeaway'])
 for p in doc['pages']:
  s=p['id']
  row('pages',s,p['book'],p['pdf'],p['paper']or None,p['lesson']or None,p['location'],p['title'],p['text'],pack(p['topics']),fold(p['text']))
  a=p.get('support',{})
  fts('page',s,p['title'],p['text'],' '.join(p['topics']),a.get('tags',''))
  if a:row('annotations',s,a.get('tags'),a.get('brief'),a.get('caution'),a.get('authority'),a.get('also'),pack(a.get('connect',[])))
  for j,f in enumerate(p['figures'],1):
   code=f['code']
   prev=f"previews/{p['book']}_{p['pdf']}_{j}.webp"
   row('figures',code,s,f['kind'],f['name'],f['caption'],f.get('keywords',''),*f['crop'],prev,90 if p['pdf']==doc['books'][p['book']-1]['periodic'] else 0)
   t=doc['tables'].get(code)
   fts('figure',code,f['caption'],f['name'],f.get('keywords'),pack(t or {}))
   if t:
    row('table_data',code,t['mode'],pack(t['notes']),pack(t['columns']),pack(t['rows']))
    for y,r in enumerate(t['rows'],1):
     for x,item in enumerate(r,1):row('cells',code,y,x,t['columns'][x-1],item)
 for a in doc['assets']:
  i=a['id'];k=a['key'];steps=a.get('stepCount',0)
  row('visuals',i,a['kind'],a['category'],a['name'],a['source'],pack(a['keywords']),a.get('question'),a.get('tip'),a.get('guide'),a.get('origin'),pack(a['formats']),steps,k,'data/media/'+k+'.webp','index.html#'+i)
  fts('visual',i,a['name'],' '.join(a['keywords']),a.get('tip'),a.get('question'))
  for s in dict.fromkeys([a['source']]+a['additional']):row('visual_sources',i,s,int(s==a['source']))
  for l in a['lessons']:row('visual_lessons',i,l)
  if steps:
   frames=read(D/'media'/(k+'.steps.json'))
   assert len(frames)==steps
   for j,t in enumerate(frames,1):
    stem=f'data/media/{k}.s{j:02d}'
    row('states',i,j,t['name'],pack(t.get('parameters',[])),pack(t.get('stats',[])),t.get('explanation'),t.get('caption'),stem+'.webp',stem+'.svg' if 'svg'in a['formats'] else None,t.get('source')or a['source'],t.get('question')or a.get('question'))
    fts('state',i+'@'+str(j),a['name']+' '+t['name'],t.get('question')or a.get('question'),t.get('caption'),t.get('explanation'))
  if i in geo:
   g=geo[i]
   row('models',i,g.get('name',a['name']),g.get('formula'),g.get('shape',g.get('structure')),g.get('source',a.get('origin')),g.get('url'),g.get('InChIKey'),g.get('smiles'),g.get('guide'),pack(g))
   if a['kind']=='mol':
    for j,point in enumerate(g['positions'],1):row('atoms',i,j,*point)
    for bond in g['bonds']:row('bonds',i,*bond)
    for x in g['angles']:row('angles',i,*x)
 for a in doc['assets']:
  for j,model in enumerate(a.get('linkedModels',[]),1):row('related_models',a['id'],j,model,a['modelNote'])
  for j,i in enumerate(a.get('parts',[]),1):row('visual_parts',a['id'],j,i)
  r=a.get('reaction')
  if r:
   row('reactions',a['id'],r['group'],r['type'],r['equation'],r['conditions'],pack(r['sources']))
   for side in ['reactant','product']:
    for j,z in enumerate(r[side+'s'],1):
     row('reaction_species',a['id'],side,j,z['name'],z['label'],z['coefficient'],z.get('formula'),z.get('symbol'),z.get('model'))
 seen=set()
 for l in doc['lessons']:
  i=l['id']
  for j,s in enumerate(l['steps'],1):
   row('lesson_steps',i,j,s['source'],s['title'],s['point'],s['task'],s['note'],s['evidence'])
  for j,t in enumerate(l['topics'],1):
   row('topics',i,j,t['source'],t['text'],t['mode'],t.get('hint'))
   for v in t.get('visuals',[]):row('topic_visuals',i,j,v)
  for m in l['curation']:row('lesson_visuals',i,m['step'],m['visual'])
  for e in l['relation']:
   key=e['from'],e['to'],e['relation']
   if key not in seen:row('relations',*key,e['note']);seen.add(key)
 for i,t in enumerate(doc['threads'],1):
  row('paths',i,t['group'],t['title'],t['question'],t['summary'])
  for j,(lid,aid)in enumerate(zip(t['ids'],t['visuals']),1):row('path_steps',i,j,lid,aid)
 for n,synonyms in enumerate(doc['vocabulary'],1):
  for v in dict.fromkeys(synonyms):row('vocabulary',n,v)
 db.executescript("""
 CREATE INDEX by_page ON figures(source);
 CREATE INDEX by_title ON figures(caption);
 CREATE INDEX by_source ON topics(source);
 CREATE INDEX by_lesson ON visual_lessons(lesson);
 CREATE INDEX by_keyword ON vocabulary(form);
 CREATE INDEX by_species ON reaction_species(name,side);
 CREATE INDEX by_formula ON models(formula);
 CREATE INDEX by_identity ON models(inchikey);
 CREATE INDEX by_label ON visuals(name);
 CREATE INDEX by_section ON pages(lesson);
 INSERT INTO fulltext(fulltext) VALUES ('optimize');
 INSERT INTO fulltext(fulltext) VALUES ('integrity-check');
 """)
 db.commit()
 assert not db.execute('PRAGMA foreign_key_check').fetchall()
 assert db.execute('PRAGMA integrity_check').fetchall()==[('ok',)]
 for table,count in [('pages',778),('chapters',15),('lessons',65),('topics',753),('lesson_steps',195),('models',len(geo)),('table_data',56),('paths',28)]:
  actual=db.execute('SELECT count(*) FROM '+table).fetchone()[0]
  assert actual==count,(table,actual,count)
 assert db.execute("select ref from fulltext where fulltext match '化学平衡' and kind='page'").fetchall()
 db.close()
 os.replace(tmp,target)
 print('SQLite',target.stat().st_size//(1<<20),'MiB')
if __name__=='__main__':make()

