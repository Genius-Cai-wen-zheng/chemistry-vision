"""Read actual classroom controls at 1024x600. No event construction, script changes or screenshots for chemistry."""
from pathlib import Path
from urllib.parse import unquote,urlsplit
import argparse,base64,hashlib,json,os,shutil,sys
from pack_capture import sha,sha_bytes,utc,read,dumps
from page_number import READ,sync_playwright
ORIGIN='http://127.0.0.1:3547/'
ROUTE='#explore/x1-walk132'
CONDITIONS=[('初入',114),('1',1),('0',1),('-1',1),('',1),('1.5',1),('152',152),('153',152),('999',152),('114',114)]
def run(pw,engine,dist,folder):
    flags=['--no-sandbox','--disable-dev-shm-usage','--disable-background-networking','--disable-gpu']if engine=='chromium'else[]
    browser=(pw.chromium.launch(headless=True,executable_path=os.getenv('CHROMIUM')or shutil.which('chromium'),args=flags)
             if engine=='chromium'else pw.firefox.launch(headless=True))
    d=dict(start=utc(),engine=engine,version=browser.version,flags=flags,online=None,external=[],failed=[],errors=[],
           items=[],shots={},actions=[],route=ROUTE)
    size=dict(width=1024,height=600)
    ctx=browser.new_context(offline=True,has_touch=True,viewport=size,screen=size,device_scale_factor=1,locale='zh-CN',service_workers='block')
    url=(dist/'index.html').as_uri()
    if engine=='chromium':
        def deliver(request):
            file=(dist/unquote(urlsplit(request.request.url).path).lstrip('/')).resolve()
            if file.is_relative_to(dist)and file.is_file():request.fulfill(path=file)
            else:request.abort()
        ctx.route(ORIGIN+'**',deliver);url=ORIGIN+'index.html'
    page=ctx.new_page();page.set_default_timeout(20000)
    local=lambda v:str(v).replace(str(dist),'<dist>')[:250]
    page.on('request',lambda req:d['external'].append(local(req.url))if req.url.startswith(('http:','https:'))and not req.url.startswith(ORIGIN)else None)
    page.on('requestfailed',lambda req:d['failed'].append([local(req.url),req.failure])if req.failure not in ('NS_BINDING_ABORTED','net::ERR_ABORTED')else None)
    page.on('pageerror',lambda e:d['errors'].append(local(e)))
    try:
        page.goto(url+ROUTE,wait_until='domcontentloaded',timeout=65000)
        d['env']=page.evaluate("()=>({size:[innerWidth,innerHeight],dpr:devicePixelRatio,online:navigator.onLine,protocol:location.protocol})")
        d['online']=d['env']['online']
        assert d['env']['size']==[1024,600]and d['env']['dpr']==1 and not d['online']
        head=page.locator('.exTop button.ref').first;head.wait_for();d['header']=head.inner_text()
        assert '108'in d['header'];head.tap()
        el=page.locator('#pgNum')
        def settle():
            page.evaluate('()=>document.fonts.ready.then(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r(true)))))')
        def snap(tag):
            file=folder/(engine+'-'+tag+'.png')
            page.screenshot(path=file)
            d['shots'][tag]=dict(file=file.name,sha256=sha(file))
        def capture():
            page.wait_for_function("()=>document.querySelector('.readerMedia img')?.naturalWidth>0&&document.querySelector('.readerMedia img').style.width")
            settle();v=el.evaluate(READ)
            v.update(el.evaluate("""el=>{let q=s=>document.querySelector(s),i=q('.readerMedia img')
             return {mode:el.inputMode,limits:[el.min,el.max],disabled:[el.previousElementSibling.disabled,el.nextElementSibling.disabled],
                  size:[i.clientWidth,i.clientHeight],transform:i.style.transform,mask:!q('.curtain').hidden}
            }"""))
            img=page.locator('.readerMedia img').first.get_attribute('src')
            assert img.startswith('data:image/webp;base64,')
            v['hash']=sha_bytes(base64.b64decode(img.split(',',1)[1],validate=True))
            return v
        def verify(v,n):
            assert v['mode']=='numeric'and v['limits']==['1','152']and v['value']==str(n)
            assert v['href']=='books/26-Chemistry-01.pdf#page='+str(n)
            assert v['hash']==sha(dist/'pages'/'1'/(str(n)+'.webp'))
            assert v['disabled']==[n<=1,n>=152] and v['scroll']<=v['client']
            assert all(hit and min(w,h)>=44 for _,w,h,hit in v['targets'])
        for index,(text,n) in enumerate(CONDITIONS):
            d['items'].append(dict(text=text,expected=n))
            if index:
                el.tap();el.fill(text);d['items'][-1]['typed']=el.input_value();el.press('Enter')
                page.wait_for_function("()=>document.querySelector('#pgNum')!==document.activeElement")
            v=d['items'][-1]['observed']=capture();verify(v,n)
            if index in (5,8):snap('first'if n==1 else'last')
        initial=v
        def tap(act):
            page.locator('[data-act="'+act+'"]').first.tap()
            settle()
        for act in ['rzoom:1','rzoom:-1','rotPage','resetPage','maskPage','maskPage','togglePage','togglePage']:
            mark=dict(action=act);d['actions'].append(mark);tap(act)
            if act=='togglePage'and len(d['actions'])==7:
                t=page.locator('.readerMedia.textpage');t.wait_for()
                mark['text']=t.inner_text()[:100]
                assert '角标' in mark['text']and '原图'in mark['text']
                mark['disabled']=page.locator('[data-act="rotPage"]').is_disabled()
                assert mark['disabled']and el.input_value()=='114'
                continue
            mark['observed']=v=capture();verify(v,114)
            if act=='rzoom:1':assert v['size'][0]>1.2*initial['size'][0]
            if act in ('rzoom:-1','resetPage','togglePage'):assert v['size']==initial['size']and v['transform']==initial['transform']
            if act=='rotPage':assert 'rotate(90deg)'in v['transform']
            if act=='maskPage':
                assert v['mask']==(len(d['actions'])==5)
                if v['mask']:snap('mask')
        snap('restored')
        page.locator('#modal [data-act="close"]').first.tap();page.locator('.readerMedia').wait_for(state='hidden')
        d['returned']=head.inner_text()
        assert d['returned']==d['header']and not any(d[k]for k in ('external','failed','errors'))
        d['result']='通过'
    except Exception as e:
        d.update(result='失败',exception=type(e).__name__,issue=local(e))
        try:snap('failure')
        except Exception:pass
    finally:
        ctx.close();browser.close();d['end']=utc()
    return d
def main():
    p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True)
    root=p.parse_args().root.resolve();dist=root/'runtime/dist'
    assert root.is_relative_to(Path('work/seewo-audit').resolve())
    target=root/'edges';target.mkdir()
    data=dict(start=utc(),version=read(root/'runtime/work/build/scene-version.json'),script=sha(Path(__file__)),
              probe=sha(Path(__file__).with_name('page_number.py')),sessions=[],
              severity='P1',expected='页号输入越界、空值与非整数时恢复原页，触控翻页、缩放、旋转、遮挡、图文切换与返回有效。',
              source={k:sha(dist/k)for k in ['app.js','app.css','index.html','books/26-Chemistry-01.pdf','pages/1/1.js','pages/1/114.js','pages/1/152.js']})
    with sync_playwright()as pw:
        for e in ['chromium','firefox']:
            d=run(pw,e,dist,target);data['sessions'].append(d)
            print(e,d['result'],len(d['items']),len(d['actions']),d.get('issue',''))
    data['end']=utc();dumps(target/'results.json',data)
    assert all(s['result']=='通过'for s in data['sessions'])
if __name__=='__main__':main()
