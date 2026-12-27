"""Independent viewport challenge: dual water/ammonia selection, quartz occlusion, labels.
Requires crystal_measure.py WebGL in the same directory and build. All scripts
record actual calls as passive observers. No application variable is modified.
"""
from itertools import combinations
from math import dist
import numpy as np
from scipy.spatial.distance import pdist
from depth import INSTRUMENT
from evidence import SRC,DIST,Evidence,read,cmdline,sha
from checks import require,xyz,angle
from screen import Screen
from touch import case,same
PAIR='lab/mol/H2O/NH3';SOLID='lab/solid/quartz'

TEXT=r"""(()=>{
 const captured=new WeakMap(),pending=new WeakMap()
 const ctx=CanvasRenderingContext2D.prototype
 for(const name of ['clearRect','roundRect','fillText']){
  let fn=ctx[name];ctx[name]=function(...args){
   const ret=fn.apply(this,args),c=this.canvas
   if(!c.classList?.contains('overlay'))return ret
   if(name==='clearRect'){captured.set(c,[]);pending.delete(c)}
   if(name==='roundRect')pending.set(c,args.slice(0,4))
   if(name==='fillText'){
    let [s,x,y]=args,w=this.measureText(s),rc=pending.get(c)||null
    let rect=[x-w.actualBoundingBoxLeft,y-w.actualBoundingBoxAscent,w.actualBoundingBoxLeft+w.actualBoundingBoxRight,w.actualBoundingBoxAscent+w.actualBoundingBoxDescent]
    if(!captured.has(c))captured.set(c,[])
    captured.get(c).push({text:s,glyph:rect,box:rc||rect})
    pending.delete(c)
   }
   return ret
  }
 }
 window._readoutLabels=()=>Array.from(document.querySelectorAll('.viewport canvas.overlay'),e=>({width:e.clientWidth,height:e.clientHeight,labels:captured.get(e)||[]}))
})()"""
def overlay(s,log):
    log['overlay']=s.p.evaluate('_readoutLabels()')
    overlap=[]
    for entry in log['overlay']:
        def intersection(x,y):
            a,b,w,h=x;u,v,r,t=y
            return max(0,min(a+w,u+r)-max(a,u))*max(0,min(b+h,v+t)-max(b,v))
        for a,b in combinations(entry['labels'],2):
            # A later label's background must not cover earlier characters.
            lost=intersection(a['glyph'],b['box'])
            if lost>1:overlap.append([a['text'],b['text'],round(lost,2)])
    log['coveredGlyphBounds_px2']=overlap
    # A hidden label must never turn into an apparent success.
    if 'taps' in log:
        labels=[q for layer in log['overlay'] for q in layer['labels']]
        if len(labels)!=3 or len({q['text']for q in labels})!=3:return False
    return not overlap

def locate(s,index,p):
    layer=s.p.evaluate('i=>_traceCanvas(document.querySelector("#scene"+i+" canvas:first-child"))',index)
    draws=layer['draws'];large=max(t['n']for t in draws);n=len(p)
    balls=[t for t in draws if t['mode']==4 and t['n']==large][-n:]
    require(len(balls)==n and large>250,'原子网格不全')
    uv=[];model=[]
    for item in balls:
        F=np.array(item['matrix']).reshape((4,4),order='F')
        P=np.array(item['projection']).reshape((4,4),order='F')
        q=P@F[:,3];model.append(F[:3,3])
        uv.append([float(.5+.5*q[0]/q[3]),float(.5-.5*q[1]/q[3])])
    require(max(abs(pdist(p)-pdist(model)))<1e-5,'球心与分子坐标不符')
    return uv

def tap(s,index,point):
    x,y,w,h=s.area('#scene'+str(index)+' canvas:first-child')
    a=x+(point[0]-.5)*w;b=y+(point[1]-.5)*h
    hit=s.p.evaluate('''([x,y])=>{let node=document.elementFromPoint(x,y)
      let c=document.querySelector('#measured').getBoundingClientRect()
      return {x,y,hit:node?.tagName,id:node?.closest('.viewport,#measured')?.id||null,readout:[c.left,c.top,c.width,c.height]}}''',[a,b])
    s.p.touchscreen.tap(a,b);s.settle(3)
    hit['result']=s.p.locator('#measured').inner_text()
    return hit

def quartz(s,previous):
    s.route(SOLID);s.tap('repeat:3');s.tap('mv:measure');s.settle(3)
    uv=previous[SOLID+'/measure']['uv']
    for n,indices,level,goal in [('bridge',[0,3,7],'P1','相邻硅可以触及，读数栏未拦截第三点。'),('labels',[0,4,8],'P2','三个标记的字符不被相邻标记的背景遮挡。')]:
        if s.p.locator('[data-act="clearPick"]').count():s.tap('clearPick')
        steps='在 1024×600 打开石英、桥氧、测量。按顺序点 '+'、'.join('#'+str(i+1)for i in indices)+'。'
        with case(s,SOLID+'/'+n,level,steps,goal,'quartz-'+n)as d:
            d['taps']=[tap(s,0,uv[j])for j in indices]
            d['clearLabels']=overlay(s,d)
            require(all(t['id']=='scene0'for t in d['taps']),'读数栏或其它元素拦截点选')
            require('144.2°'in d['taps'][-1]['result'],'没有得到桥角')
            if n=='labels':require(d['clearLabels'],'字符被相邻的标记框覆盖')
