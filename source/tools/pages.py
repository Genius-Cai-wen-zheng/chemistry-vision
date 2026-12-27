from pathlib import Path
from structure import *
import pymupdf as fitz,concurrent.futures
from PIL import Image
from io import BytesIO
def convert(i):
 b=books[i];d=fitz.open('books/'+b['asset'])
 dest=Path('dist/pages')/str(i+1);dest.mkdir(parents=True,exist_ok=True)
 for j,page in enumerate(d,1):
  target=dest/f'{j}.webp'
  if target.exists():continue
  scale=2048/max(page.rect.width,page.rect.height)
  pix=page.get_pixmap(matrix=fitz.Matrix(scale,scale))
  im=Image.frombytes('RGB',(pix.width,pix.height),pix.samples)
  im.save(target,format='WEBP',quality=84,method=3)
  if j==1:im.thumbnail((260,367));im.save(dest/'cover.webp',quality=92)
 print(i,'done',flush=True)
if __name__=='__main__':
 with concurrent.futures.ProcessPoolExecutor(max_workers=2) as pool:list(pool.map(convert,range(5)))
