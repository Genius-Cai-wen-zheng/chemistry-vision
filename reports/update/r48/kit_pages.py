"""Compare MCP HTML to archived classroom bytes, then drive each source button offline in Firefox."""
from pathlib import Path
from zipfile import ZipFile
from collections import Counter
from playwright.sync_api import sync_playwright
from export import now,save,read,need,sha,digest,data,decode
import tempfile,base64,sys,json,re,platform

def parse(raw,marker):return json.JSONDecoder().raw_decode(raw.decode().split(marker,1)[1])[0]
def compare(root,first,current):
 folder=root/'classroom';md=read(folder/'materials/export.json')
 old=sha(first);new=sha(current)
 need(new==read(folder/'67da8510/evidence.json')['sha256'],'请先核实指定随堂包')
 r=dict(start=now(),script=sha(Path(__file__)),old=old,new=new,items={},versions={},scripts={},lectures={},inline={},MCP=md['files']['work/chemview'],sourceBuild=md['stamp'])
 selected={}
 with ZipFile(first)as a,ZipFile(current)as b:
  need(len(a.namelist())==len(set(a.namelist())) and len(b.namelist())==len(set(b.namelist())), '重复成员名')
  for k in sorted(set(a.namelist())|set(b.namelist())):
   r['items'][k]=[digest(z.read(k))if k in z.namelist()else None for z in (a,b)]
  r['changes']=[k for k,(x,y)in r['items'].items() if x!=y]
  d1,d2=[json.loads(z.read('课堂索引.json'))for z in (a,b)]
  r['versions']=[j['version']for j in (d1,d2)]
  r['indexDelta']=[dict(before=v,after=w)for v,w in zip(d1['entries'],d2['entries'])if v!=w]
  q1,q2=[parse(z.read('课程总表.html'),'id="data">')for z in (a,b)]
  c,d=[{u['id']:u for u in q.pop('assets')}for q in (q1,q2)]
  r['courseDelta']={k:{j:[v.get(j),d[k].get(j)]for j in v.keys()|d[k].keys() if v.get(j)!=d[k].get(j)}for k,v in c.items() if v!=d[k]}
  r['courseRemainingChanges']=[k for k in q1 if q1[k]!=q2[k]]
  for k in b.namelist():
   if k.endswith('.html') and (k.startswith('演示/')or re.fullmatch('课件/V[0-9]+.html',k)):
    raw=b.read(k);p=parse(raw,'<script id="visual-data" type="application/json">')
    id=p['asset']['id'];v=md['materials'][id]
    need(digest(raw)==v['sha256'],'独立服务输出不同 '+k)
    r['scripts'][id]=dict(file=k,sha256=digest(raw),MCP=v['file'],images=sorted(p['images']))
    selected[id]=(k,raw,'解压 HTML')
  deck='课件/互动课件.html';q=parse(b.read(deck),'<script id="source" type="application/json">')
  t=[base64.b64decode(k,validate=True)for k in q['template']]
  for n,s in q['entries'].items():
   v=base64.b64decode(s,validate=True);k=json.loads(v)['asset']['id'];raw=t[0]+v+t[1]
   need(digest(raw)==md['materials'][k]['sha256'],'课件嵌入的内容与导出不同 '+k)
   r['inline'][k]=dict(file=deck,entry=n,sha256=digest(raw),printedCompanion=k in selected)
   if k not in selected:selected[k]=('embedded/'+n+'.html',raw,'互动课件内嵌项 '+n+' 还原')
  need(set(selected)==set(md['materials']),'独立输出与实际资源不齐')
  r['amounts']=dict(members=len(b.namelist()),standalone=len(r['scripts']),inline=len(r['inline']),unique=len(selected),imageReferences=sum(len(v['images'])for v in md['materials'].values()))
  save(folder/'delta.json',r)
 print('ZIP 内容和独立 MCP 文件校验完成',r['amounts'],flush=True)
 return md,selected
