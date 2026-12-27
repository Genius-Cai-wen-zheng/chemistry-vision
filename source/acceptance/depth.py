"""Black-box, instrumented drawing and ray-occlusion checks of the actual lab.
No production source edits. Capture graphics API calls, compare independent rays
and use actual model-view coordinates for distance checks.
"""
from pathlib import Path
import math,json,collections
import numpy as np
from evidence import SRC,DIST,cmdline,read,dump,Evidence
from checks import require,geometry
from screen import Screen
from touch import case,same

INSTRUMENT=r"""(()=>{
 const stores=new WeakMap(),names=new WeakMap()
 function log(c){
   if(!stores.has(c))stores.set(c,{calls:{},draws:[]})
   return stores.get(c)
 }
 function bump(c,n){const q=log(c);q.calls[n]=(q.calls[n]||0)+1}
 const proto=CanvasRenderingContext2D.prototype
 for(const f of ['drawImage','arc','createRadialGradient','putImageData','fillRect']){
   const old=proto[f];proto[f]=function(...args){bump(this.canvas,f);return old.apply(this,args)}
 }
 const glp=window.WebGL2RenderingContext?.prototype
 if(glp){
  for(const f of ['drawElements','drawArrays','drawElementsInstanced','drawArraysInstanced','getUniformLocation','uniformMatrix4fv']){
   const old=glp[f];glp[f]=function(...args){
     const result=old.apply(this,args),q=log(this.canvas)
     if(f==='getUniformLocation'){
       if(result)names.set(result,args[1])
     }else if(f==='uniformMatrix4fv'){
       const n=names.get(args[0]);if(n==='modelViewMatrix'||n==='projectionMatrix')q[n]=Array.from(args[2])
     }else{
       bump(this.canvas,f)
       if(q.draws.length>=450)q.draws.splice(0,100)
       q.draws.push({op:f,mode:args[0],n:args[f.includes('Elements')?1:2],depth:this.isEnabled(this.DEPTH_TEST),
        write:this.getParameter(this.DEPTH_WRITEMASK),matrix:q.modelViewMatrix,projection:q.projectionMatrix})
     }
     return result
   }
  }
 }
 window._traceCanvas=(x,fresh=false)=>{
   const q=stores.get(x)||{calls:{},draws:[]}
   const res={size:[x.width,x.height],calls:q.calls,draws:q.draws,engine:x.parentElement?.dataset.engine,
     pipeline:x.parentElement?.dataset.pipeline,projection:x.parentElement?.dataset.projection}
   if(fresh){q.calls={};q.draws=[]}
   return res
 }
})()"""

CENTER=r"""()=>{
 const cv=document.querySelector('.viewport canvas'),c=document.createElement('canvas')
 c.width=cv.width;c.height=cv.height;let ctx=c.getContext('2d')
 ctx.drawImage(cv,0,0);let pix=ctx.getImageData((c.width-3)/2,(c.height-3)/2,3,3).data
 return Array.from({length:4},(_,i)=>Math.round(pix.filter((q,j)=>j%4===i).reduce((x,y)=>x+y,0)/9))
}"""
EQUAL_RADII=r"""()=>{
 const cv=document.querySelector('.viewport canvas'),c=document.createElement('canvas')
 c.width=cv.width;c.height=cv.height;let ctx=c.getContext('2d')
 ctx.drawImage(cv,0,0);let pix=ctx.getImageData(0,0,c.width,c.height).data
 const heights=[0,0]
 for(let x=0;x<c.width;x++){
   let h=0;for(let y=0;y<c.height;y++)if(pix[4*(x+c.width*y)+3]>127)h++
   const k=Number(x>=c.width/2);heights[k]=Math.max(h,heights[k])
 }
 return heights
}"""
THUMBS=r"""()=>{
 const all=[...document.querySelectorAll('.tile')].filter(t=>t.getBoundingClientRect().left<innerWidth&&t.getBoundingClientRect().right>0)
 return all.map(t=>{let el=t.querySelector('img,canvas');const tag=el?.tagName
 if(tag==='CANVAS'){const a=_traceCanvas(el);delete a.draws;return {id:t.dataset.act,tag,...a}}
 return {id:t.dataset.act,tag,source:el?.src?.slice(0,22),size:[el?.naturalWidth,el?.naturalHeight]}})
}"""
def trace(s,reset=False):
    return s.p.evaluate("b=>_traceCanvas(document.querySelector('.viewport canvas'),b)",reset)

