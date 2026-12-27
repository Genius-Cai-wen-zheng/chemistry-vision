"""Touch, labels and bounds in the actual exportable textbook illustrations."""
import os,json,sys,io
from tools.screens import *
root=Path('work/panelqa')
root.mkdir(exist_ok=True)
check="""() => {
 const issues=[],all=s=>[...document.querySelectorAll(s)],rect=e=>e.getBoundingClientRect()
 for(const el of all('.xh,.x45-body,.x45-main,.x45-side,.x45-stat,.x45-controls,.x45-caption,.x45-note,.xh-nav,.x45-heading,.x45-bottom')){
  const w=el.scrollWidth-el.clientWidth,h=el.scrollHeight-el.clientHeight
  if((w>2||h>2)&&getComputedStyle(el).overflowY!=='auto')issues.push([el.className,'overflow',w,h])
 }
 const svg=document.querySelector('.x45-figure svg')
 const inv=svg.getScreenCTM().inverse()
 const texts=all('.x45-figure text').map(t=>{
  const b=t.getBBox(),m=inv.multiply(t.getScreenCTM())
  const r=[t.textContent,m.a*b.x+m.e,m.d*b.y+m.f,m.a*b.width,m.d*b.height]
  if(r[1]<-1||r[2]<-1||r[1]+r[3]>781||r[2]+r[4]>321)issues.push(['outside',r])
  return r
 })
 for(const [i,[a,x,y,w,h]]of texts.entries()){
  for(let j=0;j<i;j++){
   const [b,u,v,r,s]=texts[j]
   let dx=Math.min(x+w,u+r)-Math.max(x,u),dy=Math.min(y+h,v+s)-Math.max(y,v)
   if(dx>1.5&&dy>1.5)issues.push(['overlap',a,b,Math.ceil(dx),Math.ceil(dy)])
  }
 }
 for(const el of all('.xh button')){
  let r=rect(el)
  if(r.width&&Math.min(r.width,r.height)<43.98)issues.push(['target',el.textContent,r.width,r.height])
 }
 return [issues,document.querySelector('.xh-source')?.dataset.act]
}"""
def run(b,ids,initial,screen):
 w,h=screen
 t=page(b,w,h);errors=[]
 t.on('pageerror',lambda e:errors.append(str(e)))
 t.set_default_timeout(30000)
 result=[]
 for id in ids:
  t.goto(url+'#explore/'+id)
  t.wait_for_function("s=>document.querySelector('main').dataset.visual==='explore/'+s&&document.querySelector('.xh')",arg=id)
  nav=t.locator('.xh-nav span').filter(has_text='/')
  n=int(nav.first.text_content().split('/')[-1])
  steps=json.load(open(Path('dist/data/media')/(initial[id]['key']+'.steps.json')))
  assert n==len(steps),(id,n,len(steps))
  for j in range(n):
   if j:t.locator('[data-step="1"]').tap()
   assert str(j+1)==nav.first.text_content().split('/')[0].strip()
   if not t.locator('.x45-note').is_visible():t.locator('.xh [data-reveal]').tap()
   assert t.locator('.x45-note').is_visible()
   issues,action=t.evaluate(check)
   if issues:print('issue',id,j,w,issues,flush=True)
   data=dict(asset=id,step=j+1,source=action,size=[w,h],issues=issues)
   result.append(data)
   if w==1366 or issues:
    f=root/f'{id}-{j:02d}-{w}.png'
    t.locator('.xh').screenshot(path=str(f))
  t.locator('.xh [data-reset]').tap()
  assert '1 /' in nav.first.text_content() and not t.locator('.x45-note').is_visible()
  t.locator('.x45-figure [data-choose]').last.tap()
  assert '/' in nav.first.text_content()
  print('checked',w,h,id,n,flush=True)
 assert not errors,errors
 t.close()
 return result
if __name__=='__main__':
 ids=sys.argv[1:]or ['x3-mission','x3-methanolcase','x3-sodacase']
 entries={a['id'].split('/')[-1]:a for a in json.load(open('dist/data/library.json'))['assets']}
 tag=ids[0]
 with sync_playwright()as p:
  b=launch(p,False);states=[]
  for size in [(1366,768),(1024,600),(1920,1080),(1280,720)]:
   states+=run(b,ids,entries,size)
   (root/(tag+'.json')).write_text(json.dumps(states,ensure_ascii=False,indent=1))
  b.close()
 print(len(states),'states',sum(bool(x['issues'])for x in states),'issues')
 assert all(not x['issues']for x in states)
