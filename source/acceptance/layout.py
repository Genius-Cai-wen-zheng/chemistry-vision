"""Viewport and touch-target measurement in Chromium. These are CSS sizes, not a Seewo test."""
from screen import Screen,CANVAS
from touch import case,same
from evidence import cmdline,DIST,Evidence,dump
from checks import require
import re

SIZES=[(1024,600,1),(1024,576,1),(1024,624,1),(1152,648,1),(1366,768,1),(1280,720,1.5),(1920,1080,1),(1920,1080,2),(3840,2160,1)]
ROUTES=['lab/mol/H2O','lab/mol/H2O/NH3','lab/mol/C6H6','demos/motion','demos/ions','demos/cell','demos/cell/electrolysis',
        'demos/organic/0','demos/organic/125','board/2','board/6']
SEMANTICS={
    'lab/mol/H2O':['H₂O','V形','104.5°'],'lab/mol/H2O/NH3':['H₂O','NH₃','三角锥形','107.3°','106.7°'],
    'lab/mol/C6H6':['C₆H₆','离域','凯库勒'],
    'demos/motion':['微观示意','H₂ + Cl·','HCl + H·'],
    'demos/ions':['微观示意','Ag⁺','Cl⁻','AgCl↓'],
    'demos/cell':['微观示意','Zn','Cu'],
    'demos/cell/electrolysis':['微观示意','熔融 NaCl','Na⁺','Cl⁻'],
    'demos/organic/0':['微观示意','乙烯','乙醇'],
    'demos/organic/125':['微观示意','二肽'],
    'board/6':['Ag⁺','Cl⁻','AgCl↓']
}
GEOM=r"""()=>{
const rect=e=>{let {x,y,width:w,height:h}=e.getBoundingClientRect();return {x,y,w,h}}
const visible=b=>b.getClientRects().length
const select=k=>[...document.querySelectorAll(k)].filter(visible)
const buttons=select('header button,.anglePad button,.screenHead button,.zoom button,#tools button,.dFoot button,.orgModelTools button,.orgTitle button,.demoHead button,.boardEntry button,#steps button,.trajSlider button,#measured button')
  .filter(b=>!b.disabled).map(b=>{
     let r=rect(b);let x=r.x+r.w/2,y=r.y+r.h/2;
     return {action:b.dataset.act,text:b.innerText||b.title,...r,hit:b.contains(document.elementFromPoint(x,y)),
      inside:r.x>=-.75&&r.y>=-.75&&r.x+r.w<=innerWidth+.75&&r.y+r.h<=innerHeight+.75}
  })
const overlap=(b,v)=>Math.min(v.x+v.w,b.x+b.w)-Math.max(b.x,v.x)>.1&&Math.min(v.y+v.h,b.y+b.h)-Math.max(b.y,v.y)>.1
let canvases=[]
for(const cv of select('.viewport canvas:first-child')){
 let r=rect(cv),c=document.createElement('canvas')
 c.width=320;c.height=200
 const ctx=c.getContext('2d',{willReadFrequently:true});ctx.drawImage(cv,0,0,c.width,c.height)
 const pix=ctx.getImageData(0,0,320,200).data
 const overlays=select('.anglePad,#tools,.zoom,.legend,.hint,.orgModelTools,.dFoot,.trajSlider,#measured,.screenHead button').map(e=>({name:e.className||e.id,...rect(e)})).filter(o=>overlap(o,r))
 let covered=0,total=0,covering={}
 for(let i=0;i<pix.length;i+=4){
   if(pix[i+3]<100)continue
   total++
   let x=r.x+((i/4)%320+.5)*r.w/320,y=r.y+(Math.floor(i/1280)+.5)*r.h/200
   for(const o of overlays)if(x>=o.x&&x<=o.x+o.w&&y>=o.y&&y<=o.y+o.h){
      covering[o.name]=(covering[o.name]||0)+1;covered++;break
   }
 }
 canvases.push({...r,total,covered,covering,overlays})
}
return {viewport:[innerWidth,innerHeight],dpr:devicePixelRatio,buttons,canvases,
 pads:select('.anglePad').map(rect),overflow:select('main,.stage,.dGrid,.demoDisplay,.screenHead,.dFoot,#tools,.orgTitle,.orgPath,.bigEq,.blackInner,#steps,.orgStage').filter(e=>e.scrollWidth-e.clientWidth>4).map(e=>[e.className||e.id,e.scrollWidth-e.clientWidth]),
 formulas:select('.chemTitle,.mixEq,.bigEq,.orgTitle,.dTitle').map(b=>({text:b.innerText,fontSize:getComputedStyle(b).fontSize,...rect(b)}))}
}"""

