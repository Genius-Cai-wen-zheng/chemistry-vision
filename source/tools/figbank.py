"""Build teacher-selected crops from original page images, without resampling the sources.
Each record is [label, caption, source-x, source-y, [left,top,width,height] per mille, kind].
"""
from figure_work import cuts,src,pages,image,sort_key,Path,Image,ImageDraw,font,np,json,sys,collections,math
from functools import lru_cache
from PIL import ImageOps
import re
qa=Path('work/crops');qa.mkdir(exist_ok=True)
def listing(path,n=3):
 if Path(path).is_file():
  for l in Path(path).read_text().splitlines():
   if not l.strip() or l.startswith('#'):continue
   yield l.strip().split(maxsplit=n-1)
def rectangles():
 out={}
 corrections={(p,name):cap for p,name,cap in listing('tools/caption_overrides.txt')}
 fixed={(p,name):box for p,name,box in listing('tools/rectangle_overrides.txt')}
 seen=set()
 for b in range(1,6):
  assert sum(1 for _ in listing(f'tools/crops{b}.txt',2))==len(pages(b))
  for (pdf,rs),p in zip(listing(f'tools/crops{b}.txt',2),pages(b)):
   assert f'{b}/{pdf}'==p
   rows=cuts(p);xs=rs.split();assert len(rows)==len(xs),p
   for row,box in zip(rows,xs):
    name,cap,x,y=row
    cap=corrections.get((p,name),cap)
    assert cap,(p,name)
    group='插图' if name[0]=='图' else '表格'
    seen.add((p,name))
    out.setdefault(p,[]).append((name,cap,x,y,fixed.get((p,name),box),group))
 assert not set(corrections)-seen,set(corrections)-seen
 assert not set(fixed)-seen,set(fixed)-seen
 for f in sorted(Path('tools/selections').glob('*.txt')):
  for p,box,name,cap in listing(f,4):
   group='续表' if name.startswith('表') else name
   out.setdefault(p,[]).append((name,cap,None,None,box,group))
 return {k:out[k] for k in sorted(out,key=sort_key)}
def box10(s):
 a,b,c,d=(round(float(x)*10)for x in s.split(','))
 assert 0<=a<c<=1000 and 0<=b<d<=1000 and c-a>10 and d-b>10,s
 return a,b,c,d
def pixelbox(box,w,h):
 a,b,c,d=box
 return round(a*w/1000),round(b*h/1000),round((a+c)*w/1000),round((b+d)*h/1000)
def make_bank(images=False,create_qa=False,auto=False):
 # The new sub-figure boundaries were checked at native resolution. Automatic
 # refinement can bring neighbouring arrows or punctuation into the crop.
 exact={(p,box,name,cap)for f in Path('tools/selections').glob('sub*.txt')for p,box,name,cap in listing(f,4)}
 out={};corners=[];items=[];blocks={}
 periodic={f'{i+1}/{b["periodic"]}' for i,b in enumerate(json.loads(Path('src/books.json').read_text())['books'])}
 keywords={(p,name):kw for p,name,kw in listing('tools/figure_keywords.txt')}
 thumbs=Path('dist/previews')
 if images:thumbs.mkdir(exist_ok=True)
 width,height,nx,ny=320,213,5,5
 if create_qa:f=font(14)
 for key,rows in rectangles().items():
  if create_qa or images or auto:
   im=image(key);w,h=im.size
   a1=np.asarray(im.convert('L'))<170
   wx,hy=w/1000,h/1000
  out[key]=[]
  for j,(name,cap,x,y,s,g) in enumerate(rows):
   a,b,c,d=box10(s)
   if auto and (key,s,name,cap)not in exact:
    a,b,c,d=refine(a1,[a,b,c,d])
   box=[a,b,c-a,d-b]
   if x is None:
    x,y=round(a/1000,3),round(b/1000,3)
   assert a<=x*1000<=c and b<=y*1000<=d,(key,name,box,x,y)
   data=[name,cap,x,y,box,g]
   if (key,name) in keywords:data.append(keywords.pop((key,name)))
   out[key].append(data)
   if not(images or create_qa):continue
   img=im.crop(pixelbox(box,w,h))
   if key in periodic:img=img.transpose(Image.Transpose.ROTATE_270)
   code=f"{key.replace('/','_')}_{j+1}"
   if images:
    thumb=Image.new('RGB',(330,196),'#f8fafb')
    th=ImageOps.contain(img,(326,192),Image.Resampling.LANCZOS)
    thumb.paste(th,((330-th.width)//2,(196-th.height)//2))
    thumb.save(thumbs/(code+'.webp'),quality=85,method=3)
   if not create_qa:continue
   a2=np.asarray(img.convert('L'))<160
   edge=[sum(a2[:,0]),sum(a2[0,:]),sum(a2[:,-1]),sum(a2[-1,:])]
   labels=''.join(z for k,z in zip(edge,'LTRB') if k>=2)
   if labels:corners.append((code,name,s,labels,','.join(map(str,edge))))
   slot=len(items)%(nx*ny)
   if slot==0:
    grid=Image.new('RGB',(nx*width,ny*height),'#e7edf1')
    draw=ImageDraw.Draw(grid)
   i=len(items)
   items.append(' '.join([str(i+1),key,name,s,cap]))
   X,Y=slot%nx*width,slot//nx*height
   draw.text((X+3,Y+1),f'{i+1}  {key}  {name}  {labels}',font=f,fill=('#a13a10' if labels else '#133c56'))
   area=(width-6,height-29)
   img=ImageOps.contain(img,area,Image.Resampling.LANCZOS)
   bg=Image.new('RGB',area,'#fafafb')
   bg.paste(img,((area[0]-img.width)//2,(area[1]-img.height)//2))
   grid.paste(bg,(X+3,Y+26))
   if slot==nx*ny-1:grid.save(qa/f'C{i//(nx*ny)}.jpg',quality=93)
 if create_qa:
  grid.save(qa/f'C{i//(nx*ny)}.jpg',quality=93)
  (qa/'edges.txt').write_text('\n'.join(' '.join(r)for r in corners))
  (qa/'titles.txt').write_text('\n'.join(items))
  print(len(corners),'edges with dark marks;',len(items),'areas')
 assert not keywords,keywords
 kinds=collections.Counter(r[5]for v in out.values()for r in v)
 print(len(out),'pages',sum(kinds.values()),kinds)
 Path('src/figures.json').write_text(json.dumps(out,ensure_ascii=False,separators=(',',':')))
def refine(mask,xyxy):
 # Snap small placement errors onto nearby white gutters. Preserve plate edges.
 h,w=mask.shape
 for k in [1,3,0,2]:
  a,b,c,d=xyxy
  V=mask[:,round(a*w/1000):round(c*w/1000)] if k%2 else mask[round(b*h/1000):round(d*h/1000)].T
  n=len(V);v=xyxy[k]
  if v in (0,1000):continue
  line=V.sum(axis=1)
  def gap(m):
   j=round(m*n/1000)
   return 0<=m<=1000 and not line[max(0,j-2):j+3].any()
  if not gap(v):
   # Only small movements. Larger adjustments are made by visual inspection.
   for step in range(1,8):
    off=step if k>1 else -step
    if gap(v+off):xyxy[k]=v+off;break
    if gap(v-off):xyxy[k]=v-off;break
 return xyxy
if __name__=='__main__':make_bank('--previews' in sys.argv,'--check' in sys.argv,'--snap' in sys.argv)
