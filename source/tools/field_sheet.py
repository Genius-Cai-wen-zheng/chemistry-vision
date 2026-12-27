"""Print the two-page, blank teacher record. No device results are inferred."""
from pathlib import Path
from tools.screens import sync_playwright, launch
import fitz
src=Path(__file__).with_suffix('.html')
out=Path('output/Seewo-field-sheet.pdf')
out.parent.mkdir(parents=True,exist_ok=True)
content=src.read_text()
for key in ('OFFLINE','TOUCH','BUTTONS','FULLSCREEN','LASTROW','STABILITY','METRICS','TEACH'):
    assert content.count(key)==1
with sync_playwright()as wp:
    b=launch(wp,False)
    p=b.new_page()
    p.context.set_offline(True)
    p.emulate_media(media='print')
    p.set_content(content)
    p.evaluate('document.fonts.ready')
    limits=p.locator('article').evaluate_all("""pages=>pages.map(a=>{
     const f=a.querySelector('footer'),r=f.getBoundingClientRect(),end=f.previousElementSibling.getBoundingClientRect()
     return {w:a.scrollWidth-a.clientWidth,h:a.scrollHeight-a.clientHeight,space:r.top-end.bottom,margin:a.getBoundingClientRect().bottom-r.bottom}
    })""")
    print(limits,flush=True)
    p.pdf(path=out,prefer_css_page_size=True,print_background=True,tagged=True)
    b.close()
with fitz.open(out)as pdf:
    assert len(pdf)==2,len(pdf)
    for i,page in enumerate(pdf):
        text=page.get_text()
        assert text.count('通过')==4 and text.count('失败')==4 and '\ufffd' not in text
        assert limits[i]['w']==0 and limits[i]['h']==0 and limits[i]['space']>4 and limits[i]['margin']>=31
    print(out,out.stat().st_size)
