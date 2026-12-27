"""Independent cross-check using *only* the text shown in the UI."""
from collections import Counter
from pathlib import Path
import ast,json,re,math,sys
D=Path('work/organic-routes')
M={m['id']:m for m in json.load(open('src/models.json'))}
R=json.load(open(sys.argv[1] if len(sys.argv)>1 else 'src/organic-data.json'))
B=json.load(open('src/books.json'))['books']
former=ast.literal_eval((D/'organic.original.js').read_text().split('export const routes=')[1].split('export function')[0].strip())
def evaluate(t,n):
 t=t.strip('()').replace('−','-')
 if 'n' not in t:return int(t or 1)
 a,b=t.split('n');return int(a or 1)*n+int(b or 0)
def parse0(text,n):
 text=re.sub('（[^）]*）','',text)
 text=text.replace('环-','').replace('对-','').replace('邻-','').replace('反-','').replace('顺-','')
 charges=re.findall('([²³]?)([⁺⁻])',text)
 charge=sum((1 if b=='⁺' else -1)*({'²':2,'³':3}.get(a,1)) for a,b in charges)
 s=re.sub('[=≡—⁺⁻²³↑↓]','',text).translate(str.maketrans('₀₁₂₃₄₅₆₇₈₉','0123456789'))
 tokens=re.findall('[A-Z][a-z]?|[()ₙ\\[\\]]|[0-9]+',s)
 assert ''.join(tokens)==s,(tokens,s)
 stack=[Counter()]
 for i,tk in enumerate(tokens):
  if tk in '[(':
   stack.append(Counter());continue
  if tk.isdigit() or tk=='ₙ':continue
  c=stack.pop() if tk in '])' else Counter({tk:1})
  m=tokens[i+1] if i+1<len(tokens) else '1'
  v=int(m) if m.isdigit() else (n if m=='ₙ' else 1)
  for a,b in c.items():stack[-1][a]+=b*v
 assert len(stack)==1
 if charges or '⁻' in text:stack[0]['电荷']=charge
 return stack[0]
def side(eq,n):
 out=Counter()
 for k in eq:
  t=parse0(k['label'],n)
  if 'id' in k:
   model=M[k['id']]
   assert Counter(x[0] for x in model['atoms'])==t,(k,t,model['formula'])
   assert all(math.isfinite(x) for atom in model['atoms'] for x in atom[1:])
   assert all(0<=i<len(model['atoms']) for i in k.get('focus',[]))
   assert model.get('source') and model.get('url')
  for el,count in t.items():out[el]+=count*evaluate(k['coeff'],n)
 return out
sigs=set()
refs=set()
def sside(parts):return ' + '.join(('' if t['coeff']=='1' else t['coeff'])+t['label']+t.get('phase','') for t in parts)
for i,r in enumerate(R):
 d=r[6]
 if i<12:
  assert (r[0],r[1],r[5])==(former[i][0],former[i][1],former[i][5]), (i,former[i],r)
 for b,p in d['refs']:
  refs.add((b,p)); assert Path(f'dist/pages/{b+1}/{p+B[b]["offset"]}.webp').is_file(),(b,p)
 lhs=d['species'][:d['cut']];rhs=d['species'][d['cut']:]
 assert sside(lhs)+' '+d['arrow']+' '+sside(rhs)==d['equation']
 sig=(tuple(sorted((t['key'],t['coeff']) for t in lhs)),tuple(sorted((t['key'],t['coeff']) for t in rhs)))
 assert sig not in sigs,(i,sig); sigs.add(sig)
 for n in (2,3,7,100):
  l=side(lhs,n);z=side(rhs,n)
  expect=Counter({k:evaluate(v,n) for k,v in d['rows']})
  assert l==z==expect,(i,r[0],l,z,expect)
print(f'{len(R)} reactions, {len(refs)} cited print pages, {len([t for r in R for t in r[6]["species"]])} terms, no failed atom/charge or source checks at n=2,3,7,100')
print('Original 12 routes retain title, raw reactants/products and anchor.')
print('Molecule links',len({t.get('id') for r in R for t in r[6]['species'] if t.get('id')}),'symbols only',len({t['key'] for r in R for t in r[6]['species'] if not t.get('id')}))
print('Unmapped lessons',[r[0] for r in R if not r[6]['related']])
