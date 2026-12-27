"""Open XML and fallback tests on the decks created by native_roundtrip.py.

The PDF export exercises LibreOffice, not the PowerPoint slide show host.
Only run on this project's own known test decks. Run pptxqa.py beforehand
to prepare the .NET 8 Open XML validator, or use --no-sdk for rendering only.
"""
from pathlib import Path
import argparse,hashlib,io,json,os,re,subprocess
from zipfile import ZipFile
import pymupdf as fitz
from PIL import Image,ImageStat,ImageChops
from check_pptx import NS,R,MODEL_REL,slides,xml,relations,read_frame,projection
from check_pptx_render import run_sdk,convert,pixels

def digest(x):
    return hashlib.sha256(x).hexdigest()
def document(p):
    return json.loads(p.read_bytes())
def record(p,d):
    p.write_text(json.dumps(d,ensure_ascii=False,indent=1)+'\n',encoding='utf-8')

def shapes(presentation, expected, stock, output):
    """Cross-check actual page order, native transforms and fallback images."""
    with ZipFile(presentation)as z:
        doc=xml(z.read('ppt/presentation.xml'))
        size=doc.find('p:sldSz',NS)
        sx,sy=(int(size.get(a)) for a in ('cx','cy'))
        allslides=slides(z)
        assert len(allslides)==9
        placed=0
        for n,part in enumerate(allslides,1):
            tree=xml(z.read(part))
            refs=relations(z,part)
            for node in tree.findall('.//{*}model3d'):
                row=expected[placed]
                placed+=1
                assert row['slide']==n
                kind,glblink=refs[node.get(R+'embed')]
                assert kind==MODEL_REL and glblink.startswith('ppt/media/')
                glb=z.read(glblink)
                assert digest(glb)==row['sha256']==stock[row['id']]['sha256']
                transform=node.find('{*}trans')
                for coord in 'xyz':
                    factor=transform.find('{*}scale/{*}s'+coord)
                    assert int(factor.get('n'))==int(factor.get('d'))>0
                assert not transform.find('{*}rot').attrib
                graphic=node.getparent().getparent().getparent()
                frame=read_frame(graphic.find('p:xfrm',NS))
                x,y,w,h=frame
                assert 0<=x<x+w<=sx and 0<=y<y+h<=sy
                fallback=graphic.getparent().getparent().find('{*}Fallback/{*}pic')
                assert frame==read_frame(fallback.find('p:spPr/a:xfrm',NS))
                raster=node.find('{*}raster/{*}blip').get(R+'embed')
                assert raster==fallback.find('p:blipFill/a:blip',NS).get(R+'embed')
                imgtype,path=refs[raster]
                assert imgtype.endswith('/image') and path.endswith('.png')
                raw=z.read(path)
                image=Image.open(io.BytesIO(raw))
                assert image.mode=='RGBA' and image.format=='PNG'
                png=image.getchannel('A')
                assert png.getbbox()
                webp=Path('dist/data/media',stock[row['id']]['key']+'.webp')
                with Image.open(webp) as original:
                    assert original.size==image.size and original.mode=='RGBA'
                    assert ImageChops.difference(original.getchannel('A'),png).getbbox() is None
                delta=projection(glb,node,image,frame)
                evidence=dict(id=row['id'],deck=presentation.name,page=n,part=part,
                              glbSHA256=row['sha256'],glbPart=glblink,previewPart=path,
                              previewSHA256=digest(raw),webpSHA256=digest(webp.read_bytes()),
                              frameEMU=frame,sizeEMU=[sx,sy],boundaryDeltaPx=delta,alphaExact=True)
                output.append(evidence)
                yield image,evidence
        assert placed==len(expected)

