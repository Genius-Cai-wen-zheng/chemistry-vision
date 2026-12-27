"""Release file and chemistry metadata manifest. Run at project root."""
from pathlib import Path
from PIL import Image
import json,hashlib
from collections import Counter
D=Path('work/organic-evidence');D.mkdir(parents=True,exist_ok=True)
M=Path('dist/data/media')
R=json.loads((Path('src/organic-data.json')).read_text())
def sha(v):return hashlib.sha256(v).hexdigest()
def pg(b,p):return f'B{b+1}-P{p}'
files={};union=set();images=Counter();refs=Counter();page_set=set()
lines=['route\tkey\tname\tprimary\tall_pages\tequation\tconditions\tscope']
for i,row in enumerate(R):
 r=f'demos/organic/{i}'
 key=sha(r.encode())[:18];d=row[6]
 expected=tuple(key+'.'+ext for ext in ['webp','thumb.webp','steps.json','s01.webp','s02.webp','s03.webp'])
 for fname in expected:
  p=M/fname;data=p.read_bytes();assert fname not in files
  files[fname]=(sha(data),len(data))
  if fname.endswith('.webp'):
   with Image.open(p)as im:
    assert im.format=='WEBP'
    assert im.size==((548,282)if 'thumb.'in fname else(1763,907)),(fname,im.size)
    images[im.size]+=1
   if fname in expected[3:]:union.add(sha(data))
  else:
   steps=json.loads(data)
   assert len(steps)==3
   for j,z in enumerate(steps):
    assert z['input']==[[0,j]] and d['scope'] in z['explanation']
    assert z['parameters']==[{'label':'观察步骤','value':z['name']}]
   assert steps[0]['caption']==d['prompt'] and row[3] in steps[0]['explanation']
   assert steps[1]['caption']==row[4] and steps[2]['caption']==d['equation']
   assert steps[2]['stats']==[[e,v+' = '+v]for e,v in d['rows']]
 assert files[expected[0]]==files[expected[-1]]
 refs[row[5][0]+1]+=1
 page_set.update(map(tuple,d['refs']))
 lines.append('\t'.join([r,key,row[0],pg(*row[5]),' '.join(pg(*u) for u in d['refs']),d['equation'],row[3],d['scope']]))
assert len(union)==3*len(R)
assert len(files)==6*len(R)
(D/'manifest.tsv').write_text('\n'.join(lines)+'\n')
(D/'media.sha256').write_text(''.join(h+'  '+n+'\n'for n,(h,size)in sorted(files.items())))
print(len(files),'files,',sum(s for h,s in files.values()),'bytes,',len(union),'unique step images',dict(images))
print('Primary route counts',dict(refs),'all distinct cited pages',dict(Counter(b+1 for b,p in page_set)))
print('SHA256 of manifest.tsv',sha((D/'manifest.tsv').read_bytes()),'SHA256 of media.sha256',sha((D/'media.sha256').read_bytes()))
