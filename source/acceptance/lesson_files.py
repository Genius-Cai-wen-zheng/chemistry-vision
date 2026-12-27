"""Independent inspection of the distributed 35-minute model lesson.
Do not rely on a newly generated presentation to stand in for the shipped one.
"""
from pathlib import Path
from base64 import b64decode
from math import cos,radians
from io import BytesIO
from zipfile import ZipFile
from contextlib import contextmanager
import json,re,posixpath,hashlib
from lxml import etree as xml
import pymupdf as fitz
from evidence import DIST,Evidence,cmdline,read,sha
from checks import require
from movie_stream import moviecheck

ROOT=DIST/'examples';HTML=ROOT/'polarity.html';PACKAGE=ROOT/'powerpoint.zip'
PREVIEW=ROOT/'preview.pdf';PLAN=ROOT/'plan.docx'
ENTRIES={1:'lab/mol/H2O/CO2',2:'lab/mol/CH4',3:'lab/mol/CH4/NH3',4:'lab/mol/H2O/NH3',
         5:'lab/mol/CCl4',6:'lab/mol/H2O',8:'lab/mol/CO2',9:'explore/x4-vectors',10:'explore/x4-pairs',11:'explore/x4-centers'}
SITES={1:['H2O'],4:['CH4'],5:['CH4','NH3'],6:['NH3','H2O'],11:['CCl4']}
TARGETS={3:'slide11.xml',4:'V02.html',5:'V03.html',6:'V04.html',7:'V10.html',8:'V09.html',9:'V01.html',11:'V05.html'}
PAGES={1:'49–58',2:'58',3:'57',4:'49',5:'51–52',6:'51、53–54',7:'52–54',8:'58',9:'58',10:'58',11:'53、57–58',12:'52–54、57–58'}
TERMS={1:['分子的空间结构与极性','35分钟'],2:['结构式','纸面'],3:['四氯化碳有毒','教材','水流','偏转'],
       4:['109.5°','109°28′'],5:['三个成键方向','一对孤电子'],6:['107.3°','106.7°','104.5°'],
       7:['甲烷呈正四面体形','氨呈三角锥形','水呈角形'],8:['电子云','单位长度','1.22','氧'],
       9:['C=O','等长反向','合量为零'],10:['两个重心不重合','两个重心重合'],
       11:['正四面体','四条等效键'],12:['H₂O有极性','CO₂和CCl₄','分子没有极性']}
def document():
    text=HTML.read_text()
    return json.loads(text.split('<script id="source" type="application/json">',1)[1].split('</script>',1)[0])
def digest(b):return hashlib.sha256(b).hexdigest()
def compact(t):return re.sub(r'\s+','',t)
def texts(deck,name):return ''.join(xml.fromstring(deck.read(name)).xpath('//*[local-name()="t"]/text()'))
def decode(raw):return b64decode(raw,validate=True)
@contextmanager
def check(e,item,expectation,steps,image=None):
    d={};ok=True
    try:yield d
    except Exception as err:d['error']=str(err)[:500];ok=False
    e.record(item,expectation,d,ok,'P0',steps,image)
