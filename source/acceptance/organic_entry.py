"""Time actual exported HTML through a sandboxed loopback host. No software under test imported."""
import asyncio,tempfile,threading,http.server,os,unicodedata
from pathlib import Path
from playwright.sync_api import sync_playwright
from step_html import export
from evidence import DIST,HOST,Evidence,read,cmdline
from checks import require

TARGET='demos/organic/46'
NEIGHBORS=['demos/organic/45',TARGET,'demos/organic/47']
REF='2436d0fdaca78a4386521dd5f1b68914157d26e7df58062239c92e395f07a19b'
HOST_PAGE="""<!DOCTYPE html><meta charset="utf-8"><body style="margin:0"><script>
let frame; window.probe=[];
addEventListener('message',e=>{
 const d=e.data;if(e.source!==frame?.contentWindow||d?.type!=='chemistry-vision/v1')return;
 probe.push({type:d.event,step:d.step,receiveMs:performance.now()-began})
});
function start(path){
 probe=[];frame?.remove();frame=document.createElement('iframe');frame.name='stage';
 frame.style='display:block;border:0';frame.width=1278;frame.height=718;frame.sandbox='allow-scripts';
 window.began=performance.now();frame.src=path+'#step=3';document.body.append(frame)
}
function go(n){
 probe=[];window.began=performance.now();frame.contentWindow.postMessage({type:'chemistry-vision/v1',action:'step',step:n},'*')
}
</script></body>"""
READ="""()=>{const q=s=>document.querySelector(s),ts=[...document.querySelectorAll('.orgSteps [aria-pressed]')];
const btn=ts.find(b=>b.getAttribute('aria-pressed')==='true'),b=btn.getBoundingClientRect();
return {id:q('main').dataset.visual,selected:ts.indexOf(btn),text:btn.innerText,
reachable:btn.contains(document.elementFromPoint(b.left+b.width/2,b.top+b.height/2)),
equation:q('.orgTitle').innerText,condition:q('.orgConditions').innerText,
scope:q('.orgScope').innerText,balanced:[...document.querySelectorAll('.orgCheck span')].map(v=>v.innerText)}}"""
def flatten(s):return ''.join(unicodedata.normalize('NFKC',s).split())
def run(o):
    index=DIST/'data/library.json';rows={};files=[index,HOST,DIST/'data/stage.html']
    for a in read(index)['assets']:
        if a['id']in NEIGHBORS:
            f=DIST/'data/media'/(a['key']+'.steps.json');files.append(f);rows[a['id']]=read(f)
    e=Evidence('organic-entry',o.out,files);save=e.out/e.name;save.mkdir(exist_ok=True)
    e.data['scope']='独立 MCP 导出，禁用 WebGL 的 Chromium，127.0.0.1 临时宿主 + sandbox=allow-scripts。只允许本机测试文件，保留 16 秒时限对照并另等至 45 秒。首次回报从设置 iframe.src 前计到宿主收到步骤消息，另记检查选中项及可点区域完成的时间。均非系统触控延迟。'
    with tempfile.TemporaryDirectory(dir=e.out)as temp:
        fixtures=asyncio.run(export(Path(temp),NEIGHBORS))
        e.data['files']={k:v[1] for k,v in fixtures.items()}
        e.data['sameAsIncident']=fixtures[TARGET][1]['sha256']==REF
        routes={'/':HOST_PAGE.encode()};paths={}
        for k,(file,md)in fixtures.items():
            paths[k]='/'+md['sha256']+'.html';routes[paths[k]]=file.read_bytes()
        class Handler(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                if self.path not in routes:return self.send_error(404)
                body=routes[self.path]
                self.send_response(200);self.send_header('Content-Type','text/html; charset=utf-8')
                self.send_header('Cache-Control','no-store');self.send_header('Content-Length',str(len(body)))
                self.end_headers();self.wfile.write(body)
            def log_message(self,*args):pass
        with http.server.ThreadingHTTPServer(('127.0.0.1',0),Handler)as srv:
            bg=threading.Thread(target=srv.serve_forever,daemon=True);bg.start()
            origin='http://127.0.0.1:'+str(srv.server_port)
            try:
                with sync_playwright()as play:
                    b=play.chromium.launch(executable_path='/usr/bin/chromium',args=['--disable-webgl','--no-sandbox','--disable-dev-shm-usage'])
                    e.data['browser']=b.version;e.data['viewport']=[1280,720]
                    ctx=b.new_context(viewport=dict(width=1280,height=720),has_touch=True)
                    def route(r):
                        if r.request.url.split('#')[0] in (origin+k for k in routes):r.continue_()
                        else:issues.append('未授权请求 '+r.request.url[:90]);r.abort()
                    ctx.route('**/*',route)
                    for trial,batch in enumerate([[TARGET],NEIGHBORS,[TARGET]],1):
                        page=ctx.new_page();page.set_default_timeout(45000);issues=[]
                        page.on('pageerror',lambda err:issues.append(str(err)[:160]))
                        page.goto(origin)
                        for k in batch:
                            aid=f'{k}/trial-{trial}';actual=dict(sha256=fixtures[k][1]['sha256'],events=[],load=os.getloadavg());problems=[]
                            evidence=e.name+'.json'
                            try:
                                for ix,n in enumerate([3,1,2,3]):
                                    if ix:page.evaluate('step=>go(step)',n)
                                    else:page.evaluate('file=>start(file)',paths[k])
                                    page.wait_for_function("probe.some(v=>v.type==='step'||v.type==='invalidStep')",polling=20)
                                    event=page.evaluate("probe.find(v=>v.type==='step'||v.type==='invalidStep')")
                                    state=page.frame(name='stage').evaluate(READ)
                                    event['domCheckedMs']=page.evaluate('performance.now()-began')
                                    event['state']=state;actual['events'].append(event)
                                    requested=rows[k][n-1]
                                    require(event.get('step')==n and state['id']==k and state['selected']==requested['input'][0][1] and state['reachable'],'回报或可见按键不符')
                                    require('微观示意'in state['scope'],'缺微观示意')
                                    if n==3:
                                        require(flatten(state['equation'])==flatten(requested['caption']),'显示方程式不符')
                                        require([flatten(v)for v in state['balanced']]==[flatten(''.join(v))for v in requested['stats']],'元素合计不符')
                                    if k==TARGET and ix==0:
                                        shot=save/f'46-step3-{trial}.png';page.screenshot(path=shot);evidence=e.name+'/'+shot.name
                                page.frame(name='stage').locator('.orgSteps [aria-pressed]').first.tap()
                                page.frame(name='stage').wait_for_function("document.querySelector('.orgSteps [aria-pressed]').getAttribute('aria-pressed')==='true'")
                                actual['afterTap']=page.frame(name='stage').evaluate(READ)
                                require(actual['afterTap']['selected']==0 and actual['afterTap']['reachable'],'真实点按返回第一步失败')
                            except Exception as err:problems.append(str(err)[:320])
                            actual['issues']=list(issues)+problems;issues.clear()
                            e.record(aid,'从第 3 步直接进入，收取 3→1→2→3 消息，核对界面、守恒、方程式与微观示意，手指点按第一步恢复',actual,not actual['issues'],'P0',evidence=evidence)
                            if actual['events']:
                                t=actual['events'][0]['receiveMs']
                                e.record(aid+'/time','首次第 3 步回报在原桌面回归的 16 秒限时内',dict(firstReplyMs=t,domCheckedMs=actual['events'][0]['domCheckedMs']),t<=16000,'P2')
                            print(aid,[round(z['receiveMs'])for z in actual['events']],actual['issues'],flush=True)
                        page.close()
                    b.close()
            finally:srv.shutdown();bg.join()
    e.save()
if __name__=='__main__':run(cmdline().parse_args())
