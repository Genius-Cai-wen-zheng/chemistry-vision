from structure import *
for i,b in enumerate(books):
 b['last']=[143,136,153,135,164][i]
for i,arr in enumerate(texts):
 for j,t in enumerate(arr):arr[j]=re.sub('●变[^\\n]{0,60}等\\n','',t.replace('\ufeff','').replace('\x00','')).strip()
json.dump(dict(books=[{k:b[k] for k in ['title','short','name2','pages','offset','last','asset','sha256','page']} for b in books],lessons=lessons,chapters=chapters,texts=texts),open('src/books.json','w'),ensure_ascii=False)