def run(o):
    index=DIST/'data/library.json';media=DIST/'data/media';template=DIST/'data/stage.html'
    e=Evidence('lesson-files',o.out,[HTML,PREVIEW,PLAN,PACKAGE,index,template,DIST/'data/models.json'])
    out=e.out/e.name;out.mkdir(exist_ok=True)
    e.data['scope']='核对实际发放的 HTML、PPTX、教案、预览 PDF、模型和静默短片。Windows 放映器内点击、原生三维交互及后排效果仍需现场验证。'
    lib=read(index);models=read(DIST/'data/models.json')
    assets={a['id']:a for a in lib['assets']};pages={p['id']:p for p in lib['pages']}
    source=document()
    package=ZipFile(PACKAGE);files=package.namelist()
    deckname='分子的空间结构与极性.pptx'
    deck=ZipFile(BytesIO(package.read(deckname)))
    plan=ZipFile(PLAN)
    with check(e,'examples/powerpoint.zip','完整包含 12 页 PPTX、7 个伴随交互页、原教案、上课提醒和备用无声视频。每个相对目标都存在。','解压后检查清单与各层 CRC。查 PPTX 的播放关系、演讲者备注和外链。')as d:
        expected={deckname,'教案原文.docx','上课前请读.txt','甲烷旋转.mp4',*(v for v in TARGETS.values()if v.endswith('html'))}
        d.update(entries={n:digest(package.read(n))for n in files},slides=len([n for n in deck.namelist()if re.fullmatch('ppt/slides/slide[0-9]+.xml',n)]),countModels=sum(n.endswith('glb')for n in deck.namelist()))
        require(set(files)==expected and len(files)==len(expected),'附件缺失、多余或重名')
        require(all(z.testzip()is None for z in [plan,package,deck]),'压缩文件损坏')
        require(d['slides']==len(source['pages'])==12 and d['countModels']==7,'实际页数或内嵌 GLB 数量不符')
        for p in deck.namelist():
            if not p.endswith('.rels'):continue
            base=posixpath.dirname(posixpath.dirname(p))
            for rel in xml.fromstring(deck.read(p)):
                target=rel.get('Target')
                if rel.get('TargetMode')=='External':require(target in files and target.endswith('.html'),'有无法离线访问的对象 '+target)
                else:require(posixpath.normpath(posixpath.join(base,target)).lstrip('/')in deck.namelist(),'PPT 内部对象引用失效 '+target)
        d['readme']=package.read('上课前请读.txt').decode('utf-8-sig')
        require('解压'in d['readme']and '四氯化碳有毒'in d['readme']and '真机'in d['readme'],'缺操作步骤或安全说明')
    with check(e,'examples/plan.docx','整课教案与配套原文相同，明确教学目标、范围和时长。','解压两份课堂文件，比较 SHA-256 和 Word 正文。')as d:
        txt=texts(plan,'word/document.xml')
        d.update(rawSha256=sha(PLAN),zippedSha256=digest(package.read('教案原文.docx')),head=txt[:180],tail=txt[-130:])
        require(d['rawSha256']==d['zippedSha256']and all(x in compact(txt)for x in ('分子的空间结构与极性','35分钟','H₂O','CO₂','CCl₄','选择性必修2')),'原文或教学内容缺失')
    with check(e,'examples/甲烷旋转.mp4','课件自带视频可完全解码。只含甲烷静音演示，视频与本版库相同。','解压到独立目录，完整解码，逐字节比对库中 lab/mol/CH4 的 MP4。')as d:
        f=out/'CH4.mp4';f.write_bytes(package.read('甲烷旋转.mp4'))
        d.update(moviecheck(f,True));d['reference']=sha(media/(assets['lab/mol/CH4']['key']+'.mp4'))
        require(d['sha256']==d['reference'],'甲烷短片版本不同')
    left,right=map(decode,source['template'])
    e.data['templates']=dict(lessonPrefix=digest(left),lessonSuffix=digest(right),currentExport=sha(template),
        explanation='课件附带独立导出版本。活动库新增的格式可以不出现在早先导出的页面。逐页核对实际化学信息、入口和原书资源。')
    for i,k in ENTRIES.items():
        name=f'V{i:02}.html'
        with check(e,'examples/polarity.html/'+k,'素材 ID、化学内容、原书图和分步状态一致。PPT 附页引用同一份结构和参数。','读取 #source JSON 的 entries['+str(i)+']，比对库、教材原页和压缩包 '+name+'（如附）。')as d:
            original=decode(source['entries'][str(i)]);m=json.loads(original);a=m['asset'];r=assets[k]
            d.update(key=i,title=source['titles'][str(i)],id=a['id'],source=a['source'],dataSha256=digest(original),pages={},formatsInSample=a['formats'],formatsInLibrary=r['formats'])
            require(a['id']==k and a['source'] in m['images'],'ID 或主页图缺失')
            diffs=[t for t in set(a)|set(r)if t not in ('ref','formats')and (a.get(t)or None)!=(r.get(t)or None)]
            require(not diffs and set(a['formats']).issubset(r['formats']),'真实内容字段差异 '+str(diffs))
            require(set(m['images'])=={r['source'],*r.get('additional',[])},'漏附教材关联页')
            for page,img in m['images'].items():
                row=pages[page];ref=DIST/'pages'/str(row['book'])/(str(row['pdf'])+'.webp')
                pixel=decode(img.split(',',1)[1])
                require(digest(pixel)==sha(ref),'原书图字节不同 '+page)
                d['pages'][page]=dict(pdf=row['pdf'],sha256=sha(ref))
            if k.startswith('explore/'):
                inputs=[t['input']for t in read(media/(r['key']+'.steps.json'))]
                d['steps']=m['states'];require(inputs==m['states'],'分步动作不符')
            else:
                for atom in k.split('/')[2:]:require('NIST'in models['lab/mol/'+atom]['source'],'讲稿中的 NIST 来源有误')
            if name in files:
                b=package.read(name)
                require(b.count(original)==1,'配套网页未包含相同条目数据')
                d.update(companion=name,companionSha256=digest(b),companionSuffix=digest(b.split(original,1)[1]))
    with fitz.open(PREVIEW)as pdf:
        require(len(pdf)==12,'预览 PDF 必须完整')
        for i,slide in enumerate(source['pages'],1):
            target='examples/'+deckname+'#'+str(i);img=f'slide-{i:02}.png'
            qr=pdf[i-1];qr.get_pixmap(matrix=fitz.Matrix(.9,.9)).save(out/img)
            with check(e,target,'课件标题、化学事实、教学备注、教材页和预览对应。实际链接指向正确，内嵌模型与库中几何相同。',
                         '在压缩包中看第 '+str(i)+' 页和演讲者备注。核对同页预览、HTML 讲稿、对象和超链接关系。',e.name+'/'+img)as d:
                key=f'ppt/slides/slide{i}.xml'
                data=xml.fromstring(deck.read(key))
                rels={r.get('Id'):r.get('Target')for r in xml.fromstring(deck.read(f'ppt/slides/_rels/slide{i}.xml.rels'))}
                body=texts(deck,key);notes=texts(deck,f'ppt/notesSlides/notesSlide{i}.xml')
                guide=''.join(slide['cues'])
                d.update(title=slide['title'],slideText=body,notes=notes,htmlNotes=guide,page=slide['source'],previewSha256=sha(out/img))
                title=compact(slide['title'])
                require(title in compact(body)and title in compact(qr.get_text()),'标题与预览、整课或同页不符')
                require(len(notes)>25 and len(guide)>25,'演讲者备注或教师讲稿不完整')
                require(PAGES[i]in slide['source']and(i==1 or PAGES[i]in body),'教材章节或页码不符')
                content=compact(body+notes+guide);missing=[t for t in TERMS[i]if t not in content]
                require(not missing,'核查词句 '+str(missing))
                if i==8:
                    d['unitArrowNorm']=2*cos(radians(104.48/2))
                    require(round(d['unitArrowNorm'],2)==1.22 and '没有偶极矩单位'in guide,'未区分约定方向及物理量')
                if i==9:require(data.xpath('//*[local-name()="timing"]'),'讲稿要求的点击动画结构缺失')
                links=[rels[h.get('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id')] for h in data.xpath('//*[local-name()="hlinkClick"]')]
                expected=[TARGETS[i]]if i in TARGETS else []
                if i==11:expected.append('slide3.xml')
                d['links']=links
                require(sorted(links)==sorted(expected),'操作按钮指向错误')
                seen=[];d['models']={}
                for elem in data.xpath('//*[local-name()="model3d"]'):
                    t=rels[elem.get('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed')]
                    path=posixpath.normpath('ppt/slides/'+t);content=digest(deck.read(path))
                    match=[mol for mol in SITES.get(i,[])if content==sha(media/(assets['lab/mol/'+mol]['key']+'.glb'))]
                    d['models'][path]=dict(sha256=content,match=match)
                    require(len(match)==1,'GLB 与该页 NIST 模型不符')
                    seen+=match
                require(seen==SITES.get(i,[]),'模型数量或顺序有误')
    e.save()
if __name__=='__main__':run(cmdline().parse_args())