def pair(s,m,prev,w,h):
    size=f'{w}x{h}';s.p.set_viewport_size(dict(width=w,height=h))
    s.route(PAIR);s.tap('mv:measure');s.settle(5)
    for index,key in enumerate(('H2O','NH3')):
        k=PAIR+'/'+key+'/'+size;target=m['lab/mol/'+key]['positions']
        p=xyz(target)
        steps=f'打开 {w}×{h} #'+PAIR+'，点“测量”，按水、氨的顺序分别点击 #2、#1、#3。'
        with case(s,k,'P1',steps,'两组模型互不串点，读数栏避开模型，三点均可触达。清除按钮至少 44 CSS 像素。',key+'-'+size)as d:
            d['uv']=uv=prev[k]['uv']if prev else locate(s,index,p)
            d['taps']=[tap(s,index,uv[j])for j in (1,0,2)]
            d['labelClear']=overlay(s,d)
            d['clearControl']=s.buttons('#measured button')
            d['viewports']=s.p.evaluate("()=>Array.from(document.querySelectorAll('.viewport')).map(x=>x.getBoundingClientRect().toJSON())")
            last=d['taps'][-1]
            require(all(v['id']=='scene'+str(index)for v in d['taps']),'触点未交付到指定画布')
            require(max(r['bottom']for r in d['viewports'])<=last['readout'][1]+.1,'读数与视口相交')
            require(len(d['clearControl'])==1 and all(z['hit']and min(z['w'],z['h'])>=43.99 for z in d['clearControl']),'清除触控尺寸或命中异常')
            labels=['H·#2',target[0][0]+'·#1','H·#3']
            require(all(' — '.join(labels[:j+1])in d['taps'][j]['result']for j in range(3)),'串点、跳点或点选失效')
            expected=[f'{dist(p[1],p[0])*100:.1f} pm',f'{angle(p[1],p[0],p[2]):.1f}°']
            actual=[t['result']for t in d['taps'][1:]]
            s.e.record(k+'/numeric','读数与世界坐标一致（按 0.1 pm 及 0.1°）。',dict(want=expected,got=actual),
                    all(u in v for u,v in zip(expected,actual)),'P0',steps)
            s.e.record(k+'/labels','点选浮标文字不被其他浮标覆盖。',d['coveredGlyphBounds_px2'],d['labelClear'],'P2',steps)
    with case(s,PAIR+'/clear/'+size,'P1','点击清除和复位，依次查看两个视口。','无旧读数、残留选中标签或画布锁定。')as d:
        if s.p.locator('[data-act="clearPick"]').count():s.tap('clearPick')
        d['cleared']=s.p.locator('#measured').inner_text();s.tap('mv:reset');s.settle(4)
        d['visible']=s.p.locator('#measured').is_visible();overlay(s,d)
        require('两点测距'in d['cleared']and not d['visible']and all(not g['labels']for g in d['overlay']),'原点选状态未清理')
    s.route('lab/mol/H2O')
def run(o):
    hits=o.out/'fragment-touch-webgl.json';other=o.out/'readouts-webgl.json'
    files=[DIST/'app.js',DIST/'app.css',DIST/'data/models.json',hits]
    if o.engine=='Auto':files.append(other)
    e=Evidence('readouts-'+o.engine.lower(),o.out,files)
    def load(f):
        a=read(f)
        require(e.data['versionAtStart']==a['versionAtStart']==a['versionAtFinish'],'跨版坐标不可复用')
        require(all(e.data['input'][k]==a['input'][k]for k in ('dist/app.js','dist/app.css','dist/data/models.json')),'模型或代码不同')
        return {c['id']:c['actual']for c in a['cases']}
    primary=load(hits);prev=load(other)if o.engine=='Auto'else None
    m=read(DIST/'data/models.json')
    with Screen(e,engine=o.engine,size=(1024,600))as s:
        if not prev:s.p.add_init_script(INSTRUMENT)
        s.p.add_init_script(TEXT);quartz(s,primary)
        for w,h in [(1024,600),(1024,540),(960,540),(1280,720),(1366,768)]:pair(s,m,prev,w,h)
        e.record('readouts/browser','离线授课，无网络加载失败和脚本异常。',dict(errors=s.errors,failed=s.failed,external=s.external),not(s.errors or s.failed or s.external))
    e.save()
if __name__=='__main__':
    p=cmdline();p.add_argument('--engine',choices=['WebGL','Auto'],default='WebGL')
    run(p.parse_args())
