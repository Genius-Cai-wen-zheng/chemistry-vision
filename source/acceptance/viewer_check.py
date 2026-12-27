"""Offline self-check for the delivered evidence viewer, independent of application routes."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from evidence import cmdline,read,AUDIT,dump
from checks import require

def run(o):
    src=o.dest.resolve();summary=read(src/'summary.json')
    e={'errors':[],'external':[],'summary':summary}
    o.out.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as pw:
        b=pw.firefox.launch(headless=True);e['firefox']=b.version
        page=b.new_page(offline=True,locale='zh-CN',viewport={'width':1366,'height':768})
        page.on('pageerror',lambda x:e['errors'].append(str(x)))
        page.on('request',lambda r:e['external'].append(r.url) if r.url.startswith(('http:','https:')) else None)
        page.goto((src/'index.html').as_uri(),timeout=60000)
        page.wait_for_selector('#content .row',timeout=20000)
        e['tabs']=page.locator('#tabs button').all_inner_texts()
        def screenshot(name):
            page.evaluate("()=>document.fonts.ready.then(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r))))")
            page.screenshot(path=str(o.out/('viewer-'+name+'.png')))
        page.locator('#gases button').last.click()
        require('C–H/C–C' in page.locator('.readings').inner_text(),'气相五项快捷入口失效')
        screenshot('desktop')
        page.locator('#tabs button').last.click()
        require(page.locator('#results .row').count()==8 and all('待实机验证'in v for v in page.locator('#results .row').all_inner_texts()),'八项现场保留状态错误')
        screenshot('physical')
        page.locator('#tabs button').nth(1).click();page.locator('#search').fill('F35')
        page.wait_for_function('()=>document.querySelector("#detail h2")?.textContent.startsWith("F35")')
        e['fixture']=page.locator('#detail h2').inner_text()
        page.locator('#tabs button').nth(2).click();page.locator('#search').fill('occlusion/HCl/0')
        page.wait_for_function('()=>document.querySelector("#detail h2")?.textContent==="occlusion/HCl/0"')
        page.wait_for_function('()=>document.querySelectorAll("#detail img").length>=2 && [...document.querySelectorAll("#detail img")].every(i=>i.complete&&i.naturalWidth>0)')
        e['paired']=page.locator('#detail img').count();screenshot('review')
        if 'scope-boundary'in summary['suites']:
            page.locator('#search').fill('hook/book-personal')
            if any(s.get('previousFailures')for s in summary['supplements']):
                page.wait_for_function('()=>document.querySelector("#detail h2")?.textContent==="hook/book-personal"')
                require('限定资料范围'in page.locator('#detail').inner_text(),'缺少前后版本的访问记录')
            page.locator('#tabs button').nth(3).click();page.locator('#search').fill('serve/#lab/mol/H2O/elapsed')
            page.wait_for_function('()=>document.querySelector("#detail h2")?.textContent==="serve/#lab/mol/H2O/elapsed"')
            e['native']=page.locator('#detail h2').inner_text()
            page.locator('#search').fill('')
            page.locator('#verdict').select_option('失败')
            e['failedTiming']=page.locator('#results .row').count()
            require(e['failedTiming']==min(36,summary['counts']['模拟性能'].get('失败',0)),'模拟性能筛选漏项')
            screenshot('simulated')
        page.locator('#tabs button').first.click()
        page.locator('#type').select_option('models');page.locator('#search').fill('lab/mol/C6H6')
        page.wait_for_function('()=>document.querySelector("#detail h2")?.textContent==="lab/mol/C6H6"')
        e['measuredWorld']='measuredWorld'in page.locator('#detail').inner_text()
        require(e['measuredWorld'],'实际世界坐标找不到')
        page.set_viewport_size({'width':1024,'height':600});screenshot('small')
        page.set_viewport_size({'width':390,'height':844})
        e['width']=page.evaluate('()=>[document.documentElement.scrollWidth,innerWidth]')
        require(e['width'][0]==e['width'][1],'手机横向滚动')
        screenshot('phone')
        b.close()
    dump(o.out/'viewer-check.json',e);require(not e['external']and not e['errors'],'页面出错或读取外网')
    print('viewer',e['firefox'],e['width'],e['paired'],e['fixture'])
if __name__=='__main__':
    p=cmdline();p.add_argument('--dest',type=Path,default=AUDIT/'publish');run(p.parse_args())