def library(s):
    s.route('lab/mol/H2O');s.settle(5)
    with case(s,'thumbnail/library','P1','进入水模型，核对页底缩略栏实际绘制调用，再打开模型库。','可见缩略图从当前三维模型几何渲染，无预载角度贴图。','library') as d:
        d['bar']=s.p.evaluate(THUMBS)
        s.tap('lib');s.settle(5)
        d['dialog']=s.p.evaluate(THUMBS.replace("'.tile'","'.libgrid .libitem'").replace(' return all.map',' return all.slice(0,10).map'))
        d['count']=s.p.locator('.libgrid .libitem').count()
        d['proof']=s.snapshot('thumbnail-dialog')
        s.tap('close');s.settle(2)
        for key in ('bar','dialog'):
            require(len(d[key])>=4 and all(v.get('tag')=='CANVAS'for v in d[key][:4]),'分子库仍用静态 img 缩略图 '+key)
            require(all(v.get('calls',{}).get('putImageData',0)>0 or v.get('calls',{}).get('drawElements',0)>0 for v in d[key][:4]),
                    '缩略图未观察到逐像素写入或三维绘制调用 '+key)

def rays(s):
    s.route('lab/mol/HCl');s.tap('style:space');s.settle(4)
    d0={'initialTrace':trace(s,True)};s.e.data.update(reference=d0)
    # HCl is centered on the midpoint. Default pose is extrinsic Y=1.35 rad,
    # then Z=-0.06 rad. Rotations are in the view frame, -15 degrees per nudge.
    for i in [0,2,5,12,17]:
        if i==2:s.tap('mv:fine')
        if i>0:
            # Count precisely the public 15 degree buttons, never altering app state.
            old={2:0,5:2,12:5,17:12}[i]
            for _ in range(i-old):s.tap('rotateStep:0:left')
        with case(s,f'occlusion/HCl/{15*i}','P0','氯化氢比例模型，左转 '+str(i)+' 次。读取画布中心颜色并点按中心。','中心视线的前景球、画面颜色及点击识别同一原子。','HCl-'+str(i))as d:
            s.settle(3);x,y,w,h=s.area()
            raw=read(DIST/'data/models.json')['lab/mol/HCl']['positions']
            distance=math.dist(raw[0][1:],raw[1][1:])
            t=math.pi*i/12
            z=distance*.5*(math.cos(1.35)*math.cos(t)+math.sin(1.35)*math.cos(.06)*math.sin(t))
            side2=distance**2/4-z**2
            hit={'Cl':-z+math.sqrt(1.75**2-side2),'H':z+math.sqrt(1.20**2-side2)}
            expect=max(hit,key=hit.get)
            pixel=s.p.evaluate(CENTER);red,green,blue,alpha=pixel
            visible='Cl' if green-red>=20 and green-blue>=14 else 'H' if max(pixel[:3])-min(pixel[:3])<27 else 'unknown'
            s.p.touchscreen.tap(x,y);s.settle()
            note=s.p.locator('#notify').inner_text()
            pick='Cl'if '氯原子'in note else 'H'if '氢原子'in note else 'unknown'
            d.update(model='lab/mol/HCl',centerCSS=[x,y],gapA=distance,rayDepthA=hit,expected=expect,meanRGBA=pixel,visible=visible,picked=pick,note=note)
            require(alpha>250 and expect==visible==pick,'画面遮挡、理论射线或点选不一致')
    s.tap('mv:reset')