def visit(root,old,new):
 md,selected=compare(root,old,new)
 out=root/'classroom/pages';out.mkdir()
 r=dict(start=now(),script=sha(Path(__file__)),external=[],errors=[],checks=[],build=md['stamp'],zip=sha(new),protocol='file',environment=platform.system(),viewport=[1366,768])
 with sync_playwright()as pw,tempfile.TemporaryDirectory(dir=out)as tmp:
  b=pw.firefox.launch(headless=True);r['browser']='Firefox '+b.version
  for n,(id,(file,raw,kind))in enumerate(selected.items(),1):
   f=Path(tmp)/file;need(f.resolve().is_relative_to(Path(tmp).resolve()),'路径异常');f.parent.mkdir(exist_ok=True,parents=True);f.write_bytes(raw)
   v=md['materials'][id];need(sha(f)==v['sha256'],'临时文件变更')
   p=b.new_page(offline=True,has_touch=True,locale='zh-CN',viewport=dict(width=1366,height=768));p.set_default_timeout(12000)
   p.on('request',lambda req:r['external'].append(req.url[:90])if req.url.startswith(('http:','https:'))else None)
   p.on('pageerror',lambda err:r['errors'].append(type(err).__name__))
   url=f.resolve().as_uri();p.goto(url);p.wait_for_selector('main[data-visual]')
   q=p.locator('#modal[open]')
   def tap(a):
    scope=q if q.count() else p
    scope.locator('[data-act="'+a+'"]:visible').first.tap()
    p.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r(1))))')
   def snap(s):
    path=out/(str(n).zfill(2)+'-'+s+'.jpg');p.screenshot(path=path,type='jpeg',quality=58);return path.name
   def links(base):return base.locator('[data-act^="source:"]:visible,[data-act^="page:"]:visible').evaluate_all('es=>es.map(e=>[e.dataset.act,e.innerText])')
   def inspect(group,act,caption,container=None):
    direct=act.startswith('page:')
    if direct:
     _,book,num=act.split(':');k='B'+str(int(book)+1)+'-P'+num
    else:k=act.split(':',1)[1]
    ref=md['sources'].get(k);known=k in v['images'];prior=p.locator('main').get_attribute('data-visual')
    x=dict(group=group,key=k,act=act,label=caption,embedded=known,sourceID=prior)
    if container:tap(container)
    tap(act);x['title']=q.inner_text()[:230];x['images']=q.locator('img').count()
    if x['images']:
     im=q.locator('img').first;im.evaluate('i=>i.decode()')
     x['imageSHA']=digest(decode(im.get_attribute('src')));x['pixels']=im.evaluate('i=>[i.naturalWidth,i.naturalHeight]')
    x['matched']=bool(known and ref and x['images']==1 and x.get('imageSHA')==v['images'][k]==ref['sha256'] and 'PDF第'+str(ref['pdf'])+'页'in re.sub(r'\s+','',x['title']) and '定位' not in caption)
    if not x['matched']or (group=='模型说明'and k=='B3-P120') or (group=='教学参考' and k==v['primary']and n in (1,2,3,4,5)):
     x['image']=snap(group+'-'+k)
    tap('close')
    x['returned']=p.url==url and not q.count() and p.locator('main').get_attribute('data-visual')==prior
    d['calls'].append(x);save(out/'actual.json',r)
    if not x['matched']or not x['returned']:print('异常',id,group,k,x['title'][:80],flush=True)
   d=dict(id=id,file=file,sha256=sha(f),kind=kind,offline=p.evaluate('!navigator.onLine'),active=p.locator('main').get_attribute('data-visual'),title=p.title(),calls=[],groups={})
   r['checks'].append(d)
   base=p.locator('main');d['groups']['侧栏']=links(base)
   for act,label in d['groups']['侧栏']:inspect('侧栏',act,label)
   for group,container in [('教学参考','visualGuide'),('模型说明','precipHelp'),('教材依据','orgRefs'),('读图说明','orgDetail'),('模型说明','motionHelp'),('滴定说明','phNote'),('模型说明','sources')]:
    if not p.locator('[data-act="'+container+'"]:visible').count():continue
    tap(container);buttons=links(q)
    d['groups'][group]=buttons
    if group=='教学参考':
     d['guide']=q.inner_text()[:420]
     d['image']=snap('guide')
     d['allRefs']=len(buttons)==len(v['images']) and set(t[0][7:]for t in buttons)==set(v['images'])
    if container=='precipHelp':d['hidden']=snap('help')
    tap('close')
    for act,label in buttons:inspect(group,act,label,container)
   d['passed']=bool(d.get('allRefs')and d['offline'] and d['active']==id and all(s['matched']and s['returned']for s in d['calls']))
   save(out/'actual.json',r)
   print(n,id,len(d['calls']),d['passed'],flush=True);p.close()
  b.close()
 r['finish']=now();r['groups']=dict(Counter(c['group']for v in r['checks']for c in v['calls']))
 save(out/'actual.json',r)
 need(all(d['passed']for d in r['checks'])and not r['external']and not r['errors'],'请人工核对实际异常')
if __name__=='__main__':visit(*(Path(a)for a in sys.argv[1:]))
