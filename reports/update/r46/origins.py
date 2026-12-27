"""Independent source check against four authorized printed books and the actual visual files."""
from pathlib import Path
from PIL import Image,ImageStat,ImageChops
from export import sha,digest,read,save,decode,data,IDS,need,now
import io,re,sys,fitz,json
from importlib.metadata import version

# B2 has seven pages of front matter, the other sampled books have six.
PAGES={
 'B1-P58':('NaCl溶液与AgNO3溶液','KCl溶液与AgNO3溶液'),
 'B1-P61':('AgNO3','白色沉淀','AgCl↓'),
 'B3-P14':('图1-2-2','盐桥','Zn-2e-=Zn2+','Cu2++2e-=Cu'),
 'B3-P24':('熔融氯化钠','2Cl--2e-=Cl2↑','2Na++2e-=2Na','2NaCl=2Na+Cl2↑'),
 'B3-P25':('原电池和电解池','锌极是阳极，铜极是阴极','电解饱和食盐水'),
 'B3-P120':('Ksp','温度','沉淀的量'),
 'B3-P84':('工业合成氨','氮气'),
 'B3-P85':('合成氨反应的速率','催化剂','表2-4-1'),
 'B3-P87':('合成氨生产的适宜条件','平衡转化率'),
 'B3-P88':('700K','铁做催化剂'),
 'B2-P14':('元素周期表共有多少个周期','原子结构'),
 'B4-P16':('核外电子排布','周期的划分'),
 'B4-P18':('元素周期表的分区','ds区'),
 'B4-P21':('原子半径','变化规律'),
 'B4-P23':('元素的电离能','气态基态原子'),
 'B4-P26':('鲍林','电负性')
}
def offset(n):return 7 if n==2 else 6
def parse(k):return [int(x) for x in re.findall(r'[0-9]+',k)]
def shell(f):
 t=f.read_bytes().split(b'<script id="visual-data" type="application/json">')
 need(len(t)==2,'未找到唯一的 visual-data')
 return digest(t[0]+t[1].split(b'</script>',1)[1])
def canonical(d):return digest(json.dumps(d,sort_keys=True,ensure_ascii=False).encode())
def build(root,books):
 out=dict(started=now(),script=sha(Path(__file__)),libraries={k:version(k)for k in ('PyMuPDF','Pillow')},books={},images={},materials={},proof={})
 docs={};pictures={}
 for num,s in ((1,'26-Chemistry-01.pdf'),(2,'27-Chemistry-02.pdf'),(3,'28-Chemistry-03.pdf'),(4,'29-Chemistry-04.pdf')):
  f=books/s;docs[num]=fitz.open(f)
  out['books'][str(num)]=dict(file='books/'+s,sha256=sha(f),pages=len(docs[num]))
 for label in ('old','new'):
  d=root/label;meta=read(d/'export.json')
  for id,m in meta['materials'].items():
   f=d/'fixtures'/m['file'];need(sha(f)==m['sha256'],'HTML 变动')
   doc=data(f);images=doc.pop('images')
   for k,u in images.items():
    b=decode(u);book,paper=parse(k)
    v=meta['sources'][k];need(v['pdf']==paper+offset(book) and v['paper']==paper and v['book']==book,'页图映射错误')
    need(digest(b)==v['sha256']==m['images'][k],'嵌入的页图指纹不符')
    need(pictures.setdefault(k,b)==b,'同页多份不同图')
   obj=doc['asset'];extra=obj.pop('additional',[])
   info=dict(file=m['file'],sha256=m['sha256'],imageKeys=sorted(images),additional=extra,primary=obj['source'],
             steps=len(doc.get('states',[])),stepsSHA=canonical(doc.get('states',[])),playerSHA=shell(f),lessonSHAWithoutAdditionalAndImages=canonical(doc))
   out['materials'].setdefault(id,{})[label]=info
 for id,rows in out['materials'].items():
  a,b=rows['old'],rows['new']
  same={k:a[k]==b[k] for k in ['primary','steps','stepsSHA','playerSHA','lessonSHAWithoutAdditionalAndImages']}
  out['proof'][id]=dict(same=same,added=sorted(set(b['imageKeys'])-set(a['imageKeys'])),removed=sorted(set(a['imageKeys'])-set(b['imageKeys'])))
 for k,t in PAGES.items():
  book,paper=parse(k);pg=docs[book][paper+offset(book)-1];s=re.sub(r'\s+','',pg.get_text())
  obj=dict(book=book,paper=paper,pdf=paper+offset(book),pageTextSHA=canonical(s),anchors={word:s.find(word) for word in t},embedded=(k in pictures))
  if k in pictures:
   # Compare a low-resolution luminance grid only, never crop, retouch or replace the evidence.
   im=Image.open(io.BytesIO(pictures[k])).convert('L')
   px=pg.get_pixmap(matrix=fitz.Matrix(1,1),colorspace=fitz.csGRAY,alpha=False)
   orig=Image.frombytes('L',(px.width,px.height),px.samples)
   a,b=[q.resize((256,356),Image.Resampling.LANCZOS) for q in (im,orig)]
   error=ImageStat.Stat(ImageChops.difference(a,b)).mean[0]
   obj.update(sha256=digest(pictures[k]),pixels=list(im.size),pdfPixels=list(orig.size),maeGray255=round(error,5))
  obj['anchorMatches']=min(obj['anchors'].values())>=0
  out['images'][k]=obj;print(k,obj['anchors'],obj.get('maeGray255'))
 out['finished']=now();save(root/'origins.json',out)
 need(all(v['anchorMatches'] and v.get('maeGray255',255)<6 for k,v in out['images'].items()),'原书锚点或页图与原文不符')
 need(all(all(v for k,v in o['same'].items()if k!='playerSHA')and not o['removed']for o in out['proof'].values()),'有页图与外壳之外的改动，请人工核对')
if __name__=='__main__':build(*(Path(v)for v in sys.argv[1:]))