def world(s):
    for key in ['H2O','NH3','CH4','CO2','C6H6']:
        k='lab/mol/'+key;s.route(k);s.settle(4)
        with case(s,'rotate/'+key,'P0','从初态进行两次反向非标准角度斜拖，观察实际画布、图形接口和模型视图矩阵。','姿态连续变化。WebGL 的刚性变换保持键长、键角及平面关系。CPU 回退执行像素级深度渲染。','rotated-'+key)as d:
            src=read(DIST/'data/models.json')[k]
            start=s.view();trace(s,True);x,y,w,h=s.area();d['initial']=start
            s.touch('Start',[(1,x,y)])
            d['rolling']=[]
            for u,v in [(22,15),(35,18),(49,37),(64,46),(77,44),(89,42),(57,71),(29,92),(8,45),(-19,23)]:
                s.touch('Move',[(1,x+u,y+v)]);d['rolling'].append(s.view())
            s.touch('End');s.settle(3)
            d['uniqueFrames']=len({v['hash']for v in d['rolling']})
            require(d['uniqueFrames']>=8 and all(v['pixels']>75 for v in d['rolling']),'拖动不连续或黑屏')
            trace(s,True);s.tap('mv:plus');s.settle(4)
            q=trace(s,True);d['calls']=q['calls'];d['pipeline']=q.get('pipeline')
            require(q['engine']==s.engine,'引擎与请求不同')
            if s.engine=='WebGL':
                draws=q['draws'];require(draws and all(a['depth'] and a['write']for a in draws),'深度测试或深度写入关闭')
                d['count']=len(draws)
                largest=max(t['n']for t in draws)
                balls=[t for t in draws if t['n']==largest and t['mode']==4][-len(src['positions']):]
                d['trianglesPerSphere']=largest/3
                require(len(balls)==len(src['positions']) and largest>=300,'三维球面网格数量不符')
                centers=[];distortion=0
                for t in balls:
                    F=np.array(t['matrix']).reshape((4,4),order='F')
                    scales=np.linalg.svd(F[:3,:3],compute_uv=False)
                    distortion=max(distortion,float(max(scales)/min(scales)-1))
                    centers.append(F[:3,3])
                d['maxAnisotropy']=distortion
                d['modelViewCenters']=[[v[0],*p.tolist()]for v,p in zip(src['positions'],centers)]
                d['geometry']=geometry(key,d['modelViewCenters'],'Å')
                require(distortion<1e-4,'球面发生单轴非均匀形变')
            else:
                require(q['calls'].get('putImageData',0)>0 and q.get('pipeline')=='raycast-zbuffer','未观察到逐像素深度渲染')
            s.tap('mv:minus')
        s.tap('mv:reset')
def projection(s):
    s.route('lab/mol/Cl2');s.tap('mv:fine');s.tap('rotateStep:0:left');s.tap('rotateStep:0:left');s.settle(3)
    with case(s,'projection/Cl2','P1','Cl₂ 球棍向左转 30°，切换透视→正交→透视。','两个同半径球在透视中近大远小，正交中等大，切回后视角恢复。','projection')as d:
        for j,mode in enumerate(('perspective','orthographic','perspective')):
            if j:s.tap('mv:projection')
            s.settle(3);tr=trace(s,True)
            ext=s.p.evaluate(EQUAL_RADII)
            q=dict(diametersPx=ext,mode=tr.get('projection'),observedRatio=max(ext)/max(1,min(ext)),
                screenshot=s.snapshot('Cl2-'+str(j)))
            if s.engine=='WebGL' and tr['draws']:
                mat=tr['draws'][-1]['projection'];q['projectionMatrix']=mat
            d[str(j)]=q
            require(min(ext)>35 and q['mode']==mode,'投影模式或模型尺寸错误')
            if mode=='perspective':require(q['observedRatio']>1.015,'透视远近没有可辨尺寸差异')
            else:require(abs(ext[0]-ext[1])<=2,'正交同半径球大小不同')
        require(d['0']['diametersPx']==d['2']['diametersPx'],'重新切换后尺寸异常')
def run(o):
    e=Evidence('depth-'+o.engine.lower(),o.out,[DIST/'app.js',DIST/'app.css',DIST/'data/models.json',SRC/'render3d.js'])
    e.data['scope']='浏览器内记录图形接口，不修改产品源文件。屏幕采样仅验证遮挡和投影。物理长度来自模型坐标或 WebGL 模型视图矩阵，不从画面反推。'
    with Screen(e,o.engine) as s:
        s.p.add_init_script(INSTRUMENT)
        library(s);rays(s);world(s);projection(s)
        e.record('network','图形操作无脚本异常或外部资源。',dict(errors=s.errors,external=s.external,failed=s.failed),
            not(s.errors or s.external or s.failed))
    e.save()
if __name__=='__main__':
    p=cmdline();p.add_argument('--engine',choices=['Canvas','WebGL','Auto','Software'],default='Canvas');run(p.parse_args())
