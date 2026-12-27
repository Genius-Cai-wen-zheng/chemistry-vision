from geoms import fetch
from pathlib import Path
import json,re
from lxml import html
items=[]
for l in Path('tools/extra-nist.txt').read_text().splitlines():
 if not l:continue
 s,c,n=l.split()
 if sum((i+1)*int(v) for i,v in enumerate(c[-2::-1]))%10!=int(c[-1]):
  print('CAS check failed',l,flush=True)
  continue
 a=fetch(l)
 if a:
  doc=html.parse('work/research/'+s+'.html')
  name=' '.join(doc.xpath('string(//h1)').split())[:100]
  print(s,name,len(a['atoms']),flush=True)
  a['reported']=name
  items.append(a)
  Path('work/more-geoms.json').write_text(json.dumps(items,ensure_ascii=False))
 else:print('not in library',s,flush=True)
