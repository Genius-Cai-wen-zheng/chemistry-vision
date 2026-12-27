from structure import *
import fitz, pathlib,collections,unicodedata
from pathlib import Path
out={}
fonts=collections.Counter()
for i,b in enumerate(books):
 d=fitz.open('books/'+b['asset'])
 for j,page in enumerate(d):
  figures={}
  blocks=page.get_text('dict',flags=0)['blocks']
  flat=[l for block in blocks for l in block.get('lines',[])]
  for block in blocks:
   lines=block.get('lines',[])
   for ii,line in enumerate(lines):
    t=''.join(s['text'] for s in line['spans']).strip().replace('\u3000',' ')
    m=re.match(r'^(图|表|实验)\s*([1-3]\s*[-—·－﹣]\s*[\dPp微项目]+\s*[-—·－﹣]\s*\d+)(.*)',t)
    if not m:continue
    name=m[1]+re.sub('[-—·－﹣]','-',re.sub(r'\s','',m[2]))
    u=m[3].strip()
    f=line['spans'][0]
    sz=round(f['size'],1)
    fonts[(i,sz,f['color'])]+=1
    # Full paragraphs and larger running headers are not treated as captions.
    if sz>10 and (m[1]!="表" or u.startswith(("中，","列出","给出"))):continue
    x,y,w,h=line['bbox']
    if sz<=10:
     for rep in range(3):
      valid=[]
      for other in flat:
       sp=other['spans'][0]; a=other['bbox']
       if abs(sp['size']-f['size'])>.12 or sp['color']!=f['color'] or abs(a[0]-x)>92 or not 10<a[1]-y<16 or a[0]>w:continue
       add=''.join(s['text'] for s in other['spans']).strip()
       if re.match('^([图表]|实验)[ 　]?[1-3]',add):continue
       valid.append((abs(a[0]-x),a[1],add))
      if not valid:break
      _,y,more=min(valid)
      u+=more
    u=re.sub(r'\s+',' ',u)
    figures[name]=[name,u,round(line['bbox'][0]/page.rect.width,3),round(line['bbox'][1]/page.rect.height,3)]
  if figures:out[f'{i+1}/{j+1}']=list(figures.values())
Path('tools/caption_base.json').write_text(json.dumps(out,ensure_ascii=False,separators=(',',':')))
print(fonts.most_common(40))
print(len(out),sum(map(len,out.values())))
Path('work/captions.txt').write_text('\n'.join(k+' '+x[0]+' '+x[1] for k,a in out.items() for x in a))

