from structure import *
from pathlib import Path
import pymupdf as f,hashlib
from PIL import Image,ImageDraw
short=[]
for i,b in enumerate(books):
 p=Path('books')/b['asset']
 assert hashlib.sha256(p.read_bytes()).hexdigest()==b['sha256']
 d=f.open(p)
 assert len(d)==b['pages']
 pages=[]
 for j,pg in enumerate(d):
  t=texts[i][j]; assert t==pg.get_text()
  pix=pg.get_pixmap(matrix=f.Matrix(.65,.65))
  im=Image.frombytes('RGB',(pix.width,pix.height),pix.samples)
  im.thumbnail((255,340))
  if len(t.strip())<80:short.append((i,j+1,im))
  pages.append([j+1,len(t),len(pg.get_images()),len(pg.get_drawings()),hashlib.sha256(pix.samples).hexdigest()])
 json.dump(pages,open(f'work/check{i+1}.json','w'))
 print('parsed',b['title'],len(pages))
im=Image.new('RGB',(6*265,((len(short)+5)//6)*365),'#e6e8ea')
dr=ImageDraw.Draw(im)
for k,(i,j,a) in enumerate(short):
 x=k%6*265; y=k//6*365; im.paste(a,(x,y+20));dr.text((x,y),f'B{i+1} PDF{j}',fill='black')
im.save('work/short.jpg')
