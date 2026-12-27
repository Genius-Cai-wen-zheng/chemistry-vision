from structure import *
from pathlib import Path
import unicodedata,collections,sys
W=Path('work')
def dump(x,path):Path(path).write_text(json.dumps(x,ensure_ascii=False,separators=(',',':')))
def load(p):return json.loads(p.read_text())
def norm(s):return re.sub('[\\s\\ufeff]+','',unicodedata.normalize('NFKC',s)).lower()
cards={};topics={}
for id in ['12','3','45']:
 f=W/f'cards{id}.json';g=W/f'topics{id}.json'
 if f.exists():cards.update({x['id']:x for x in load(f)})
 if g.exists():topics.update(load(g))
if '--dev' in sys.argv:
 for f in (W/'basics').glob('???.json'):
  if f.name.startswith('t'): topics.update(load(f))
  else:cards.setdefault(f.stem,load(f))
for l in lessons:
 k=l['id']
 if k not in cards:
  if '--dev' not in sys.argv:raise Exception(f'{k} missing')
  cards[k]=dict(id=k,topic=l['title'],question=l['title'],terms=[l['title']],steps=[],pitfall='',takeaway='',board='')
 c=cards[k];a=topics.get(k,[])
 if '--dev' not in sys.argv:assert a and len(c['steps'])==3
 for step in c['steps']:
  p=step['page'];s=get(l['book'],p)
  assert l['start']<=p<=l['end'] and norm(step['evidence']) in norm(s),(k,p,step['evidence'])
 for p,s in a:
  assert l['start']<=p<=l['end'],(k,p,s)
 c['topics']=a
# Every original PDF page has a search entry. References use paper numbers with explicit offsets.
for i,b in enumerate(books):
 b['last']=[142,135,153,135,164][i]
 b['periodic']=[149,143,159,141,171][i]
 b['appendix']=[138,131,150,131,161][i]
for i,arr in enumerate(texts):
 for j,t in enumerate(arr):
  arr[j]=re.sub('●变[^\\n]{0,60}等\\n','',t.replace('\ufeff','').replace('\x00','')).strip()
for i,c in enumerate(chapters):
 if i in [0,1,3,4]:c['end']-=1
print('steps',sum(len(d['steps']) for d in cards.values()),'topics',sum(len(d['topics']) for d in cards.values()),'terms',len(set(t for d in cards.values() for t in d['terms'])))
dump(dict(books=[{k:b[k] for k in ['title','short','name2','pages','offset','last','asset','sha256','page','appendix','periodic']} for b in books],lessons=lessons,chapters=chapters,texts=texts),'src/books.json')
dump(cards,'src/cards.json')
