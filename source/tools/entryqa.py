"""Exercise public HTML exports, their #step entry and the parent message API.
Real MCP writes the bytes. Chromium receives only those bytes through a local,
network-blocking fixture. --firefox-file uses file: URLs and the saved files
directly in Firefox with an offline browser context. No live account required."""
from tools.session import chem,release_binary
from tools.personalqa import prepare
from playwright.async_api import async_playwright
from tempfile import TemporaryDirectory
from pathlib import Path
import json,os,shutil,asyncio,hashlib,sys,secrets,time,re,functools
folder=Path('work/step-entry');folder.mkdir(exist_ok=True)
store=Path('dist/data')
library=json.loads((store/'library.json').read_bytes())
local_files='--firefox-file' in sys.argv
open_pages='--open-pages' in sys.argv
strict_pages='--strict-pages' in sys.argv or open_pages
scan_pages='--pages' in sys.argv or strict_pages
pages={p['id']:p for p in library['pages']}
items=[a for a in library['assets'] if a.get('stepCount') or scan_pages and 'html' in a.get('formats',[])]
@functools.lru_cache(maxsize=1024)
def image_hash(ref):
 p=pages[ref]
 key='%s/%s'%(p['book'],p['pdf'])
 text=Path('dist/pages',key+'.js').read_bytes()
 prefix=('window.chemPage("'+key+'","').encode()
 assert text.startswith(prefix+b'data:image/webp;base64,')and text.endswith(b'");')
 return hashlib.sha256(text[len(prefix):-3]).hexdigest()
def image_data(a,body):
 prefix=re.search(br'<script[^>]+id="visual-data"[^>]*>',body)
 assert prefix,a['id']
 d=json.loads(body[prefix.end():body.index(b'</script>',prefix.end())])
 assert d['asset']['id']==a['id']
 out={k:hashlib.sha256(v.encode()).hexdigest() for k,v in d['images'].items()}
 assert set(out)==set([a['source']]+a.get('additional',[]))
 assert all(image_hash(ref)==value for ref,value in out.items())
 return out
links="""()=>Array.from(document.querySelectorAll('[data-act^="page:"],[data-act^="source:"]')).filter(el=>el.getClientRects().length&&!el.disabled).map(el=>el.dataset.act)"""
def location(action):
 code,*keys=action.split(':')
 if code=='source':return keys[0]
 book,paper=map(int,keys[:2])
 assert code=='page' and 0<=book<len(library['books'])
 info=library['books'][book]
 if 1<=paper<=info['last']:return 'B%d-P%d'%(book+1,paper)
 return 'B%d-D%d'%(book+1,paper+info['offset'])
