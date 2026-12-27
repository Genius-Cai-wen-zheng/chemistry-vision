"""Exercise production MCP export and insertion on an isolated 3-page teacher fixture.
The generated PPTX, thumbnails and HTML are test material, not course additions.
"""
from pathlib import Path
import asyncio,hashlib,io,json,os,re,shutil,subprocess,tempfile,time,zipfile
import xml.etree.ElementTree as ET
import pymupdf as fitz
from PIL import Image,ImageStat
from pptx import Presentation
from pptx.util import Inches,Pt
from pptx.dml.color import RGBColor
from mcp import ClientSession,StdioServerParameters
from mcp.client.stdio import stdio_client
from playwright.sync_api import sync_playwright
from checks import require
from evidence import BASE,DIST,sha,read,dump,cmdline,Evidence

TARGETS=['lab/mol/H2O','lab/mol/C6H6','demos/motion','demos/ions','demos/organic/56','board/6']
TITLES=['水的空间结构  ·  苯环与六个氢','气相碰撞  ·  氯化银沉淀','溴乙烷消去  ·  离子方程式']
DOCUMENT='独立演示测试.pptx'
RESULT='集成验证.pptx'
from evidence import HOST as BINARY

def template(folder):
    ppt=Presentation();ppt.slide_width=Inches(13+1/3);ppt.slide_height=Inches(7.5)
    for i,title in enumerate(TITLES):
        page=ppt.slides.add_slide(ppt.slide_layouts[6])
        def label(x,y,w,h,t,color=(19,59,83),size=23):
            tb=page.shapes.add_textbox(*map(Inches,(x,y,w,h)))
            run=tb.text_frame.paragraphs[0].add_run()
            run.text=t;run.font.name='Noto Sans CJK SC';run.font.size=Pt(size);run.font.bold=True;run.font.color.rgb=RGBColor(*color)
        label(.4,.23,12,.6,title)
        label(.4,6.85,9,.45,['左侧旋转模型，右侧打开同目录互动页','两段微观示意，时间和轨迹仅供课堂讨论','左侧打开同目录互动页，右侧核对电荷和原子数'][i],(8,116,103),15)
        label(11.8,6.85,1.1,.45,f'{i+1} / 3',(8,116,103),15)
    ppt.save(folder/'教案'/DOCUMENT)

async def export(temp,out):
    # All links point to read-only resource inputs. User files and all writes
    # live solely in the temporary fixture root, never the original directory.
    for name in ['data','books','pages','previews']:
        shutil.copytree(DIST/name,temp/name,copy_function=os.link)
    for name in ['个人资料','题库','教案']:(temp/name).mkdir()
    for name in ('app.js','app.css','index.html'):shutil.copyfile(DIST/name,temp/name)
    template(temp);shutil.copyfile(temp/'教案'/DOCUMENT,out/DOCUMENT)
    command=StdioServerParameters(command=str(BINARY),args=['--root',str(temp),'mcp'],env=dict(os.environ))
    async with stdio_client(command)as pipes:
        async with ClientSession(*pipes) as api:
            info=await api.initialize()
            async def call(name,d):
                response=await api.call_tool(name,d)
                body=response.content[0].text
                if response.isError:raise ValueError(name+' '+body[:400])
                return json.loads(body)
            manifest=await call('export_materials',dict(title='课堂演示集成验收',visuals=TARGETS,visualFormats=['png','glb','mp4','html','json']))
            folder=temp/'备课素材'/Path(manifest['folder'].replace('\\','/')).name
            places=[]
            for n,(item,ext) in enumerate(zip(manifest['materials'],['glb','html','mp4','mp4','html','png'])):
                require(item['id']==TARGETS[n],'导出素材顺序错误')
                filename=item['files'][ext]
                places.append(dict(filename=filename,slide=n//2+1,left=32+490*(n%2),top=175,width=445,height=690,
                               alt=item['name']+' · '+ext.upper()))
            insert=await call('insert_pptx',dict(batch=manifest['folder'],template=DOCUMENT,output=RESULT,placements=places))
            for filename in [RESULT,'materials.json',*(name for m in manifest['materials']for name in m['files'].values())]:
                shutil.copyfile(folder/filename,out/filename)
            dump(out/'placements.json',places)
            return dict(server=info.serverInfo.name,version=info.serverInfo.version,inserted=insert['inserted'],size=insert['slideSizeEMU'])