def run(o):
    e=Evidence('layout',o.out,[DIST/'app.js',DIST/'app.css',DIST/'index.html'])
    sessions=[]
    for w,h,dpr in SIZES:
        with Screen(e,size=(w,h),dpr=dpr) as s:
            s.route('lab/mol/CH4')
            tag=f'{w}x{h}@{dpr}'
            for k in ROUTES:
                name=tag+'-'+k.replace('/','_')
                steps='将浏览器 CSS 视口设为 '+tag+'，进入 #'+k+'，需要时打开微调或核对步骤。'
                with case(s,k+'@'+tag,'P1',steps,'主要画布有内容，操作按钮可见可点，默认姿态没有面板覆盖，关键标记或角标齐全。',
                         name if (dpr==1 and w in (1024,1366)) or (k=='lab/mol/H2O/NH3'and w!=3840) else None) as d:
                    s.route(k)
                    if k.startswith('lab/'):s.tap('mv:fine')
                    if k.startswith('board/'):s.tap('bstep:2')
                    s.settle(3);d.update(s.p.evaluate(GEOM));body=s.body()
                    d['missing']=[txt for txt in SEMANTICS.get(k,[])if txt not in body]
                    require(d['viewport']==[w,h] and d['dpr']==dpr,'未设定所需视口')
                    require(not d['missing'],'缺少关键文字 '+str(d['missing']))
                    require(not d['overflow'],'横向溢出 '+str(d['overflow']))
                    require(all(v['total']>25 and not v['covered'] for v in d['canvases']),'画布为空或模型被遮挡')
                    if k.startswith('lab/'):
                        require(len(d['pads'])==len(d['canvases'])==(2 if k.endswith('/NH3') else 1),'微调按钮或画布数量错误')
                        d['padGap']=[round(pad['y']-canvas['y']-canvas['h'],2)for pad,canvas in zip(d['pads'],d['canvases'])]
                        require(min(d['padGap'])>=-.5,'微调与画布重叠')
                    missing=[b['action']for b in d['buttons'] if not b['hit']or not b['inside']]
                    require(not missing,'按钮无法命中或裁切 '+str(missing))
                if 'buttons'in d:
                    small=[b for b in d['buttons']if min(b['w'],b['h'])<43.99]
                    e.record('44px/'+k+'@'+tag,'主要按钮至少 44 CSS px（项目建议）。',dict(n=len(d['buttons']),smaller=small),
                           not small,'P2',steps)
            print('checked',tag,flush=True)
            e.record('OFFLINE/'+tag,'视口切换中无脚本、网络异常。',dict(errors=s.errors,failed=s.failed,external=s.external),not(s.errors or s.failed or s.external))
        sessions.append(dict(viewport=tag,network=e.data['network']))
    e.data['sessions']=sessions
    with Screen(e) as s:
        with case(s,'BUTTONS/motion','P1','碰撞页按四方向、缩放、切换碰撞区，再复原。','按钮无需双指即可调整，复原回到同一初始画面。') as d:
            s.route('demos/motion')
            # The default head-on path lies precisely on the horizontal rotation
            # axis. Use a tilted collision for a visually observable vertical nudge.
            s.tap('trajectory:1');a=s.view();d['initial']=a;last=a
            for op in ['left','up','right','down','plus','minus']:
                s.tap('trajView:'+op);d[op]=s.view();require(not same(last,d[op]),'碰撞按钮无响应 '+op);last=d[op]
            s.tap('trajPivot');d['pivot']=s.view();s.tap('trajReset');d['reset']=s.view()
            require(not same(a,d['pivot']) and same(a,d['reset']),'碰撞区与复原按钮错误')
        with case(s,'BUTTONS/organic','P1','乙烯加水页面点旋转、暂停、放大、缩小、复位。','有机分子演示能通过按钮旋转、缩放并复位。') as d:
            s.route('demos/organic/0');a=s.view();d['initial']=a
            s.tap('orgSpin');s.settle(6);s.tap('orgSpin');d['rotated']=s.view()
            s.tap('orgZoom:plus');d['zoom']=s.view();s.tap('orgZoom:minus');d['minus']=s.view()
            s.tap('orgHome');d['reset']=s.view()
            require(not same(a,d['rotated']) and d['zoom']['pixels']>1.1*d['minus']['pixels'] and same(a,d['reset']),'旋转、缩放或复位无效')
        e.record('OFFLINE/network','调整视口和切换过程中无脚本、网络异常。',dict(errors=s.errors,failed=s.failed,external=s.external),not(s.errors or s.failed or s.external))
    e.save()
if __name__=='__main__':run(cmdline().parse_args())
