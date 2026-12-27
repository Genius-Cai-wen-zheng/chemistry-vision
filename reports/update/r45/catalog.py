"""Trace the two classroom ZIPs to every changed file and click page links in the actual course catalog."""
from pathlib import Path
import json,re,tempfile,sys
from zipfile import ZipFile
from playwright.sync_api import sync_playwright
from export import IDS,read,save,sha,need,now,digest

PAGE='课程总表.html'
def parse(b):
 before,b=b.split(b'id="data">',1)
 raw,after=b.split(b'</script>',1)
 return json.loads(raw),digest(before+after)
def diff(a,b):
 need(a.keys()==b.keys(),'字段有增删')
 return {k:[a[k],b[k]]for k in a if a[k]!=b[k]}
def run(root,old,cur):
 source=read(root/'classroom/delta.json');meta=read(root/'new/export.json')
 d=root/'classroom/catalog';d.mkdir()
 r=dict(start=now(),script=sha(Path(__file__)),book=PAGE,external=[],errors=[],comparisons={},cases=[])
 with ZipFile(old)as a,ZipFile(cur)as b:
  need(sha(old)==source['beforeSHA'] and sha(cur)==source['afterSHA'],'ZIP 指纹变化')
  r['before']=sha(old);r['after']=sha(cur)
  for s in ('00-打开化学视界.html','三维/ChemistryVision-3D.html','三维/使用前请读.txt','课堂索引.json'):
   r['comparisons'][s]=a.read(s).replace(source['beforeBuild']['build'].encode(),source['afterBuild']['build'].encode())==b.read(s)
  r['comparisons']['三维/catalog.json']=a.read('三维/catalog.json').replace(source['beforeBuild']['build'].encode(),source['afterBuild']['build'].encode()).replace(digest(a.read('三维/ChemistryVision-3D.html')).encode(),digest(b.read('三维/ChemistryVision-3D.html')).encode())==b.read('三维/catalog.json')
  raw=[a.read(PAGE),b.read(PAGE)]
  (x,s),(y,t)=[parse(v)for v in raw];r['comparisons']['courseProgram']=s==t
  changes=diff({v['id']:v for v in x.pop('assets')},{v['id']:v for v in y.pop('assets')})
  r['changedAssets']={k:diff(*v) for k,v in changes.items()}
  r['stamps']=[x.pop('stamp'),y.pop('stamp')]
  stamp=r['stamps'][1]
  r['comparisons']['otherFields']=x==y
  r['comparisons']['source']=all(stamp[tag]==meta['files'][file] for tag,file in [('appSHA','dist/app.js'),('librarySHA','dist/data/library.json'),('databaseSHA','dist/data/chemistry.sqlite')])
  r['comparisons']['ions']=digest(a.read('演示/01-氯化银沉淀.html'))==digest(b.read('演示/01-氯化银沉淀.html'))==meta['materials'][IDS[0]]['sha256']
  need(set(changes)==set(IDS[1:])and all(list(v)==['additional'] and v['additional'][0]+['B3-P25']==v['additional'][1]for v in r['changedAssets'].values()),'有其他资源变更')
  need(all(r['comparisons'].values()),'需人工核对其他变更')
 save(d/'comparison.json',r)
 with sync_playwright() as pw, tempfile.TemporaryDirectory(dir=d)as tmp:
  b=pw.firefox.launch(headless=True);r['browser']='Firefox '+b.version
  for i,v in enumerate(raw):
   prefix=['fc4b7641','ba912344'][i];f=Path(tmp)/(prefix+'.html');f.write_bytes(v)
   p=b.new_page(offline=True,has_touch=True,locale='zh-CN',viewport=dict(width=1366,height=768));p.set_default_timeout(10000)
   p.on('request',lambda req:r['external'].append(req.url[:90])if req.url.startswith(('http:','https:'))else None)
   p.on('pageerror',lambda err:r['errors'].append(type(err).__name__))
   p.goto(f.resolve().as_uri());p.locator('[data-type=assets]').tap()
   for j,id in enumerate(IDS):
    m=meta['materials'][id];name=m['name'];p.locator('#query').fill(id)
    p.wait_for_timeout(290);p.locator('#hits button').filter(has_text=name).first.tap()
    panel=p.locator('#info');text=panel.inner_text()
    labels=panel.locator('button[data-ref] b').all_inner_texts()
    want=[m['primary']]+[k for k in m['additional']if i or k!='B3-P25']
    row=dict(zip=prefix,file=PAGE,asset=id,expected=want,item=name,offline=p.evaluate('!navigator.onLine'),labels=labels,summary=text[:420],clicks=[])
    r['cases'].append(row);save(d/'comparison.json',r)
    for k in want:
     book,n=map(int,re.findall('[0-9]+',k));label=('必修一' if book==1 else '选择性必修 1')+f' · 纸书 {n} 页 · PDF {n+6} 页'
     ref=panel.locator('button[data-ref]').filter(has=p.get_by_text(label,exact=True)).first
     ref.scroll_into_view_if_needed()
     if k in ('B3-P25','B1-P58')or k==want[-1]:
      row['image']=prefix+'-'+str(j)+'-links.jpg';p.screenshot(path=d/row['image'],type='jpeg',quality=64)
     ref.tap();p.wait_for_timeout(125)
     text=panel.inner_text();q=dict(source=k,caption=label,content=text[:370],tab=p.locator('[data-type=pages]').get_attribute('aria-pressed'))
     q['matched']=q['tab']=='true'and k in text and str(n+6)in text
     if k=='B3-P25' or k=='B1-P58':
      q['image']=prefix+'-'+str(j)+'-'+k+'.jpg';p.screenshot(path=d/q['image'],type='jpeg',quality=65)
     p.locator('#back').tap();q['returned']=id in panel.inner_text()and p.locator('[data-type=assets]').get_attribute('aria-pressed')=='true'
     row['clicks'].append(q);save(d/'comparison.json',r)
    row['ok']=all(c['matched'] and c['returned']for c in row['clicks']) and row['offline'] and all(x in labels for x in [c['caption'] for c in row['clicks']])
    print(prefix,id,want,row['ok'],flush=True)
   p.close()
  b.close()
 r['finish']=now();save(d/'comparison.json',r)
 need(all(c['ok']for c in r['cases']) and not r['external'] and not r['errors'],'课程总表显示需核对')
if __name__=='__main__':run(*(Path(a)for a in sys.argv[1:]))
