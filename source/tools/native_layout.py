"""Check screen boundaries without hiding overflows or replacing the UI controls."""
from tools.screens import sync_playwright,page,launch
from tools.personalqa import server
from tools.native_roundtrip import viewer,stock,snapshot,datum,url
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import argparse,json

measure="""()=>{
 const $=x=>document.querySelector(x),body=$('.nativeReview .modalBody')
 const rect=o=>o.getBoundingClientRect(),where=o=>{
   const r=rect(o)
   return [r.x,r.y,r.width,r.height].map(Math.round)
 }
 const container=rect(body)
 const cut=[],small=[],blocked=[]
 const required='.meshPad button,.meshCap button,.meshFoot button,.meshHash summary,.meshTop button'
 const list=$('.meshList'), targets=[...document.querySelectorAll(required)]
 for(const x of targets){
   const r=rect(x), id=x.dataset?.act||x.localName
   if(r.width<43.99||r.height<43.99)small.push([id,where(x)])
   if(r.top<container.top-1||r.left<container.left-1||r.right>container.right+1||r.bottom>container.bottom+1){
     cut.push([id,where(x)]);continue
   }
   const y=document.elementFromPoint(r.x+r.width/2,r.y+r.height/2)
   if(!x.contains(y))blocked.push([id,where(x),y?.tagName])
 }
 return {width:innerWidth,height:innerHeight,dialog:where(body),bottomOverflow:body.scrollHeight-body.clientHeight,
    xOverflow:body.scrollWidth-body.clientWidth,canvas:where($('#meshArt canvas')),buttons:targets.length,
    listCuts:list?[...list.children].filter(e=>rect(e).bottom>rect(list).bottom+1).length:0,
    cut,blocked,small}
}"""
def check(browser,engine,options,source):
    path=options.out/engine
    path.mkdir(parents=True,exist_ok=True)
    t=page(browser,1366,768)
    t.set_default_timeout(30000)
    errs=[];records=[]
    r=dict(stamp=snapshot(),browser=browser.version,host=engine,errors=errs,checks=records)
    t.on('pageerror',lambda e:errs.append(str(e)[:150]))
    def block(q):
        if engine=='chromium'and q.request.url==url:
            q.fulfill(body=viewer.read_bytes(),content_type='text/html;charset=utf-8')
        elif engine=='installed' and q.request.url.startswith(source+'/'):
            q.continue_()
        else:
            q.abort();errs.append(('request',q.request.url[:90]))
    t.context.route('**/*',block)
    if engine!='installed':t.context.set_offline(True)
    def tap(a):
        t.locator('#modal [data-act="'+a+'"]').tap()
    def view(label):
        t.wait_for_selector('#meshArt canvas[data-busy=false]')
        t.evaluate("""async()=>{
          await document.fonts.ready
          const b=document.querySelector('.nativeReview .modalBody');b.scrollTop=0
          for(let i=0;i<4;i++)await new Promise(requestAnimationFrame)
        }""")
        d=t.evaluate(measure)
        d['kind']=label
        d['screen']=f"{label}-{d['width']}-{d['height']}.png"
        records.append(d)
        t.screenshot(path=path/d['screen'])
        if d['small']or d['blocked']or d['xOverflow']>1 or (d['width']>=1024 and d['height']>=600 and d['cut']):
            errs.append([label,d['width'],d['cut'],d['small'],d['blocked'],d['xOverflow']])
        print(engine,label,d['width'],d['height'],d['canvas'],d['bottomOverflow'],len(d['cut']),d['listCuts'],flush=True)
        datum(path/'checks.json',r)
    t.goto(source+'/#lab/mol/CH4' if engine=='installed' else url if engine=='chromium' else viewer.resolve().as_uri())
    t.locator('[data-act="sources"]'if engine=='installed' else 'header [data-act="fileInfo"]').first.tap()
    tap('meshShow:lab/mol/CH4')
    view('source')
    sizes=[(1024,600),(1366,768),(1920,1080),(3840,2160)]
    if not options.short:sizes.extend([(1280,720),(1536,864),(2560,1440),(820,1180),(390,844),(320,640)])
    with TemporaryDirectory(dir='work')as d:
        ppt=Path(d)/'Polarity-3D.pptx'
        with ZipFile('dist/examples/powerpoint.zip')as z:
            f,=[k for k in z.namelist()if k.endswith('.pptx')];ppt.write_bytes(z.read(f))
        for label,file in [('deck',ppt),('model',stock['lab/solid/NaCl'])]:
            t.locator('#meshFile').set_input_files(file)
            t.wait_for_function("""s=>document.querySelector('#meshTitle').textContent===s&&
               !!document.querySelector('#meshArt canvas[data-mesh]')""",arg=file.name)
            for w,h in sizes:
                t.set_viewport_size(dict(width=w,height=h))
                view(label)
            if label=='deck':
                tap('meshRow:6')
                t.wait_for_selector('[data-id="lab/mol/CCl4"] canvas[data-mesh]')
                t.set_viewport_size(dict(width=1366,height=768))
    datum(path/'checks.json',r);t.context.close()
    return errs

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--out',type=Path,default=Path('work/native-layout'))
    cli.add_argument('--engines',nargs='+',choices=['firefox','chromium','installed'],default=['firefox','chromium','installed'])
    cli.add_argument('--short',action='store_true')
    opt=cli.parse_args()
    bad=[]
    with sync_playwright()as pc:
        for k in opt.engines:
            with (pc.firefox.launch()if k=='firefox'else launch(pc,False))as web:
                if k=='installed':
                    with server(Path('dist').resolve())as base:bad.extend(check(web,k,opt,base))
                else:bad.extend(check(web,k,opt,''))
    assert not bad,bad[:3]