# Dispatch the same DOM actions as the player. This verifies the actual
# resource and decoded pixels, not hit testing or physical touch latency.
open_image="""async ({act,ref,pdf,guide,name,primary})=>{
 const $=(sel)=>document.querySelector(sel)
 const visible=(el)=>el&&el.getClientRects().length&&!el.disabled
 const byAction=(value)=>Array.from(document.querySelectorAll('[data-act]')).find(b=>b.dataset.act===value&&visible(b))
 if(guide){
   const opt=byAction('visualGuide')
   if(!opt)return {error:'no guide'}
   opt.click()
 }
 const button=byAction(act)
 const dlg=$('#modal')
 const close=async ()=>{
   if(!dlg?.open)return
   const closed=new Promise(resolve=>dlg.addEventListener('close',resolve,{once:true}))
   dlg.querySelector('[data-act=close]').click()
   await closed
 }
 try{
   if(guide){
     const heading=dlg?.querySelector('h3')?.textContent
     if(heading!==name)return {error:'guide differs from selected activity',heading,name}
     const actions=[...dlg.querySelectorAll('[data-act]')].filter(visible).map(x=>x.dataset.act)
     if(!actions.includes('source:'+primary))return {error:'primary page absent',primary}
     if(!actions.includes(act))return {error:'guide link absent',act}
   }
   if(!button)return {error:'button missing'}
   button.click()
   if(!dlg?.open)return {error:'page dialog did not open'}
   const title=dlg.querySelector('h2')?.textContent
   const img=dlg.querySelector('.standImg img')
   if(!img)return {error:'locator only',title}
   await img.decode()
   const [w,h]=[img.naturalWidth,img.naturalHeight]
   if(!w||!h||!visible(img))return {error:'no decoded image',title}
   if(!title?.endsWith('PDF 第 '+pdf+' 页'))return {error:'PDF number mismatch',title}
   const payload=window.verifiedImages??=JSON.parse($('#visual-data').textContent).images
   if(img.src!==payload[ref])return {error:'wrong image',title}
   return {size:[w,h],title}
 }catch(e){return {error:String(e).slice(0,96)}}
 finally{await close()}
}"""
observer='''()=>{
 const state='''+Path('tools/state.js').read_text()+'''
 const result=state(null)
 const seek=document.querySelector('#trajAt,#pHAmount,#mixProgress,#eqProgress,#cellProgress')
 if(seek)result.slider=Number(seek.value)
 const organic=document.querySelector('.orgSteps')
 if(organic)result.organic=[...organic.querySelectorAll('[aria-pressed]')].findIndex(b=>b.ariaPressed==='true'||b.getAttribute('aria-pressed')==='true')
 return result
}'''
collector="""()=>{window.messages=[];window.addEventListener('message',e=>{
 if(e.source!==document.querySelector('iframe')?.contentWindow)return
 const v=e.data
 if(v?.type==='chemistry-vision/v1')window.trace.push([v.event,v.step,Math.round(performance.now()-window.since)])
 if(v?.type==='chemistry-vision/v1'&&['step','invalidStep'].includes(v.event))window.messages.push(v)
})}"""
async def main():
 full='--all'in sys.argv
 selected=items if full else [a for a in items if a['id']in sys.argv or len(sys.argv)==1 and a['id'] in ['demos/ions','demos/motion','demos/ph','demos/cell','demos/balance','demos/organic/20','explore/x4-pairs','explore/x4-vectors','explore/x3-mission','explore/x1-origins','explore/x5-ring','explore/x4-xyz','explore/x3-sodacase']]
 assert selected
 repeat=int(os.getenv('ENTRY_REPEAT','1'))
 assert 1<=repeat<=30
 selected=selected*repeat
 run=('file-' if local_files else '')+('pages-' if scan_pages else '')+('all' if full else 'sample')
 if out:=os.getenv('ENTRY_LOG'):
  assert Path(out).name==out and out not in ('.','..')
  run=out
 errors=[];checks=[];extra=0
 stamp=json.load(open('work/build/scene-version.json'))
 with TemporaryDirectory(prefix='offline-',dir=folder.resolve())as base:
  profile=Path(base);prepare(profile)
  runtime=release_binary(sys.argv[sys.argv.index('--release')+1]) if '--release'in sys.argv else Path('work/chemview').resolve()
  async with chem(profile,runtime)as call,async_playwright()as api:
   b=await api.firefox.launch() if local_files else await api.chromium.launch(executable_path='/usr/bin/chromium',args=['--disable-webgl','--no-sandbox','--disable-dev-shm-usage'])
   context=await b.new_context(viewport=dict(width=1280,height=720),has_touch=True)
   # Give Chromium the exact exported document over a loopback fixture.
   # A random path serves one document at a time; no file or proxy endpoints.
   # Avoid transferring each multi-MB document twice as base64 through CDP.
   async def serve(reader,writer):
    try:
     raw=await asyncio.wait_for(reader.readuntil(b'\r\n\r\n'),5)
     if raw.split(b'\r\n')[0]!=('GET '+unit+' HTTP/1.1').encode():
      writer.write(b'HTTP/1.1 404 Not Found\r\nConnection: close\r\n\r\n')
     else:
      response=body
      writer.write(b'HTTP/1.1 200 OK\r\nContent-Type: text/html; charset=utf-8\r\nCache-Control: no-store\r\nConnection: close\r\nContent-Length: '+str(len(response)).encode()+b'\r\n\r\n')
      writer.write(response)
     await writer.drain()
    except (OSError,asyncio.IncompleteReadError,asyncio.LimitOverrunError,asyncio.TimeoutError):
     pass
    finally:writer.close()
   unit='';body=b''
   server=None
   if local_files:
    await context.set_offline(True)
    origin=''
   else:
    server=await asyncio.start_server(serve,'127.0.0.1',0)
    origin='http://127.0.0.1:'+str(server.sockets[0].getsockname()[1])
   async def local(r):
    if local_files and r.request.url.startswith(profile.as_uri()+'/') and r.request.method=='GET':
     await r.continue_()
    elif not local_files and r.request.url.split('#')[0]==origin+unit and r.request.method=='GET':await r.continue_()
    else:
     errors.append(['external',r.request.url[:88]]);await r.abort()
   await context.route('**/*',local)
   for start in range(0,len(selected),12):
    batch=selected[start:start+12]
    files=await call('export_materials',title='离线分步复验',visuals=[v['id']for v in batch],visualFormats=['html'])
    path=Path(files['folder'])
    assert path.is_relative_to(profile)
    manifest=json.loads((path/'materials.json').read_bytes())['materials']
    a=batch[0]
    p=await context.new_page();p.set_default_timeout(25000)
    p.on('requestfailed',lambda req:errors.append([a['id'],'request failed',req.failure])if req.resource_type=='document'else None)
    p.on('pageerror',lambda e:errors.append([a['id'],'page',str(e)[:160]]))
    parent='<!DOCTYPE html><body style="margin:0"><main></main>'
    if local_files:
     fixture=path/'验收样课.html'
     with fixture.open('x',encoding='utf-8') as f:f.write(parent)
     await p.goto(fixture.as_uri())
    else:await p.set_content(parent)
    await p.evaluate(collector)
    for i,a in enumerate(batch):
     record=next(x for x in manifest if x['id']==a['id'])
     scene=(path/record['files']['html']).resolve()
     assert scene.is_relative_to(path) and scene.suffix=='.html'
     body=scene.read_bytes()
     rows=json.loads((store/'media'/(a['key']+'.steps.json')).read_bytes()) if a.get('stepCount') else []
     count=len(rows)
     images=image_data(a,body) if scan_pages else {}
     links_by_step={};local_gaps={};opened={};guide_checked=False
     async def click_page(act,ref,step,guide):
      key=('guide/' if guide else 'direct/')+act
      if key in opened:return
      payload=dict(act=act,ref=ref,pdf=pages[ref]['pdf'],guide=guide,name=a['name'],primary=a['source'])
      try:
       result=await asyncio.wait_for(p.frame(name='live').evaluate(open_image,payload),10)
      except Exception as exc:
       result=dict(error=type(exc).__name__)
      opened[key]=dict(step=step,ref=ref,pdf=payload['pdf'],**result)
      if 'error' in result:errors.append([a['id'],step,key,result])
     async def check_links(step):
      nonlocal guide_checked
      for act in await p.frame(name='live').evaluate(links):
       ref=location(act)
       links_by_step.setdefault(ref,set()).add(step)
       if ref not in images:
        local_gaps.setdefault(ref,set()).add(act)
       elif open_pages:await click_page(act,ref,step,False)
      if open_pages and not guide_checked:
       for ref in images:await click_page('source:'+ref,ref,step,True)
       guide_checked=True
     unit=scene.as_uri() if local_files else '/'+secrets.token_hex(16)+'/unit.html'
     before=len(errors)
     start=time.perf_counter()
     await p.evaluate("""([url,n])=>{
      window.since=performance.now();window.trace=[];window.messages=[];document.querySelector("main").innerHTML=''
      const el=document.createElement('iframe');el.width=1278;el.height=718;el.name='live'
      el.onload=()=>{if(el.isConnected)trace.push(['load',null,Math.round(performance.now()-since)])}
      el.setAttribute('sandbox','allow-scripts');el.src=n?url+'#step='+n:url;document.querySelector("main").appendChild(el)
     }""",[origin+unit,count])
     confirmed=0
     if scan_pages and not count:
      await p.wait_for_function('trace.some(x=>x[0]==="load")')
      view=p.frame(name='live')
      await view.wait_for_function("()=>document.querySelector('main')?.dataset.visual")
      await check_links(0)
     for j in ([count]+list(range(1,count)) if count else []):
      if j!=count:await p.evaluate("""step=>{window.messages=[];document.querySelector('iframe').contentWindow.postMessage({type:'chemistry-vision/v1',action:'step',step},'*')}""",j)
      try:await p.wait_for_function('messages.length>0',polling=20,timeout=16000)
      except Exception as exc:
       state={}
       try:
        view=p.frame(name='live')
        state=await asyncio.wait_for(view.evaluate("()=>({ready:document.readyState,id:document.querySelector('main')?.dataset.visual,bytes:document.documentElement?.textContent.length})"),3)
       except Exception as diag:
        state={'diagnostic':type(diag).__name__}
       errors.append([a['id'],j,'no response',type(exc).__name__,state]);break
      actual=await p.evaluate('messages[0]')
      if actual.get('step')!=j:errors.append([a['id'],j,actual]);continue
      confirmed+=1
      if scan_pages:await check_links(j)
      v=await p.frame(name='live').evaluate(observer)
      row=rows[j-1]
      if a['kind']=='extra':
       for k in ('explanation','caption'):
        if v[k]!=row.get(k,''):errors.append([a['id'],j,k,v[k][:88],row.get(k,'')[:88]])
       if (v.get('source')or a['source'])!=(row.get('source')or a['source']):errors.append([a['id'],j,'source',v.get('source'),row.get('source')])
      else:
       if v.get('slider',v.get('organic'))!=row['input'][0][1]:errors.append([a['id'],j,'slider or selector',v.get('slider',v.get('organic')),row['input']])
     if not i and count:
      for val in [0,count+1,1.5,'1',None]:
       await p.evaluate("""step=>{window.messages=[];document.querySelector('iframe').contentWindow.postMessage({type:'chemistry-vision/v1',action:'step',step},'*')}""",val)
       await p.wait_for_function('messages.length',polling=20)
       if await p.evaluate('messages[0].event')!='invalidStep':errors.append([a['id'],'invalid step accepted',val])
       extra+=1
     if local_files:
      view=p.frame(name='live')
      if not view or await view.evaluate("location.protocol")!='file:':
       errors.append([a['id'],'local scene did not run as file'])
     if strict_pages and local_gaps:errors.append([a['id'],'locator only',sorted(local_gaps)])
     checks.append(dict(id=a['id'],sha256=hashlib.sha256(body).hexdigest(),bytes=len(body),length=count,confirmed=confirmed,errors=len(errors)-before,
      elapsedMs=round(1000*(time.perf_counter()-start)),events=await p.evaluate('window.trace')))
     if scan_pages:
      checks[-1].update(images=images,buttons={k:sorted(v)for k,v in links_by_step.items()},gaps={k:sorted(v)for k,v in local_gaps.items()})
      if open_pages:checks[-1]['opened']=opened
      if local_gaps:print('Locator only',a['id'],local_gaps,flush=True)
     if len(errors)>before:print('problem',str(errors[before:])[:330],flush=True)
    await p.close()
    shutil.rmtree(path)
    res=dict(snapshot=stamp,browser=b.version,transport='firefox-file-offline' if local_files else 'chromium-loopback',resources=len(checks),steps=sum(x['confirmed']for x in checks),requested=sum(x['length']for x in checks),injections=extra,checks=checks,errors=errors)
    res['runtimeSHA256']=hashlib.sha256(runtime.read_bytes()).hexdigest()
    if scan_pages:
     res['pages']=dict(
      strict=strict_pages,open=open_pages,
      images=sum(len(c['images'])for c in checks),
      unique=len(set(ref for c in checks for ref in c['images'])),
      direct=sum(len(c['buttons'])for c in checks),
      directStates=sum(len(steps)for c in checks for steps in c['buttons'].values()),
      gaps=sum(len(c['gaps'])for c in checks),
      opened=sum(len(c.get('opened',{}))for c in checks))
    (folder/(run+'.json')).write_text(json.dumps(res,ensure_ascii=False,indent=1))
    print(len(checks),res['steps'],extra,len(errors),flush=True)
   if server is not None:
    server.close();await server.wait_closed()
   await b.close()
 if scan_pages:print('pages',res['pages'],flush=True)
 assert not errors,errors[:4]
if __name__=='__main__':asyncio.run(main())