def render_test(where,template,decks,files,stock,report):
    pdfs=convert(where,[template,*files],'pdf')
    with fitz.open(pdfs[0])as doc:base=[pixels(page)for page in doc]
    assert len(base)==9
    for file,deck,pdf in zip(files,decks,pdfs[1:],strict=True):
        with fitz.open(pdf)as doc:
            assert len(doc)==9
            previews={}
            for image,info in shapes(file,deck['rows'],stock,report['items']):
                idx=info['page']-1
                if idx not in previews:previews[idx]=pixels(doc[idx])
                canvas=previews[idx]
                x,y,w,h=info['frameEMU']
                sx,sy=info['sizeEMU']
                area=(round(x*canvas.width/sx),round(y*canvas.height/sy),
                      round((x+w)*canvas.width/sx),round((y+h)*canvas.height/sy))
                region=canvas.crop(area)
                expected=base[idx].crop(area)
                change=ImageChops.difference(region,expected).convert('L')
                changed=sum(change.histogram()[12:])/(region.width*region.height)
                assert changed>.001,(file.name,info['id'],'blank',changed)
                img=image.resize(expected.size,Image.Resampling.LANCZOS)
                expected.paste(img,(0,0),img)
                mean=sum(ImageStat.Stat(ImageChops.difference(region,expected)).mean)/3
                assert mean<15,(file.name,info['id'],'fallback deviation',mean)
                info.update(changedFraction=changed,meanAbsError=mean)
            if file in {files[0],files[-1]}:
                previews[0].save(where/(file.stem+'-slide-1.png'))
            report['pages']+=len(doc)
            report['populated']+=len(previews)
        record(where/'results.json',report)
        print(file.name,len(report['items']),'native/camera/alpha/visible',flush=True)
    assert len(report['items'])==len({x['id'] for x in report['items']})
    assert len(report['items'])==sum(len(d['rows']) for d in decks)
    report['maxDelta']=max(x['boundaryDeltaPx']for x in report['items'])
    report['maxRGBMeanAbs']=max(x['meanAbsError']for x in report['items'])
    report['minChangedFraction']=min(x['changedFraction']for x in report['items'])
    record(where/'results.json',report)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--in',dest='source',type=Path,default=Path('work/native-round'))
    p.add_argument('--out',type=Path,default=Path('work/native-office'))
    p.add_argument('--no-sdk',action='store_true')
    p.add_argument('--pilot',action='store_true')
    opt=p.parse_args()
    where=opt.out.resolve()
    assert where.is_relative_to(Path('work').resolve())
    where.mkdir(parents=True,exist_ok=True)
    folder=opt.source.resolve()
    decks=document(folder/'decks.json')
    shelf=document(Path('work/model-pack/catalog.json'))
    assert decks['stamp']['shelf']==shelf['sha256']
    selected=decks['files'][:1] if opt.pilot else decks['files']
    assert len(selected)==(1 if opt.pilot else 19)
    template=folder/'decks/empty.pptx'
    assert digest(template.read_bytes())==decks['template']
    files=[]
    expected=[]
    for d in selected:
        assert re.fullmatch(r'objects-\d{3}\.pptx',d['name'])
        f=folder/'decks'/d['name']
        assert digest(f.read_bytes())==d['sha256']
        files.append(f)
        expected.append(dict(artifact=str(f),placements=[dict(filename=x['id']+'.glb')for x in d['rows']]))
    report=dict(stamp=decks['stamp'],template=decks['template'],sdk=False,
                renderer=subprocess.check_output(['soffice','--version'],text=True).strip(),
                pages=0,populated=0,items=[])
    if not opt.no_sdk:
        run_sdk(where,files,expected)
        log=where/'sdk.log'
        normalized=log.read_text().replace(str(folder/'decks')+os.sep,'')
        (where/'sdk-summary.log').write_text(normalized)
        report['sdk']=True
    render_test(where,template,selected,files,shelf['assets'],report)
    print('Done',report['pages'],'pages',len(report['items']),'objects',
        'largest errors',report['maxDelta'],report['maxRGBMeanAbs'])

if __name__=='__main__':main()
