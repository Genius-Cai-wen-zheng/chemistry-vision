import pymupdf as f, json, hashlib, pathlib
books=[x for x in json.load(open('catalog/archive/2026-12-26.json')) if x['sub']=='化学']
for i,x in enumerate(books,1):
 p=pathlib.Path('books')/x['asset']
 if not p.exists():continue
 print(i,x['title'],p.stat().st_size,hashlib.sha256(p.read_bytes()).hexdigest()==x['sha256'])
 if p.stat().st_size!=x['size']:continue
 d=f.open(p)
 print(len(d),len(d.get_toc()),d.get_toc()[:3])
 t=[a.get_text() for a in d]
 print([len(z) for z in t[:12]],sum(map(len,t)))
 json.dump(t,open(f'work/{i}.json','w'),ensure_ascii=False)
 open(f'work/{i}.txt','w').write('\n'.join(f"\n---PDF {j}---\n{a}" for j,a in enumerate(t,1)))
 for j in range(8):
  d[j].get_pixmap(matrix=f.Matrix(.72,.72)).save(f'work/b{i}_{j+1}.png')
json.dump(books,open('work/books.json','w'),ensure_ascii=False)