def verify_package(e,out,insert):
    deck=out/RESULT
    require(deck.is_file(),'无输出文稿')
    slides=Presentation(deck).slides
    require(len(slides)==3,'幻灯片数错误')
    for i,s in enumerate(slides):require(any(q.has_text_frame and q.text==TITLES[i]for q in s.shapes),'原模板文字丢失')
    man=read(out/'materials.json')
    with zipfile.ZipFile(deck)as z:
        require(not z.testzip(),'PPTX 压缩校验失败')
        media={hashlib.sha256(z.read(p)).hexdigest():p for p in z.namelist() if p.startswith('ppt/media/')}
        for i,place in enumerate(read(out/'placements.json')):
            item=man['materials'][i];f=out/place['filename'];idx=place['slide']
            rels=ET.fromstring(z.read(f'ppt/slides/_rels/slide{idx}.xml.rels'))
            external=[a.attrib['Target']for a in rels if a.attrib.get('TargetMode')=='External']
            targets=[Path(a.attrib['Target']).name for a in rels if a.attrib.get('TargetMode')!='External']
            raw=z.read(f'ppt/slides/slide{idx}.xml').decode('utf8')
            frame=insert['inserted'][i]['frameEMU'];W,H=insert['size'];x,y,w,h=frame
            require(x>=0 and y>=0 and w>0 and h>0 and x+w<=W+1 and y+h<=H+1,'插入对象裁切')
            actual=dict(file=f.name,sha256=sha(f),slide=idx,targets=targets,external=external,frame=frame)
            if f.suffix=='.html':
                ok=f.name in external and 'hlinkClick'in raw
            else:
                actual['embedded']=media.get(sha(f))
                ok=Path(actual['embedded']or '').name in targets
            if f.suffix=='.glb':ok=ok and 'model3d'in raw and 'Fallback'in raw
            if f.suffix=='.mp4':ok=ok and 'videoFile'in raw
            actual['offlinePreview']=media.get(sha(out/item['files']['png']))
            if f.suffix=='.mp4':
                # Movie posters may be padded with a transparent border to the
                # movie aspect ratio. Compare the decoded unpadded content.
                source=Image.open(out/item['files']['png']).convert('RGBA')
                for path in z.namelist():
                    if path.startswith('ppt/media/') and path.endswith('.png') and Path(path).name in targets:
                        candidate=Image.open(io.BytesIO(z.read(path))).convert('RGBA')
                        w,h=candidate.size
                        if w<source.width or h<source.height:continue
                        dx,dy=(w-source.width)//2,(h-source.height)//2
                        content=candidate.crop((dx,dy,dx+source.width,dy+source.height))
                        actual.setdefault('posterCandidates',[]).append([path,dx,dy])
                        if content.tobytes()==source.tobytes():actual['offlinePreview']=path
            ok=ok and bool(actual['offlinePreview']) and all(re.fullmatch(r'V\d{2}\.html',x)and(out/x).is_file()for x in external)
            e.record('PPTX/'+item['id'],'插入对象在页内。模型与视频字节嵌入，HTML 使用本地相对链接，存在图像预览。',actual,ok,'P0',
                f'用 zipfile 打开 {RESULT}，核对幻灯片 {idx}、媒体关系、文件指纹和本地文件。',evidence='presentation/'+RESULT)
    e.data['deckHash']=sha(deck)

def render(e,out):
    profile=(out/'office-profile').as_uri()
    run=subprocess.run(['soffice','-env:UserInstallation='+profile,'--headless','--convert-to','pdf','--outdir',str(out),str(out/RESULT)],
                      capture_output=True,text=True,timeout=160)
    if run.returncode:raise RuntimeError(str(run.stderr)[-430:])
    doc=fitz.open((out/RESULT).with_suffix('.pdf'))
    require(doc.page_count==3,'LibreOffice 渲染页数不同')
    e.data['office']=subprocess.check_output(['soffice','--version'],text=True).strip()
    for i,page in enumerate(doc,1):
        image=page.get_pixmap(matrix=fitz.Matrix(1.3,1.3));file=out/f'slide{i}.png';image.save(file)
        p=Image.open(file).convert('RGB');w,h=p.size
        amounts=[]
        for left in (.032,.522):
            region=p.crop((round(left*w),round(.175*h),round((left+.445)*w),round(.865*h)))
            hist=region.convert('L').histogram()
            amounts.append(round(sum(hist[:228])/sum(hist),5))
        e.record('LibreOffice/slide'+str(i),'只验证静态预览。原有标题和两侧对象均可见。',dict(size=[w,h],nonwhiteFractions=amounts,images=len(page.get_images())),
                min(amounts)>.003,'P1',steps='以 LibreOffice 无头导出 PDF，检查两侧图片区。',evidence='presentation/'+file.name)
    doc.close()

def ffprobe(e,out):
    for n in (3,4):
        filename=out/f'V{n:02}.mp4'
        stream=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=codec_name,width,height,duration,nb_frames,pix_fmt',
                       '-of','json',str(filename)]))['streams'][0]
        data=subprocess.check_output(['ffmpeg','-threads','1','-v','error','-i',str(filename),'-an','-vf','fps=2,scale=96:54',
            '-f','rawvideo','-pix_fmt','gray','pipe:1'])
        sequence=[data[i:i+96*54] for i in range(0,len(data),96*54)]
        stream.update(nSampled=len(sequence),nDistinct=len(set(sequence)),minLuminance=min(sum(v)/len(v)for v in sequence))
        e.record('MP4/'+TARGETS[n-1],'视频解码有画面与变化。',stream,stream['codec_name']=='h264' and stream['minLuminance']>10
                 and stream['nDistinct']>2,'P0','ffprobe 查看编码，ffmpeg 每秒取两帧检查亮度和变化。','presentation/'+filename.name)

def run(o):
    e=Evidence('presentation',o.out,[BINARY,DIST/'data/library.json',DIST/'data/stage.html',DIST/'data/chemistry.sqlite'])
    folder=e.out/e.name;folder.mkdir(exist_ok=True)
    e.data['scope']='使用 Linux 版 chemview 的实际 MCP 接口处理三页测试夹具。Office、WPS、希沃的信任中心、外链、触控及三维播放保留真机验证。'
    if not o.reuse:
        with tempfile.TemporaryDirectory(dir=folder,prefix='sandbox-')as f:
            status=asyncio.run(export(Path(f),folder));dump(folder/'inserted.json',status)
    status=read(folder/'inserted.json')
    e.record('MCP/export_materials+insert_pptx','在临时模板上插入六个对象。',status,len(status['inserted'])==6)
    for name,fn,args in [('package',verify_package,(status,)),('static',render,()),('videos',ffprobe,())]:
        try:fn(e,folder,*args)
        except Exception as err:e.record('presentation/'+name,'正常检查',str(err),False)
    e.save()
if __name__=='__main__':
    p=cmdline();p.add_argument('--reuse',action='store_true',help='仅重新检查同一测试目录，跳过导出。');run(p.parse_args())
