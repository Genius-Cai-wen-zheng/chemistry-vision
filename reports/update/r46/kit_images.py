"""Check all images in the 15 unique embedded and standalone demos against the five authorized books."""
from pathlib import Path
from PIL import Image,ImageStat,ImageChops
from export import read,save,sha,need,data,digest,decode,now
import fitz,re,io,sys

def audit(root,books):
 folder=root/'classroom';mater=folder/'materials';m=read(mater/'export.json');out=dict(start=now(),script=sha(Path(__file__)),pages={},books={},assets={});imgs={}
 for k,w in m['materials'].items():
  f=mater/'fixtures'/w['file'];need(sha(f)==w['sha256'],'独立文件变化')
  j=data(f);out['assets'][k]=dict(file=w['file'],sha256=sha(f),keys=sorted(j['images']))
  listed=set([j['asset']['source']]+j['asset'].get('additional',[]))
  need(listed==set(j['images']),'关联页声明与资源不同 '+k)
  for p,u in j['images'].items():
   b=decode(u);need(imgs.setdefault(p,b)==b and digest(b)==m['sources'][p]['sha256']==w['images'][p],'页图字节不同')
 for i in range(1,6):
  f=books/f'{i+25}-Chemistry-0{i}.pdf';out['books'][str(i)]=dict(file='books/'+f.name,sha256=sha(f));pdf=fitz.open(f)
  for key,src in m['sources'].items():
   if src['book']!=i:continue
   p=src['paper'];n=p+(7 if i in (2,5)else 6)
   need(src['pdf']==n and key==f'B{i}-P{p}','纸书页与 PDF 页不符')
   pg=pdf[n-1];px=pg.get_pixmap(colorspace=fitz.csGRAY,alpha=False)
   original=Image.frombytes('L',(px.width,px.height),px.samples)
   render=Image.open(io.BytesIO(imgs[key])).convert('L')
   a,b=[z.resize((256,356),Image.Resampling.LANCZOS)for z in (original,render)]
   diff=ImageStat.Stat(ImageChops.difference(a,b)).mean[0]
   out['pages'][key]=dict(book=i,paper=p,pdf=n,textSHA=digest(re.sub(r'\s+','',pg.get_text()).encode()),imageSHA=digest(imgs[key]),maeGray255=round(diff,5),originalSize=list(original.size),webpSize=list(render.size))
  pdf.close()
 out['end']=now();save(folder/'images.json',out)
 need(set(out['pages'])==set(imgs) and all(v['maeGray255']<6 for v in out['pages'].values()),'页图差异待复核')
 print('相同材料独立实图',len(imgs),'张，最大灰度均差',max(v['maeGray255']for v in out['pages'].values()))
if __name__=='__main__':audit(*(Path(x)for x in sys.argv[1:]))
