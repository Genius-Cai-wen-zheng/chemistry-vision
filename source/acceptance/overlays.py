"""Touch-target and icon collision audit, including new crystals and multi-element specimens."""
from screen import Screen
from evidence import DIST,cmdline,read,Evidence
from checks import require
import json
from collections import defaultdict

GEOMETRY=r"""()=>{
 const rect=e=>{let {x,y,width:w,height:h}=e.getBoundingClientRect();return {x,y,w,h}}
 const visible=e=>e.getClientRects().length && getComputedStyle(e).visibility==='visible'&&getComputedStyle(e).opacity!=='0'
 const collect=css=>[...document.querySelectorAll(css)].filter(visible).map(e=>({text:e.innerText||e.textContent||e.title||e.dataset.act,...rect(e)}))
 const boxes=collect('.legend span,.hint')
 const pads=collect('.anglePad')
 const buttons=collect('.anglePad button,.anglePad small,#tools,#mode button')
 let overlap=[]
 for(const a of boxes)for(const b of buttons){
   const w=Math.min(a.x+a.w,b.x+b.w)-Math.max(a.x,b.x),h=Math.min(a.y+a.h,b.y+b.h)-Math.max(a.y,b.y)
   if(w>1&&h>1)overlap.push({text:a.text,button:b.text,w,h})
 }
 let overflow=[]
 for(const el of document.querySelectorAll('.stage,.screenHead,.detail,.notebox,.counting,.chemTitle,.layerChoice,.sideBody,.legend,.screenArea'))
   if(visible(el)&&el.scrollWidth>el.clientWidth+2)overflow.push([el.className,el.scrollWidth,el.clientWidth])
 let side=document.querySelector('.sideBody')
 return {boxes,pads,overlap,overflow,buttons,side:side?[side.clientHeight,side.scrollHeight,rect(side).y+side.clientHeight]:null}
}"""

def representatives():
    d=read(DIST/'data/models.json');a=read(DIST/'data/library.json')['assets']
    groups=defaultdict(list); solids=[]
    for x in a:
        k=x['id']
        if x['kind']=='solid':solids.append((k,[k]))
        if x['kind']not in ('mol','compare'): continue
        signature=tuple(sorted({p[0]for mid in x.get('parts',[k]) for p in d[mid]['positions']}))
        groups[(x['kind'],signature)].append(k)
    sample=[(max(ids,key=len),ids) for (kind,sig),ids in groups.items()]
    return solids+sorted(sample,key=lambda row:-len(row[1]))

def run(o):
    e=Evidence('overlays',o.out,[DIST/'app.js',DIST/'app.css',DIST/'data/models.json',DIST/'data/library.json'])
    reps=representatives()
    e.data['scope']='所有晶体、分子库与两两比较按元素集合各取一个实际 ID，代表性抽查。同集合其余 ID 不作已实测计。'
    e.data['representatives']=len(reps)
    for w,h in [(1024,600),(1366,768),(1920,1080)]:
        with Screen(e,size=(w,h)) as s:
            suffix='@'+str(w)+'x'+str(h);screens=0
            for k,others in reps:
                d=dict(sameElements=others);proof=None;ok=True
                try:
                    s.route(k)
                    s.p.locator('[data-act="mv:fine"]').evaluate('b=>b.click()')
                    s.settle(2)
                    d.update(s.p.evaluate(GEOMETRY))
                    rows=s.buttons('#mode button,.layerChoice button,.anglePad button')
                    d['smaller']=[r for r in rows if min(r['w'],r['h'])<43.99]
                    require(d['pads'],'没有微调面板')
                    require(not d['overlap'] and not d['overflow'],'图例遮挡或溢出')
                except Exception as exc:
                    ok=False;d['error']=str(exc)
                    print('failed',k,suffix,d.get('overlap'),d.get('overflow'),str(exc)[:65],flush=True)
                if (not ok and screens<5)or k in ['lab/solid/'+t for t in ('BaTiO3','Mg','Si','CO2-dry')]:
                    proof=s.snapshot(k.replace('/','_')+suffix)
                    if not ok:screens+=1
                steps=f'CSS 视口 {w}×{h}，进入 #{k} 打开微调，读出图例和按钮。'
                e.record('overlay/'+k+suffix,'微调按钮和粒子图例互不重叠，关键容器无横向裁切。',d,ok,'P1',steps,proof)
                if k.startswith('lab/solid/'):
                    e.record('44px/'+k+suffix,'晶胞选择、微调和筛选按钮边长不低于 44 CSS px，项目建议。',rows,not d.get('smaller'),'P2',steps,proof)
            e.record('browser/overlays'+suffix,'无外部网络与脚本错误。',dict(errors=s.errors,failed=s.failed,external=s.external),not(s.errors or s.failed or s.external))
            print('checked',suffix,len(reps),flush=True)
    e.save()
if __name__=='__main__':run(cmdline().parse_args())
