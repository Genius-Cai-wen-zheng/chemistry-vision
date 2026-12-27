"""Exercise public HTML exports, their #step entry and the parent message API.
Real MCP writes the bytes. Chromium receives only those bytes through a local,
network-blocking fixture. No live account or internet connection required."""
from tools.session import chem
from tools.personalqa import prepare
from playwright.async_api import async_playwright
from tempfile import TemporaryDirectory
from pathlib import Path
import json,os,shutil,asyncio,hashlib,sys,secrets,time
folder=Path('work/step-entry');folder.mkdir(exist_ok=True)
store=Path('dist/data')
library=json.loads((store/'library.json').read_bytes())
items=[a for a in library['assets'] if a.get('stepCount')]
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
 run='all' if full else 'sample'
 if out:=os.getenv('ENTRY_LOG'):
  assert Path(out).name==out and out not in ('.','..')
  run=out
 errors=[];checks=[];extra=0
 stamp=json.load(open('work/build/scene-version.json'))
 with TemporaryDirectory(prefix='offline-',dir=folder.resolve())as base:
  profile=Path(base);prepare(profile)
  async with chem(profile)as call,async_playwright()as api:
   b=await api.chromium.launch(executable_path='/usr/bin/chromium',args=['--disable-webgl','--no-sandbox','--disable-dev-shm-usage'])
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
   server=await asyncio.start_server(serve,'127.0.0.1',0)
   origin='http://127.0.0.1:'+str(server.sockets[0].getsockname()[1])
   async def local(r):
    if r.request.url.split('#')[0]==origin+unit and r.request.method=='GET':await r.continue_()
    else:
     errors.append(['external',r.request.url[:88]]);await r.abort()
   await context.route('**/*',local)
   for start in range(0,len(selected),12):
    batch=selected[start:start+12]
    files=await call('export_materials',title='离线分步复验',visuals=[v['id']for v in batch],visualFormats=['html'])
    path=Path(files['folder'])
    assert path.is_relative_to(profile)
    manifest=json.loads((path/'materials.json').read_bytes())['materials']
    p=await context.new_page();p.set_default_timeout(25000)
    p.on('requestfailed',lambda req:errors.append([a['id'],'request failed',req.failure])if req.resource_type=='document'else None)
    p.on('pageerror',lambda e:errors.append([a['id'],'page',str(e)[:160]]))
    await p.set_content('<!DOCTYPE html><body style="margin:0"><main></main>')
    await p.evaluate(collector)
    for i,a in enumerate(batch):
     record=next(x for x in manifest if x['id']==a['id'])
     body=(path/record['files']['html']).read_bytes()
     rows=json.loads((store/'media'/(a['key']+'.steps.json')).read_bytes())
     count=len(rows)
     unit='/'+secrets.token_hex(16)+'/unit.html'
     before=len(errors)
     start=time.perf_counter()
     await p.evaluate("""([url,n])=>{
      window.since=performance.now();window.trace=[];window.messages=[];document.querySelector("main").innerHTML=''
      const el=document.createElement('iframe');el.width=1278;el.height=718;el.name='live'
      el.onload=()=>{if(el.isConnected)trace.push(['load',null,Math.round(performance.now()-since)])}
      el.setAttribute('sandbox','allow-scripts');el.src=url+'#step='+n;document.querySelector("main").appendChild(el)
     }""",[origin+unit,count])
     confirmed=0
     for j in [count]+list(range(1,count)):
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
      v=await p.frame(name='live').evaluate(observer)
      row=rows[j-1]
      if a['kind']=='extra':
       for k in ('explanation','caption'):
        if v[k]!=row.get(k,''):errors.append([a['id'],j,k,v[k][:88],row.get(k,'')[:88]])
       if (v.get('source')or a['source'])!=(row.get('source')or a['source']):errors.append([a['id'],j,'source',v.get('source'),row.get('source')])
      else:
       if v.get('slider',v.get('organic'))!=row['input'][0][1]:errors.append([a['id'],j,'slider or selector',v.get('slider',v.get('organic')),row['input']])
     if not i:
      for val in [0,count+1,1.5,'1',None]:
       await p.evaluate("""step=>{window.messages=[];document.querySelector('iframe').contentWindow.postMessage({type:'chemistry-vision/v1',action:'step',step},'*')}""",val)
       await p.wait_for_function('messages.length',polling=20)
       if await p.evaluate('messages[0].event')!='invalidStep':errors.append([a['id'],'invalid step accepted',val])
       extra+=1
     checks.append(dict(id=a['id'],sha256=hashlib.sha256(body).hexdigest(),bytes=len(body),length=count,confirmed=confirmed,errors=len(errors)-before,
      elapsedMs=round(1000*(time.perf_counter()-start)),events=await p.evaluate('window.trace')))
     if len(errors)>before:print('problem',str(errors[before:])[:330],flush=True)
    await p.close()
    shutil.rmtree(path)
    res=dict(snapshot=stamp,browser=b.version,resources=len(checks),steps=sum(x['confirmed']for x in checks),requested=sum(x['length']for x in checks),injections=extra,checks=checks,errors=errors)
    (folder/(run+'.json')).write_text(json.dumps(res,ensure_ascii=False,indent=1))
    print(len(checks),res['steps'],extra,len(errors),flush=True)
   server.close();await server.wait_closed()
   await b.close()
 assert not errors,errors[:4]
if __name__=='__main__':asyncio.run(main())
