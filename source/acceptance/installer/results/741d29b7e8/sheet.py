"""Print the packaged offline A4 form and compare both pages with the supplied PDF."""
import os, shutil, tempfile, unicodedata
from collections import Counter
from pathlib import Path
import fitz
from playwright.sync_api import sync_playwright
from release_check import options,get_packaged,save,digest

def chars(text):
    return Counter(''.join(unicodedata.normalize('NFKC',text).split()))

def inspect(data,articles,previews=False):
    info=[]
    with fitz.open(stream=data,filetype='pdf') as pdf:
        assert len(pdf)==2
        for i,(page,article) in enumerate(zip(pdf,articles,strict=True),1):
            text=page.get_text()
            expected=chars(article['text'])
            observed=chars(text)
            r=page.rect
            spans=[s['bbox'] for b in page.get_text('dict')['blocks'] for ln in b.get('lines',[]) for s in ln['spans'] if s['text'].strip()]
            margins=[min(b[0] for b in spans),min(b[1] for b in spans),r.width-max(b[2] for b in spans),r.height-max(b[3] for b in spans)]
            missing,extra=expected-observed,observed-expected
            if missing or extra:
                print('Glyph differences on page',i,'missing',missing,'extra',extra,flush=True)
            ok=abs(r.width-595.28)<1 and abs(r.height-841.89)<1 and min(margins)>20 and not (missing or extra)
            info.append(dict(page=i,sizePt=[round(r.width,2),round(r.height,2)],minimumTextMarginPt=round(min(margins),2),
                glyphs=observed.total(),missing=missing.total(),extra=extra.total(),ok=ok))
            if previews:
                # Optional local proof images; never overwrite a file.
                with (previews/f'sheet-{i}.png').open('xb') as f:
                    f.write(page.get_pixmap(matrix=fitz.Matrix(1,1),alpha=False).tobytes('png'))
    return info

def main():
    repo,out,spec=options()
    html='guides/希沃课堂记录单.html'
    _,data=next(get_packaged(repo,spec,[html]))
    reference=(repo/'reports/Seewo-field-sheet.pdf').read_bytes()
    seen=[]
    with tempfile.TemporaryDirectory(dir=out.parent,prefix="p") as tmp:
        for key in ['HOME','TMPDIR','XDG_CACHE_HOME','XDG_CONFIG_HOME']:
            os.environ[key]=tmp
        with sync_playwright() as pw:
            exe=shutil.which('chromium') or shutil.which('chromium-browser')
            browser=pw.chromium.launch(headless=True,executable_path=exe,args=['--disable-background-networking'])
            version=browser.version
            context=browser.new_context(offline=True,java_script_enabled=False,service_workers='block')
            page=context.new_page()
            page.on('request',lambda r: seen.append(r.url))
            page.emulate_media(media='print')
            page.set_content(data.decode('utf8'),wait_until='load')
            articles=page.locator('article').evaluate_all("""s=>s.map(a=>{
              const bounds=a.getBoundingClientRect()
              const sections=[...a.querySelectorAll('section')]
              const elements=[...a.children].map(x=>x.getBoundingClientRect())
              const checked=[...a.querySelectorAll('h2 span i')].filter(x=>x.offsetWidth>=8 && x.offsetHeight>=8)
              return {text:a.innerText,steps:sections.map(x=>x.querySelector('em').innerText),boxes:checked.length,
                overflow:[...a.querySelectorAll('*')].filter(x=>x.clientWidth>0 && x.scrollWidth>x.clientWidth+1).length,
                overlaps:elements.slice(1).filter((v,i)=>v.top+1<elements[i].bottom).length,
                bodyInPage:elements.every(v=>v.left>=bounds.left && v.right<=bounds.right && v.bottom<=bounds.bottom),
                labels:sections.every(x=>x.querySelector('h2 span').textContent==='通过失败待实机验证')}
            })""")
            assert len(articles)==2
            assert page.locator('table th').all_inner_texts()==['累计轮数','0','5','10','15','20']
            assert page.locator('table td:empty').count()==10
            assert all(t in articles[1]['text'] for t in ['收笔','隐藏批注','95.8 pm','104.5°','101.2 pm','106.7°'])
            pdf=page.pdf(prefer_css_page_size=True,print_background=True)
            browser.close()
        assert seen==[]
    preview=out.parent if os.environ.get('CV_LOCAL_PROOFS')=='1' else None
    supplied=inspect(reference,articles,preview)
    printed=inspect(pdf,articles)
    layout=[]
    for i,a in enumerate(articles):
        a.pop('text')
        ok=(a['steps']==[f'{i*4+n:02}' for n in range(1,5)] and a['boxes']==12 and a['labels']
            and a['bodyInPage'] and not a['overflow'] and not a['overlaps'])
        layout.append(dict(**a,ok=ok))
    save(out,dict(htmlSha256=digest(data),pdfSha256=digest(reference),chromium=version,mode="offline-in-memory",externalRequests=0,javascript=False,
        htmlPrintLayout=layout,suppliedPdf=supplied,offlinePrint=printed,ok=all(e['ok'] for e in layout+supplied+printed)))
if __name__=='__main__':
    main()
