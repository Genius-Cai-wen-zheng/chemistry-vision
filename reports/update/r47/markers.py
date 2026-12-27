"""1024×600 and 1366×768 offline touch paths. Distinguish packaged pictures from unavailable cross-topic pages."""
from pathlib import Path
from export import read,sha,digest,decode,need,save,now,IDS
from playwright.sync_api import sync_playwright
import re,sys
JOBS=[
 (0,[], 'B1-P58'),(0,['precipHelp'],'B3-P120'),
 (0,['demoNav:cell'],'B3-P14'),(0,['demoNav:cell','cellExplain'],'B3-P24'),
 (0,['demoNav:cell','cellTab:electrolysis'],'B3-P25'),
 (1,['cellTab:electrolysis'],'B3-P25'),(1,['demoNav:ions'],'B1-P58'),
 (1,['demoNav:ions','precipHelp'],'B3-P120'),(1,['demoNav:balance','eqNote'],'B3-P85'),
 (2,['cellTab:battery'],'B3-P14'),(3,['eqNote'],'B3-P85'),(4,['eInfo'],'B2-P14')]
def run(root):
 md=read(root/'export.json');out=root/'markers';out.mkdir()
 r=dict(start=now(),script=sha(Path(__file__)),build=md['stamp'],external=[],errors=[],checks=[])
 with sync_playwright()as pw:
  b=pw.firefox.launch(headless=True);r['browser']='Firefox '+b.version
  for w,h in [(1024,600),(1366,768)]:
   p=b.new_page(offline=True,has_touch=True,locale='zh-CN',viewport=dict(width=w,height=h));p.set_default_timeout(12000)
   p.on('request',lambda req:r['external'].append(req.url[:90])if req.url.startswith(('http:','https:'))else None)
   p.on('pageerror',lambda err:r['errors'].append(type(err).__name__))
   q=p.locator('#modal[open]')
   def locator(act):return (q if q.count() else p).locator('[data-act="'+act+'"]:visible').first
   def tick():p.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r(1))))')
   def tap(act):locator(act).tap();tick()
   def shot(tag):
    img=name+'-'+tag+'.jpg';p.screenshot(path=out/img,type='jpeg',quality=63);return img
   opened=None
   for n,(i,seq,k)in enumerate(JOBS):
    m=md['materials'][IDS[i]];f=root/'fixtures'/m['file'];name=str(w)+'-'+str(n+1).zfill(2)
    if opened!=i:
     need(sha(f)==m['sha256'],'样本变化')
     p.goto(f.resolve().as_uri());p.wait_for_selector('main[data-visual]');opened=i
    else:tap('initial')
    for act in seq:tap(act)
    bk,paper=map(int,re.findall('[0-9]+',k));target=f'page:{bk-1}:{paper}';el=locator(target)
    el.scroll_into_view_if_needed();tick()
    d=dict(id=name,screen=[w,h],offline=p.evaluate('!navigator.onLine'),file=f.name,resource=IDS[i],active=p.locator('main').get_attribute('data-visual'),steps=seq+[target],key=k,embedded=k in m['images'])
    d['controls']=el.evaluate("""e=>{
     let t=e.getBoundingClientRect(),m=e.querySelector('.pageLocator'),r=m?.getBoundingClientRect(),c=document.elementFromPoint(t.x+t.width/2,t.y+t.height/2);
     return {button:e.innerText,marker:m?.innerText||'',count:e.querySelectorAll('.pageLocator').length,box:[t.x,t.y,t.width,t.height],active:c===e||e.contains(c),markerBox:r&&[r.x,r.y,r.width,r.height],
     markerFits:!r||r.left>=t.left&&r.right<=t.right+0.5&&r.top>=t.top&&r.bottom<=t.bottom+0.5&&r.width>15&&r.height>8,
     overflow:e.scrollWidth-e.clientWidth,mainOverflow:document.documentElement.scrollWidth-innerWidth}
    }""")
    if not d['embedded'] or w==1024:d['before']=shot('before')
    tap(target);d['visible']=q.inner_text()[:200];d['images']=q.locator('img').count()
    if d['images']:
     image=q.locator('img').first;image.evaluate('i=>i.decode()');d['imageSHA']=digest(decode(image.get_attribute('src')))
    if not d['embedded'] and n in (2,4,6):d['after']=shot('after')
    c=d['controls'];fits=c['markerFits'] and min(c['box'][2:])>=43.9 and c['active'] and max(c['overflow'],c['mainOverflow'])<2
    d['targetPass']=bool(fits)
    d['markerPass']= c['count']==(0 if d['embedded']else 1)and (c['marker']=='定位')!=d['embedded']
    ref=md['sources'][k]
    d['resultPass']=('PDF第'+str(ref['pdf'])+'页' in re.sub(r'\s+','',d['visible']))and ((d['images']==1 and d['imageSHA']==ref['sha256']) if d['embedded'] else (not d['images'] and '教材定位'in d['visible']))
    tap('close');tap('initial');d['reset']=p.locator('main').get_attribute('data-visual')==IDS[i] and not q.count()and not p.locator('main .pageLocator:visible').count()
    d['pass']=all(d[t]for t in ['targetPass','markerPass','resultPass','reset','offline'])
    r['checks'].append(d);save(out/'actual.json',r)
    print(name,k,d['pass'],'' if d['pass']else [d['targetPass'],d['markerPass'],d['resultPass'],d['reset'],d['controls']],flush=True)
   p.close()
  b.close()
 r['finish']=now();save(out/'actual.json',r)
if __name__=='__main__':run(Path(sys.argv[1]))
