"""Read-only independent checks against a delivered ZIP, existing unpacked files and authorized textbooks."""
from pathlib import Path
from zipfile import ZipFile
from datetime import datetime,timezone
from collections import Counter
from itertools import combinations
from argparse import ArgumentParser
from contextlib import contextmanager
import base64,csv,hashlib,io,json,math,platform,re,struct,sys
from importlib.metadata import version
from lxml import etree as xml
import fitz
from PIL import Image,ImageChops,ImageStat

PACKAGE='reports/classroom/ChemistryVision-Classroom.zip'
REF='168dc574d2f474cd26ad5b6185de11cfd13fe94b50fc57529b1125d040195f43'
HOME='00-打开化学视界.html'
IDS=['demos/ions','demos/organic/2','demos/motion','demos/ph','lab/mol/H2O/NH3','demos/organic/56']
PAGES=['B1-P61','B2-P110','B3-P78','B3-P135','B4-P44','B5-P117']
# Source expectations transcribed independently of the delivered app.
BOOK_PAGES={'1:58':['NaCl溶液与AgNO3溶液'],'1:61':['AgNO3','AgCl↓','白色沉淀'],'2:110':['乙醛','2CH3CH2OH+O2','催化剂','2CH3CHO+2H2O'],
 '3:78':['基元反应','Cl·','碰撞','HH键断裂'],'3:79':['碰撞理论'],'3:135':['25.00mL','23.50mL','0.0940','NaOH'],
 '4:44':['2-1-10','104.5°','107.3°','180°'],'4:49':['甲烷','109°28′'],'4:51':['氨分子','107.3°'],
 '4:53':['氨分子','107.3°','水分子'],'4:54':['104.5°'],'4:57':['四氯化碳','水分子','橡胶棒'],'4:58':['二氧化碳','水分子','极性'],
 '5:56':['CH3CH2CH2Br+NaOH','NaBr'],'5:117':['图3-1-4','KOH的乙醇溶液','NaOH的水溶液']}
# Each item has label, shape, polarity, textbook page, CAS, angle, length, centre index, bond order.
MODELS={'H2O':('水','V形','极性',57,'7732185',104.48,.958,0,1),'NH3':('氨','三角锥形','极性',51,'7664417',106.67,1.012,0,1),
 'CH4':('甲烷','正四面体形','非极性',49,'74828',109.47,1.087,0,1),'CO2':('二氧化碳','直线形','非极性',58,'124389',180.,1.162,1,2)}
LINKS={3:'slide11.xml',4:'V02.html',5:'V03.html',6:'V04.html',7:'V10.html',8:'V09.html',9:'V01.html',11:'V05.html'}
PARTS={1:['H2O'],4:['CH4'],5:['CH4','NH3'],6:['NH3','H2O'],11:['CCl4']}
ACT={1:'lab/mol/H2O/CO2',2:'lab/mol/CH4',3:'lab/mol/CH4/NH3',4:'lab/mol/H2O/NH3',5:'lab/mol/CCl4',9:'explore/x4-vectors',10:'explore/x4-pairs'}
def sha(data):return hashlib.sha256(data).hexdigest()
def file_sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def text(s):return ''.join(s.split()).replace('\ufeff','')
def payload(b,key):
 mark='<script id="'+key+'" type="application/json">'
 return json.JSONDecoder().raw_decode(b.decode().split(mark,1)[1])[0]
def need(v,msg):
 if not v:raise ValueError(msg)
def node_text(t):return ''.join(t.xpath('//*[local-name()="t"]/text()'))
def blob(u):return base64.b64decode(u.split(',',1)[-1],validate=True)
def gltf(b):
 need(b[:4]==b'glTF'and int.from_bytes(b[8:12],'little')==len(b),'错误 GLB 标头')
 return json.loads(b[20:20+int.from_bytes(b[12:16],'little')])
def clean(s):
 return re.sub(r'(?:file:|/workspace/|/tmp/)[^\s]*','本机路径',str(s))[:420]
