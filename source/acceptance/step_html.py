"""Use the release's actual export_materials and play exported #step links offline."""
import asyncio,base64,hashlib,json,os,shutil,tempfile,re
from collections import Counter
from pathlib import Path
from mcp import ClientSession,StdioServerParameters
from mcp.client.stdio import stdio_client
from playwright.sync_api import sync_playwright
from evidence import DIST,SRC,HOST,Evidence,read,sha,cmdline
from checks import require
from panels import SET,norm

OPEN=':is(.xh-source,.xr-source,.x45-source)'
VIEW=SET.split(' const execute=')[0]+'''
 const src=document.querySelector(':is(.xh-source,.xr-source,.x45-source)')
 return {...read(),link:src?.dataset.act,shown:src?.innerText,online:navigator.onLine}
}'''
FOCUS={('x1-walk132',1),('x2-walk222',1),('x3-walk313',1),('x5-numbering',3),('x5-mass',6),('x1-origins',4)}
async def export(root,requests):
    for folder in ('data','books','pages','previews'):(root/folder).symlink_to(DIST/folder,target_is_directory=True)
    for f in ('app.js','app.css','index.html'):shutil.copyfile(DIST/f,root/f)
    for path in ('个人资料','题库','教案'):(root/path).mkdir()
    cmd=StdioServerParameters(command=str(HOST),args=['--root',str(root),'mcp'],env=dict(os.environ,GOMAXPROCS='2'))
    generated={}
    async with stdio_client(cmd)as pipes:
        async with ClientSession(*pipes)as api:
            await api.initialize()
            for start in range(0,len(requests),12):
                group=list(requests)[start:start+12]
                params=dict(title='离线复读'+str(start//12+1),visuals=group,visualFormats=['html'])
                res=await api.call_tool('export_materials',params)
                require(not res.isError,res.content[0].text[:280])
                report=json.loads(res.content[0].text)
                path=root/'备课素材'/Path(report['folder'].replace(chr(92),'/')).name
                manifest=path/'materials.json';items=read(manifest)['materials'];finger=sha(manifest)
                require([row['id']for row in items]==group,'导出清单次序不符')
                for row in items:
                    f=path/row['files']['html']
                    generated[row['id']]=(f,dict(batch=start//12+1,request=params,file=f.name,sha256=sha(f),size=f.stat().st_size,
                                                 primary=row['source'],manifestSha256=finger))
                print('exported',len(generated),len(requests),flush=True)
    return generated

def run(o):
    base=DIST/'data';index=base/'library.json';lib=read(index);pages={p['id']:p for p in lib['pages']}
    requests={};rows={};files=[HOST,index,base/'stage.html',SRC/'stage.js']
    for a in lib['assets']:
        if a['kind']!='extra':continue
        k=a['id']
        if o.prefix and k not in o.prefix.split(','):continue
        path=base/'media'/(a['key']+'.steps.json')
        seq=read(path)
        off=[i for i,m in enumerate(seq,1)if m['source']!=a['source']]
        worked='讲评'in a['name']
        if worked or off:
            primary=[i for i in range(1,len(seq)+1)if i not in off]
            requests[k]=off+(primary if worked else primary[:1])
            rows[k]=(a,seq);files.append(path)
    require(requests,'没有可开页的对象')
    e=Evidence('step-html',o.out,files)
    e.data['scope']='用交付的本机服务批量导出独立 HTML，Firefox 断网点开真实文件，逐个访问 #step，核对显示标题、来源、读数和教学参考中的首个本步原页。所有讲评、跨书页状态、相邻主页均纳入。'
    save=e.out/e.name;save.mkdir(exist_ok=True);stats=Counter()
    with tempfile.TemporaryDirectory(dir=e.out)as temp:
        fixtures=asyncio.run(export(Path(temp),requests))
        play(e,fixtures,requests,rows,pages,save,stats)
    e.data["inventory"]=dict(assets=len(fixtures),**stats);e.save()
def play(e,fixtures,requests,rows,pages,save,stats):
    with sync_playwright()as pw:
        b=pw.firefox.launch(headless=True)
        ctx=b.new_context(viewport=dict(width=1366,height=768),locale='zh-CN',offline=True,has_touch=True)
        p=ctx.new_page();p.set_default_timeout(8500);e.data['browser']='Firefox '+b.version
        errors=[];external=[];failed=[]
        p.on('request',lambda r:external.append(r.url[:160])if r.url.startswith(('http:','https:'))else None)
        p.on('pageerror',lambda err:errors.append(str(err)[:250]))
        p.on('requestfailed',lambda r:failed.append([r.url.split('/')[-1][:80],r.failure])if r.failure!='NS_BINDING_ABORTED'else None)
        def shot(name):
            path=save/(name+'.png');p.screenshot(path=path,timeout=30000)
            return path.relative_to(e.out).as_posix()
        def tap(act):
            p.locator('[data-act="'+act+'"]').first.click()
        for k,seq in requests.items():
            a,states=rows[k];code=k.split('/')[-1]
            f,d=fixtures[k];d['steps']=[];picture=None
            ok=d['primary']==a['source'];previous=None
            for n in seq:
                row=states[n-1];expected=row['source'];ref=pages[expected]
                page=dict(step=n,id=k+'@'+str(n),source=expected,expectedTitle=row['title'],pdf=ref['pdf'],paper=ref['paper'])
                d['steps'].append(page)
                sample=(code,n)in FOCUS
                try:
                    link=f.as_uri()+'#step='+str(n)
                    p.goto(link,wait_until='domcontentloaded',timeout=45000)
                    p.wait_for_selector(OPEN)
                    p.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r())))')
                    value=p.evaluate(VIEW,[]);page.update({k:value[k]for k in ('title','sub','stats','link','shown','online')})
                    require(not value['online'],'浏览器未断网')
                    require(value['link']=='page:%d:%d'%(ref['book']-1,ref['paper']),'图内来源错误')
                    require(all(norm(value[field])==norm(row[field])for field in ('title','sub','stats')),'#step 画面与预期步骤不符')
                    if sample:page['before']=picture=shot(code+'-'+str(n))
                    tap('visualGuide')
                    primary=p.locator('#modal [data-act^="source:"]').first
                    page['reference']=primary.get_attribute('data-act');page['referenceLabel']=primary.inner_text()
                    require('本步'in page['referenceLabel'] and page['reference']=='source:'+expected,'教学参考首个出处没有跟随真实步骤')
                    primary.click()
                    p.wait_for_function('()=>document.querySelector(".standImg img")?.naturalWidth>0')
                    page['label']=p.locator('#modal').inner_text()[:165]
                    require(re.search(r'PDF\s*第\s*'+str(ref['pdf'])+r'\s*页',page['label']),'显示的 PDF 页索引错误')
                    src=p.locator('.standImg img').get_attribute('src')
                    page['imageSha256']=hashlib.sha256(base64.b64decode(src.split(',',1)[1],validate=True)).hexdigest()
                    page['bookImageSha256']=sha(DIST/'pages'/str(ref['book'])/(str(ref['pdf'])+'.webp'))
                    require(page['imageSha256']==page['bookImageSha256'],'教材原图与引用资源不是同一文件')
                    if sample:page['bookShot']=shot(code+'-'+str(n)+'-source')
                    tap('close')
                    if previous is None or sample:
                        p.locator('.exBody [data-xreset],.exBody [data-reset],.exBody [data-rx3="reset"]').first.click()
                        tap('initial');after=p.evaluate(VIEW,[])
                        page['returned']=all(after[h]==value[h]for h in ('title','sub','stats','link'))
                        require(page['returned'],'顶栏复位未返回 #step 指定状态')
                        stats['reset']+=1
                    stats['other'if expected!=d['primary']else'home']+=1
                    if '讲评'in a['name']:stats['exercises']+=1
                    previous=n
                except Exception as err:
                    ok=False;page['error']=str(err).replace(str(f.parent),'…')[:290]
                    print('failed',k,n,page['error'],flush=True)
                    if not picture:picture=shot('failure-'+code+'-'+str(n))
                    if p.locator('#modal[open]').count():tap('close')
            e.record(k,'离线打开独立 HTML 后，#step 恢复指定步骤，图内及教学参考显示本步教材页，实际原图正确。',d,ok,'P0',
                     '按 request 调用本机 export_materials，断网直接打开 '+f.name+'#step=步骤号，查看教学参考中首个本步按钮及其教材原页，返回并复位。',picture)
            if len(e.data['cases'])%5==0:print('views',len(e.data['cases']),dict(stats),flush=True)
        e.record('html/offline','无外部联网请求、未载入资源或浏览器运行错误。',dict(errors=errors,failed=failed,external=external),not(errors or failed or external))
        b.close()
if __name__=='__main__':
    parser=cmdline();parser.add_argument('--prefix',default='');run(parser.parse_args())
