"""Verify adaptive sphere resolution by examining real WebGL calls, not screenshots."""
import math
from collections import Counter
import numpy as np
from scipy.spatial.distance import pdist
from evidence import SRC,DIST,Evidence,cmdline,read
from checks import require,geometry,BASIS
from screen import Screen
from depth import INSTRUMENT,trace
from touch import case

# Construction dimensions before any fullscreen, toolbar or pose changes.
MEASURE=r"""(()=>{
 const proto=HTMLCanvasElement.prototype,get=proto.getContext
 proto.getContext=function(name,...args){
   let gl=get.call(this,name,...args)
   if(gl && name==='webgl2' && !this.initialMeshBox && this.parentElement){
     this.initialMeshBox=[this.parentElement.clientWidth,this.parentElement.clientHeight,devicePixelRatio]
   }
   return gl
 }
})()"""
RADIUS={'ball':{'H':.294,'O':.426,'C':.467,'N':.446,'Cl':.52},'space':{'H':1.2,'O':1.52,'N':1.55,'C':1.7,'Cl':1.75}}
def predict(dims,points,radii):
    w,h,dpr=dims;span=min(max(min(w,h)*min(dpr,2),880),2160)
    p=np.array(points);u=p-(p.min(axis=0)+p.max(axis=0))/2;lengths=np.linalg.norm(u,axis=1)
    radius=max(lengths+radii)
    R=max(.46*span*radii/(radius-lengths/3.65))
    n=max(20,min(96,4*math.ceil(math.sqrt(20*R)/4)))
    m=2*math.ceil(n*.625/2)
    return dict(span=span,projectedRadiusBoundPx=float(R),longitude=n,latitude=m,
                triangleCount=2*n*(m-1),maxChordErrorPx=float(R*(1-math.cos(math.pi/n))))
def run(o):
    e=Evidence('mesh',o.out,[DIST/'app.js',DIST/'app.css',DIST/'data/models.json',SRC/'render3d.js'])
    source=read(DIST/'data/models.json');numbers=[];sessions=[]
    e.data['scope']='根据实际构造时 CSS 视口与设备像素比测得采样档位。记录真实 drawElements 的三角索引与模型视图矩阵。仅审查指定场景和相机状态。'
    for w,h,dpr,examples in [
        (1024,600,1,[('H2O','ball'),('CH4','ball'),('NH3','ball'),('CO2','ball'),('C6H6','ball'),('C60','ball'),('HCl','space'),('motion','trajectory')]),
        (1920,1080,1.75,[('H2O','ball'),('C6H6','ball')]),
        (2048,1600,2.25,[('H2O','ball'),('HCl','space')])
    ]:
        tag=f'{w}x{h}@{dpr}'
        with Screen(e,engine='WebGL',size=(w,h),dpr=dpr) as s:
            s.p.add_init_script(INSTRUMENT);s.p.add_init_script(MEASURE)
            for key,style in examples:
                motion=key=='motion';route='demos/motion'if motion else 'lab/mol/'+key
                test=route+'/'+style+'@'+tag
                with case(s,test,'P0','视口 '+tag+'，打开 #'+route+'，选择 '+style+'，观察 WebGL。','同一场景中的球体使用相同采样数。深度开启，矩阵各轴等比例。球心间距与原始模型一致。')as d:
                    s.route(route)
                    if style=='space':s.tap('style:space')
                    s.settle(3)
                    dims=s.p.evaluate('()=>document.querySelector(".viewport canvas").initialMeshBox')
                    d['constructionCSSAndDPR']=dims
                    tr=trace(s,True);d['engine']=tr.get('engine')
                    require(dims and d['engine']=='WebGL','未取得三维画布的构造信息')
                    if motion:
                        n=3;pred={'longitude':64,'latitude':40,'triangleCount':2*64*39}
                    else:
                        rows=source[route]['positions'];n=len(rows)
                        radii=np.array([RADIUS[style][r[0]]for r in rows])
                        pred=predict(dims,[r[1:]for r in rows],radii)
                    d['expected']=pred
                    # A capped 48-segment cylinder has at most 192 triangles.
                    balls=[t for t in tr['draws'] if t['mode']==4 and t['op']=='drawElements' and t['n']>=1560][-n:]
                    d['trianglesPerSphere']=dict(Counter(t['n']//3 for t in balls));d['atoms']=n
                    require(len(balls)==n and all(t['n']==pred['triangleCount']*3 for t in balls),'三角面数或球数与预期不符')
                    require(all(t['depth']and t['write']for t in balls),'深度功能关闭')
                    mats=[np.array(t['matrix']).reshape((4,4),order='F')for t in balls]
                    scales=np.asarray([np.linalg.svd(m[:3,:3],compute_uv=False)for m in mats])
                    d['maxAxisRatio']=float((scales[:,0]/scales[:,2]).max())
                    require(d['maxAxisRatio']<1.00001,'单轴拉伸')
                    if not motion:
                        coords=[m[:3,3]for m in mats]
                        # The display transform may reorder draws by material.
                        # Complete pairwise-distance multisets are invariant to ordering.
                        d['maxDistanceError_A']=float(max(abs(np.sort(pdist(coords))-np.sort(pdist([r[1:]for r in rows])))))
                        d['maxRadiusError_A']=float(max(abs(np.sort(scales[:,0])-np.sort(radii))))
                        require(d['maxDistanceError_A']<2e-5 and d['maxRadiusError_A']<1e-5,'球心或半径不符合原始数据')
                        if key in BASIS:
                            d['world']=geometry(key,[[r[0],*p.tolist()]for r,p in zip(rows,coords)])
                        if key=='H2O':
                            numbers.append(pred['longitude'])
                            s.tap('mv:fine');s.tap('rotateStep:0:left');s.settle()
                            changed=trace(s,True)
                            after=[t for t in changed['draws']if t['mode']==4 and t['n']>=1560][-n:]
                            require(len(after)==n and all(t['n']==pred['triangleCount']*3 for t in after),'旋转时细分改变')
                            d['rotatedIndices']=[t['n']for t in after]
            e.record('mesh/network@'+tag,'无外部网络和脚本错误。',dict(errors=s.errors,failed=s.failed,external=s.external),not(s.errors or s.failed or s.external))
        sessions.append(dict(viewport=tag,network=e.data['network']))
    e.data['sessions']=sessions
    e.record('mesh/levels','水分子的高密度画布使用更高采样数。',numbers,len(numbers)==3 and numbers[0]<numbers[-1],'P2')
    e.save()
if __name__=='__main__':run(cmdline().parse_args())
