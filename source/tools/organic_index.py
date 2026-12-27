"""Read-only integrity check after the parent has synchronized the build."""
from pathlib import Path
from collections import Counter
import hashlib,json,sqlite3
D=Path('work/organic-evidence');D.mkdir(parents=True,exist_ok=True)
P=Path('dist/data')
R=json.loads((Path('src/organic-data.json')).read_text())
f=json.loads((P/'library.json').read_text())
A={a['id']:a for a in f['assets']}
assert len([k for k in A if k.startswith('demos/organic/')])==len(R)
db=sqlite3.connect('file:dist/data/chemistry.sqlite?mode=ro&immutable=1',uri=True)
db.row_factory=sqlite3.Row
db.execute('PRAGMA query_only=ON')
def lines(table,uid):
 return list(db.execute("SELECT * FROM "+table+" WHERE "+ ('id' if table=='visuals' else 'visual')+"=?",(uid,)))
counts=Counter()
for i,row in enumerate(R):
 d=row[6];id=f'demos/organic/{i}';a=A[id];r=a['reaction'];key=hashlib.sha256(id.encode()).hexdigest()[:18]
 assert key==a['key'] and a['name']==row[0] and a['stepCount']==3
 assert {'html','steps','png'}.issubset(a['formats']) and a['question']==d['prompt'] and a['guide']==d['limit']
 assert a['origin']==d['scope']
 v,=lines('visuals',id);rx,=lines('reactions',id)
 assert v['name']==row[0] and v['source']==a['source'] and v['asset_key']==key and v['frame_count']==3
 assert v['origin']==a['origin'] and v['tip']==a['tip'] and v['guide']==a['guide'] and v['question']==a['question']
 assert d['equation']==rx['equation']==r['equation'] and row[3]==rx['conditions']==r['conditions']
 assert row[2]==rx['kind']==r['type'] and d['section']==rx['category']==r['group']
 assert [f'B{b+1}-P{p}'for b,p in d['refs']]==json.loads(rx['sources'])==r['sources']
 assert set(r['sources'])<={v['source']for v in lines('visual_sources',id)}
 assert set(d['related'])<={v['lesson']for v in lines('visual_lessons',id)}
 counts['routes']+=1
 for side,terms in [('reactant',d['species'][:d['cut']]),('product',d['species'][d['cut']:])]:
  sql=sorted([v for v in lines('reaction_species',id)if v['side']==side],key=lambda u:u['seq'])
  for n,(t,q,j) in enumerate(zip(terms,sql,r[side+'s'],strict=True),1):
   assert n==q['seq']
   assert t.get('phase')==q['symbol']==j.get('symbol'),(i,t['name'])
   for k,v in [('name',t['name']),('label',t['label']),('formula',t['formula']),('coefficient',t['coeff'])]:assert v==q[k]==j[k],(i,k,v,q[k],j[k])
   model='lab/mol/'+t['id'] if t.get('id') else None
   assert model==(q['model']or None)==(j.get('model') or None),(id,t['name'],model,j)
   if model:assert model in A
   counts['species']+=1
 states=sorted(lines('states',id),key=lambda x:x['seq'])
 meta=json.loads((P/'media'/(key+'.steps.json')).read_text())
 for n,(s,t) in enumerate(zip(states,meta,strict=True),1):
  assert s['seq']==n and s['preview']==f'data/media/{key}.s{n:02}.webp'
  assert all(s[k]==t[k] for k in ('name','caption','explanation'))
  assert json.loads(s['parameters'])==t['parameters'] and json.loads(s['observations'])==t['stats']
  counts['states']+=1
for tab in ('topic_visuals','lesson_visuals'):
 print(tab,tuple(db.execute("SELECT COUNT(*),COUNT(DISTINCT visual),COUNT(DISTINCT lesson) FROM "+tab+" WHERE visual LIKE 'demos/organic/%'").fetchone()))
print('Read-only comparison with dist/data/library.json and chemistry.sqlite',dict(counts))
for fn in ('library.json','chemistry.sqlite'):print(fn,hashlib.sha256((P/fn).read_bytes()).hexdigest())
