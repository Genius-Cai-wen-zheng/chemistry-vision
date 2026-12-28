"""Compare the only nearly uniform page of the decoded teaching files directly to the original PDF."""
from pathlib import Path
import argparse,json,base64,re
from PIL import Image
import fitz
from fixture import read,save,sha,utc,digest
def inspect(root):
    r=root/'runtime/dist';f=r/'books/29-Chemistry-04.pdf'
    records=read(root/'control/media-extra.json')
    assert records['flat']==['pages/4/142.js']
    hits={q['id']:q for q in records['files']}
    data={'date':utc(),'file':'books/'+f.name,'sha256':sha(f),'dpi':100,'engine':'PyMuPDF '+fitz.VersionBind,
          'probe':sha(Path(__file__)),'manifest':records['manifest'],'pages':[]}
    with fitz.open(f)as pdf:
        for n in (141,142,143):
            page=pdf[n-1];pix=page.get_pixmap(dpi=100,colorspace=fitz.csRGB,alpha=False)
            data0=pix.samples
            k='pages/4/'+str(n)+'.js';h=hits[k]
            source=r/k
            assert sha(source)==h['wrapper']
            path=source.with_suffix('.webp');a,b=json.loads('['+source.read_text().removeprefix('window.chemPage(').removesuffix(');')+']')
            assert a=='4/'+str(n) and digest(base64.b64decode(b.split(',',1)[1],validate=True))==sha(path)==h['sha256']
            with Image.open(path)as image:
                rgb=image.convert('RGB')
                result=dict(pdfIndex=n,source=k,pdfRGB=[min(data0),max(data0)],pdfSize=[pix.width,pix.height],
                     textCharacters=len(page.get_text()),embeddedImages=len(page.get_images()),drawingCount=len(page.get_drawings()),
                     webP=h['sha256'],webPRGB=rgb.getextrema(),webPSize=list(rgb.size))
                data['pages'].append(result)
    center=data['pages'][1]
    assert center['pdfRGB']==[255,255] and center['textCharacters']==center['embeddedImages']==0
    assert all(t[0]==t[1] and t[0]>=250 for t in center['webPRGB'])
    for q in (data['pages'][0],data['pages'][2]):
        assert q['pdfRGB'][1]-q['pdfRGB'][0]>180 and all(t[1]-t[0]>150 for t in q['webPRGB'])
    data.update(conclusion='通过',severity='P0',expected='解出的教材内页与源 PDF 留白一致，前后正常。',steps='第 4 册 PDF 序号 141 至 143 逐页渲染，核对母版、页面脚本与 WebP 像素范围。')
    save(root/'control/flat-page.json',data)
    print([(q['pdfIndex'],q['pdfRGB'],q['webPRGB'])for q in data['pages']])
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--root',type=Path,required=True);inspect(a.parse_args().root)