def normjs(s):
 # Read only the literal object array. No JavaScript execution while parsing.
 s=re.sub(r'([,{])([A-Za-z][A-Za-z0-9]*):',r'\1"\2":',s)
 s=re.sub(r'([,\[])(-?)\.(\d+)',r'\1\g<2>0.\3',s)
 return json.loads(s)

class Check:
 def __init__(self,o):
  self.o=o;self.out=o.out;self.out.mkdir(parents=True,exist_ok=False);self.root=o.unpacked.resolve()
  self.z=ZipFile(o.package);self.d=dict(source=o.source_label,expectedSHA256=o.expected_sha,sha256=file_sha(o.package),started=datetime.now(timezone.utc).isoformat(),
      system=platform.system()+' '+platform.machine(),python=platform.python_version(),packages={k:version(k)for k in ('PyMuPDF','Pillow','lxml','playwright')},cases=[])
  self.do=self.d['cases'];self.books={};self.geo={};self.views={};self.doc={}
  self.idx=json.loads(self.z.read('课堂索引.json'));self.catalog=json.loads(self.z.read('三维/catalog.json'))['assets']
  self.lesson=payload(self.z.read(self.idx['lesson']),'source')
  self.d['build']=self.idx['version']
 @contextmanager
 def case(self,k,resource,step,expected,severity='P0'):
  row=dict(id=k,resource=resource,steps=step,expected=expected,actual={},severity=severity,conclusion='通过')
  self.do.append(row)
  try:yield row['actual']
  except Exception as e:
   row['actual']['error']=clean(e);row['conclusion']='失败'
   print('FAIL',k,clean(e),flush=True)
  self.save()
 def save(self):
  (self.out/'evidence.json').write_text(json.dumps(self.d,ensure_ascii=False,indent=1,allow_nan=False)+'\n',encoding='utf8')
 def inventory(self):
  with self.case('ZIP',self.o.source_label,'只读解包，检查 CRC，逐项比对 SHA256SUMS 及现有解压目录。','ZIP 指纹匹配，文件名唯一，所有交付字节一致。')as a:
   files=self.z.namelist();m={f:k for k,f in (t.split('  ',1)for t in self.z.read('SHA256SUMS.txt').decode().splitlines())}
   need(self.d['sha256']==self.o.expected_sha and self.z.testzip()is None,'版本或 CRC 不符')
   need(len(set(n.casefold()for n in files))==len(files)and set(files)==set(m)|{'SHA256SUMS.txt'},'清单遗漏或重名')
   need(set(files)=={f.relative_to(self.root).as_posix()for f in self.root.rglob('*')if f.is_file()},'解压目录与 ZIP 目录不同')
   for f in files:
    path=self.root/f;h=sha(self.z.read(f))
    need(path.resolve().is_relative_to(self.root)and not path.is_symlink() and file_sha(path)==h==m.get(f,h),'解压字节不同 '+f)
   a.update(files=len(files),shaList=len(m),extensions=Counter(Path(k).suffix for k in files),homeSha256=m[HOME])
   self.hashes=m
   need(len(files)==471 and len(self.catalog)==445,'版本对象数量不符')
  need(self.do[-1]['conclusion']=='通过','版本不符，终止浏览器实测')
  for n in range(1,6):
   f=next(self.o.books.glob('*-0'+str(n)+'.pdf'));self.doc[n]=fitz.open(f)
   self.books[n]=dict(file=f.name,sha256=file_sha(f))
  self.d['textbooks']=self.books
  for raw,keys in BOOK_PAGES.items():
   b,n=map(int,raw.split(':'));idx=n+(7 if b in (2,5) else 6)
   with self.case('BOOK/B%d-P%d'%(b,n),self.books[b]['file']+'#page='+str(idx),'按印刷页与 PDF 偏移定位，检查该页词组。','应包含 '+'、'.join(keys))as a:
    t=text(self.doc[b][idx-1].get_text());a.update(paper=n,pdf=idx,textSha256=sha(t.encode()),words={k:t.find(k)for k in keys})
    need(min(a['words'].values())>=0,'原页关键词未匹配')
 def compare_page(self,key,uri):
  b,p=map(int,re.findall(r'\d+',key));idx=p+(7 if b in (2,5) else 6)
  im=Image.open(io.BytesIO(blob(uri))).convert('L')
  pg=self.doc[b][idx-1];pix=pg.get_pixmap(matrix=fitz.Matrix(1,1),colorspace=fitz.csGRAY,alpha=False)
  original=Image.frombytes('L',(pix.width,pix.height),pix.samples)
  sample=(256,356)
  x,y=(q.resize(sample,Image.Resampling.LANCZOS)for q in (im,original))
  diff=ImageStat.Stat(ImageChops.difference(x,y)).mean[0]
  same=round(diff,4)
  need(diff<6,'嵌入页与原教材灰度平均差大于阈值 '+key+' '+str(same))
  return dict(source=key,pdf=idx,file=self.books[b]['file'],imageSha256=sha(blob(uri)),size=list(im.size),mean8bitDiff=same)
 def geometry(self):
  h=self.z.read(HOME).decode()
  data=normjs(re.search(r'(\[\{id:"H2O",smiles:.*?\}\])\}\);var ',h).group(1))
  m=json.loads(self.z.read('三维/models.json'));self.d['homeModels']=[v['id']for v in data]
  need(self.d['homeModels']==list(MODELS),'首页分子清单不同')
  for item in data:
   name=item['id'];label,shape,pol,page,cas,theta,dist,center,order=MODELS[name]
   key='lab/mol/'+name;v=m[key];asset=self.catalog[key];path='三维/'+asset['file']
   with self.case('GEO/'+name,HOME+' · 三维/models.json · '+path,'抽取首页内联坐标，用模型原点、三维方向和原子中心计算所有键角与键长。','气相 '+label+' '+shape+f' {theta}°±2°，{dist}±0.03 Å，等价键与均值偏差不超过 2%，标签及 GLB 一致。')as a:
    q='https://cccbdb.nist.gov/exp2x.asp?casno='+cas+'&charge=0'
    a.update(label=label,formula=name,shape=shape,polarity=pol,reference=q,source='B4-P'+str(page),info=item['info'],unit='Å')
    need((item['formula'],item['name'],item['shape'],item['tag'],item['ref'],item['url'],item['source'])==(name,label,shape,pol,[3,page],q,'NIST CCCBDB'),'首页标注错误')
    need(item['atoms']==v['positions']and v['formula']==name and v['shape']==shape and v['url']==q and asset['source']==a['source'],'模型库与首页不同')
    xyz=[p[1:]for p in item['atoms']];symbols=''.join(p[0]for p in item['atoms'])
    need(symbols==dict(H2O='OHH',NH3='NHHH',CH4='CHHHH',CO2='OCO')[name],'原子数目或顺序不符')
    bonds={tuple(sorted(x[:2])):x[2]for x in item['bonds']}
    need(len(item['bonds'])==len(bonds)==len(xyz)-1 and all(center in k and val==order for k,val in bonds.items()),'原子连接或键级不符')
    need(bonds=={tuple(sorted([i-1,j-1])):o for i,j,o,_ in v['bonds']},'模型库键型不同')
    g=gltf(self.z.read(path));nodes=g['nodes'];extras=g['asset']['extras'];root=nodes[0]
    need(extras['unit']=='Å' and extras['url']==q and extras['formula']==name and extras['textbook']==a['source'],'GLB 物理单位或来源不符')
    need(abs(math.hypot(*root['rotation'])-1)<1e-8 and 'scale'not in root and 'matrix'not in root,'根变换非纯旋转')
    glpts=[nodes[i+1]['translation']for i in range(len(xyz))]
    need([nodes[i+1]['name'].split()[0]for i in range(len(xyz))]==list(symbols),'GLB 原子顺序不符')
    err=max(abs(math.dist(xyz[i],xyz[j])-math.dist(glpts[i],glpts[j]))for i,j in combinations(range(len(xyz)),2))
    need(err<1e-6 and len(nodes)-1-len(xyz)==sum(bonds.values()),'球心间距或键杆数不符')
    vectors=[[x-y for x,y in zip(p,xyz[center])]for i,p in enumerate(xyz)if i!=center]
    lengths=[math.hypot(*v)for v in vectors];mean=sum(lengths)/len(lengths)
    need(all(math.isfinite(n)and n>0 for n in lengths),'非有限或零长')
    angles=[math.degrees(math.acos(max(-1,min(1,sum(x*y for x,y in zip(a,b))/math.hypot(*a)/math.hypot(*b)))))for a,b in combinations(vectors,2)]
    a.update(atoms=item['atoms'],bonds=item['bonds'],glbSha256=sha(self.z.read(path)),rootQuaternion=root['rotation'],maxPairError=err,lengths=lengths,angles=angles)
    need(max(abs(n-theta)for n in angles)<=2 and max(abs(n-dist)for n in lengths)<=.03 and max(abs(n/mean-1)for n in lengths)<=.02,'超出角度或距离容差')
    self.geo[name]=a
 def sources(self):
  for i,(k,expected)in enumerate(zip(IDS,PAGES)):
   e=self.idx['entries'][i];path=e['href'];f=path.split('#')[0]
   with self.case(f'SOURCE/{i+1}',path,'从首页清单追至实际课件。对所有内嵌页和原 PDF 同页缩图进行灰度差检查。','应指向 '+k+' 及 '+expected+'，页图 256×356 平均绝对灰度差小于 6/255。')as a:
    v=payload(self.z.read(f),'visual-data')if i!=4 else payload(self.z.read('课件/V04.html'),'visual-data')
    b=v['asset']
    a.update(id=k,title=e['title'],source=e['source'],book=e['book'],action=e['activity'],sha256=self.hashes[f],images=[])
    need(e['id']==k==b['id']and expected==e['source']==b['source'],'目标 ID 或页码不符')
    if i==4:
     need(path.endswith('#'+k)and b['parts']==['lab/mol/H2O','lab/mol/NH3'],'对比对象不符')
     a['note']='模型库只提供定位和三维操作。第 44 页原图另在 V04 中核对。'
     continue
    need(set([expected]+e['pages'])==set(v['images']),'关联原页不齐')
    for key,url in v['images'].items():a['images'].append(self.compare_page(key,url))
    self.views[k]=v
 def ppt(self):
  p=ZipFile(io.BytesIO(self.z.read(self.idx['pptx'])))
  pages=self.lesson['pages']
  guide=self.z.read('课件/上课前请读.txt').decode('utf-8-sig')
  glmap={v['sha256']:k[8:] for k,v in self.catalog.items()if k.startswith('lab/mol/')and k.count('/')==2}
  with self.case('PPT/counts',self.idx['pptx'],'检查压缩结构、页码、备注、内嵌对象和相关网页。','12 页 PPTX、12 个备注、7 个 GLB、7 个同目录课堂互动页，文件配套。')as a:
   count=lambda pat:sum(bool(re.fullmatch(pat,n))for n in p.namelist())
   a.update(slides=count(r'ppt/slides/slide\d+\.xml'),notes=count(r'ppt/notesSlides/notesSlide\d+\.xml'),models=count(r'ppt/media/.*\.glb'),webpages=len(pages),links=sum(bool(re.fullmatch(r'课件/V\d+\.html',n))for n in self.z.namelist()))
   need(list(a.values())==[12,12,7,12,7]and p.testzip()is None,'PPT 组件或随附文件不齐')
   a.update(pptxSha256=self.hashes[self.idx['pptx']],htmlSha256=self.hashes[self.idx['lesson']])
  for i,w in enumerate(pages,1):
   with self.case('PPT/'+str(i),self.idx['pptx']+'#'+str(i)+' · '+self.idx['lesson']+'#p'+str(i),'解析幻灯片正文、备注、激活动作和关系。按字节比对内嵌模型及配套网页数据。','标题、来源和教学对象与网页一致。链接能落到预定网页或课内幻灯片，播放端差异按备注说明。')as a:
    slide=xml.fromstring(p.read(f'ppt/slides/slide{i}.xml'));notes=xml.fromstring(p.read(f'ppt/notesSlides/notesSlide{i}.xml'))
    t=node_text(slide);n=node_text(notes)
    rels={r.get('Id'):r.get('Target')for r in xml.fromstring(p.read(f'ppt/slides/_rels/slide{i}.xml.rels'))}
    active=slide.xpath('//*[local-name()="hlinkClick"]/@*[local-name()="id"]')
    urls=[rels[k]for k in active];models=[]
    for k,v in rels.items():
     if not v.endswith('.glb'):continue
     need(k in slide.xpath('//@*[local-name()="embed"]'),'未引用的原生模型')
     models.append(glmap[sha(p.read('ppt/'+v[3:]))])
    a.update(title=w['title'],source=w['source'],links=urls,models=models,slideText=t,notesSHA=sha(n.encode()),speakerCue=w['cues'][0][:105],pptCue=n.removeprefix('Notes').split('Sources')[0][:139])
    need(w['title']in t and w['source']in n and 'Sources'in n and '分钟'in n,'正文、讲解时间或备注出处不符')
    need(models==PARTS.get(i,[]),'模型与预期不同')
    expected=([LINKS[i]]if i in LINKS else[])+(['slide3.xml']if i==11 else[])
    need(sorted(urls)==sorted(expected),'跳转关系不符')
    if i in (3,11):need('四氯化碳有毒'in (t+n+guide),'提示缺失')
    if i==3:need('四氯化碳有毒'in t and '只观察'in t,'正文缺少安全提示')
    if i==6:need(all(v in n+t for v in ['107.3°','106.7°','104.5°','NIST']),'氨教材值与模型值未区分')
    if i==9:
     a['effects']=slide.xpath('//*[local-name()="cTn" and @nodeType="clickEffect"]/@presetClass')
     need('entr'in a['effects']and '单击空白处'in n and '看箭头图'in str(w),'箭头出现机制或两个播放端的讲稿不对应')
    if i in LINKS and LINKS[i].endswith('html'):
     f=LINKS[i];j=int(f[1:3]);target='课件/'+f
     v=payload(self.z.read(target),'visual-data');same=json.loads(base64.b64decode(self.lesson['entries'][str(j)]))==v
     a.update(sidecar=target,visualID=v['asset']['id'],htmlSHA=self.hashes[target],equalPayload=same)
     need(same and a['visualID']==ACT[j]and re.search(r'第\s*'+str(i)+r'\s*页\s*'+re.escape(f),guide),'互动网页、当前说明或材料不同')
     if i==6:a['pageCheck']=self.compare_page('B4-P44',v['images']['B4-P44'])
if __name__=='__main__':
 p=ArgumentParser()
 p.add_argument('--expected-sha',default=REF);p.add_argument('--source-label',default=PACKAGE)
 p.add_argument('--package',type=Path,default=Path(PACKAGE));p.add_argument('--unpacked',type=Path,required=True)
 p.add_argument('--books',type=Path,default=Path('books'));p.add_argument('--out',type=Path,required=True)
 p.add_argument('--phase',choices=['all','home','links','deck','static','ions'],default='all')
 o=p.parse_args();from playback import browser
 e=Check(o);e.inventory();e.geometry();e.sources();e.ppt()
 if o.phase!='static':browser(e,o.phase)
 e.d['phase']=o.phase;e.d['finished']=datetime.now(timezone.utc).isoformat();e.save()
 print('完成',o.phase,'条目',len(e.do))
 if any(q['conclusion']=='失败'and q['severity']!='P2'for q in e.do):raise SystemExit(1)
 if any(q['conclusion']=='失败'for q in e.do):raise SystemExit(2)
