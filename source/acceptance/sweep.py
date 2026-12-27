"""Exercise each actual production route. Uses DOM actions for coverage, separate physical-event emulation in touch.py."""
import json, re, hashlib
from collections import Counter
from screen import Screen,CANVAS
from evidence import SRC,DIST,Evidence,cmdline,read,dump
from checks import require,Rejected
from reactions import SIGNATURES

INSPECT = r"""async id=>{
 const render=__CANVAS__;
 const app=document.querySelector('main');
 const txt=s=>app.querySelector(s)?.textContent?.trim()
 const all=s=>[...app.querySelectorAll(s)];
 const click=k=>app.querySelector('[data-act="'+k+'"]').click()
 const css = el=>{const r=el.getBoundingClientRect();return [Math.round(r.width),Math.round(r.height)]}
 const data={id:app.dataset.visual};
 if(id.startsWith('board/')){
   click('bstep:1');data.equation=txt('.bigEq');click('bstep:2');
   data.values=all('tbody tr').map(tr=>[...tr.cells].map(td=>td.innerText));click('bstep:3');data.notes=txt('.bAnalysis')
 }else if(id.startsWith('lab/')){
   data.labels=all('.detail .chemTitle').map(x=>x.innerText)
   data.detail=all('.detail').map(x=>x.innerText.replace(/\s+/g,' ').trim())
   data.sources=all('.dataLink').map(x=>x.innerText)
 }else if(id.startsWith('demos/organic/')){
   data.title=txt('.dTitle h2');data.equation=txt('.orgTitle');data.condition=txt('.orgConditions')
   data.quantities=all('.orgCheck span').map(x=>x.textContent)
   data.species=all('.molPart').map(x=>x.innerText.trim())
   data.scope=txt('.orgScope')
   data.switchable=[]
   for(let i=0;i<data.species.length;i++){
     click('orgPick:'+i)
     data.switchable.push(all('.orgMain').map(x=>x.dataset.key))
   }
   click('orgStep:0');data.quiz=txt('.orgTitle')
   click('orgStep:1');data.compare=txt('.orgTitle')
   click('orgStep:2')
 }else if(id.startsWith('explore/')){
   data.title=txt('.titleEx');data.notes=txt('.exBody')
   // Separate adjacent <text>Na</text><text>Na</text> labels in SVG oxide counts.
   const walker=document.createTreeWalker(app.querySelector('.exBody'),NodeFilter.SHOW_TEXT)
   data.invalid=[];let el;while((el=walker.nextNode()))if(/undefined|NaN(?![a-zA-Z])|Infinity/.test(el.nodeValue))data.invalid.push(el.nodeValue)
   data.graphic=all('.exBody svg:not(.ico),.exBody canvas,.exBody img,.exBody table').map(css)
 }else if(id==='table'){
   data.elements=all('.el').length
 }else{
   data.title=txt('.dTitle');data.notes=app.innerText
 }
 await new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)))
 data.canvases=all('.viewport').map(b=>render('#'+CSS.escape(b.id)+' canvas:first-child'))
 if (!all('.viewport').every(b=>b.id))data.canvases=[render('.viewport canvas:first-child')]
 data.visible=all('.viewport').map(css)
 data.overflow=all('.orgTitle,.orgPath,.orgStage,.lab .stage,.demoDisplay,.bigEq,.exBody,.screenHead').filter(x=>x.scrollWidth>x.clientWidth+5).map(x=>[x.className,x.scrollWidth-x.clientWidth])
 return data
}""".replace('__CANVAS__',CANVAS).replace("data.canvases=all('.viewport').map","data.canvases=all('.viewport').filter(b=>b.id).map")

def normalize(s):return re.sub(r'\s','',s)
def verify(k,x,a,models,routes):
    require(x['id']==k,'页面选错')
    if k.startswith('lab/'):
        require(len(x['canvases'])==(2 if a['kind']=='compare' else 1),'画布数量错误')
        if k.startswith('lab/mol/'):
            for n,m in enumerate(k.split('/')[2:]):
                d=models[m]
                text=x['detail'][n]
                require(d['name'] in text and str(len(d['atoms']))+' 个' in text,'显示原子数或名称错误')
                require(d['formula'].translate(str.maketrans('0123456789','₀₁₂₃₄₅₆₇₈₉')) in text,'化学式与显示不符')
                if 'PubChem' in d['source']:
                    require(('计算构象' in text or '镜像构象' in text) and '实验构象' not in text,'计算构象来源标识错误')
                if m=='C6H6':require('离域' in text,'缺苯环离域提示')
        if k.startswith('lab/solid/')and k.endswith('-ion'):
            text=normalize(x['detail'][0]);f=k.split('/')[-1].removesuffix('-ion')
            charge,q,n,shape={'NO3':(1,24,3,'平面三角形'),'CO3':(2,24,3,'平面三角形'),
                'ClO3':(1,26,3,'三角锥形'),'SO3':(2,26,3,'三角锥形'),
                'SO4':(2,32,4,'四面体形'),'PO4':(3,32,4,'四面体形'),'ClO4':(1,32,4,'四面体形')}[f]
            formula=f[:-1]+'₀₁₂₃₄'[n]+['','⁻','²⁻','³⁻'][charge]
            require(all(v in text for v in [formula,'电荷−'+str(charge),'通式AX'+'₀₁₂₃₄'[n],'价电子总数'+str(q),shape,'不标键级','晶体中的一个']),'离子结构、电子数、键级说明或上下标错误')
        if k=='lab/solid/quartz':
            require(all(v in normalize(x['detail'][0])for v in ['SiO₂','共价晶体局部','Si连4个O','O桥连2个Si','1∶2']),'石英片段未标明配位和组成比')
        if k in ('lab/solid/NaCl','lab/solid/CsCl','lab/solid/CaF2','lab/solid/MgO'):
            require('离子晶体' in x['detail'][0],'离子晶体分类错误')
        extra={'lab/solid/MgO':['O²⁻','Mg²⁺','与氯化钠同型','配位数都是6'],
            'lab/solid/SiC':['共价晶体','3C型','每个Si周围有4个C','每个C周围有4个Si'],
            'lab/solid/I2-crystal':['I₂','分子晶体','按分子中心筛选','按分子中心均摊'],
            'lab/solid/blackP':['层状片段','层内每个P连3个P','相邻层中面相距524.2pm']}
        if k in extra:require(all(v in normalize(x['detail'][0])for v in extra[k]),'晶体类别、计数或温压条件文字不符')
    if k.startswith('board/'):
        require(normalize(x['equation'])==normalize(SIGNATURES[int(k.split('/')[-1])]),'屏幕配平结果不同')
        require(x['values'] and all('守恒'in row[-1]for row in x['values']) and x['notes'],'守恒表或分析缺失')
    if k.startswith('demos/organic/'):
        route=routes[int(k.split('/')[-1])];d=route[-1]
        require(normalize(x['equation'])==normalize(x['compare'])==normalize(d['equation']),'显示反应物、产物或角标不符')
        require(x['title']==route[0] and route[3] in x['condition'] and '微观示意' in x['scope'],'标题、条件或微观示意标注缺失')
        require(x['quiz'].endswith('？') and len(x['switchable'])==len(d['species']),'课堂步骤或物种切换缺失')
        for i,s in enumerate(d['species']):
            require(x['switchable'][i][int(i>=d['cut'])]==s['key'],'放大物种错位')
            require(normalize(x['species'][i])==normalize(s['coeff']+'×'+s['name']),'物种标签和系数不符')
        require([normalize(t) for t in x['quantities']]==[k+v+'='+v for k,v in d['rows']],'显示原子或电荷统计与核对数据不符')
    if k.startswith('explore/'):
        require(x['title']==a['name'] and x['notes'] and not x['invalid'], '探究标题或正文异常')
        require(x['graphic'] and any(w>100 and h>60 for w,h in x['graphic']), '探究没有主图')
    if k.startswith(('demos/motion','demos/ions','demos/cell')):
        require('微观示意' in x['notes'],'未标注微观示意')
    if k=='table':require(x['elements']==118,'元素数不符')
    for cv in x['canvases']:require(cv and cv['pixels']>35 and cv['meanRGB']>15,'画布空白、过小或黑屏')
    require(not x['overflow'],'横向溢出 '+str(x['overflow']))

def run(o):
    origin=DIST/'data/library.json'
    e=Evidence('sweep'+('-'+o.prefix.replace('/','-') if o.prefix else ''),o.out,[origin,SRC/'organic-data.json',SRC/'models.json',DIST/'app.js',DIST/'app.css'])
    models={d['id']:d for d in read(SRC/'models.json')};routes=read(SRC/'organic-data.json')
    assets={a['id']:a for a in read(origin)['assets'] if a['id'].startswith(o.prefix)}
    require(assets,'无可用入口')
    with Screen(e,engine=o.engine,size=(o.width,o.height)) as s:
        for i,(k,a) in enumerate(assets.items()):
            v={}; shot=None;errors=len(s.errors)
            try:
                s.route(k)
                if i==0:e.data['startup']=s.measure_offline()
                v=s.p.evaluate(INSPECT,k)
                require(len(s.errors)==errors,'浏览器异常 '+str(s.errors[errors:]))
                verify(k,v,a,models,routes)
                ok=True
            except Exception as err:
                ok=False;v['error']=str(err)[:320]
                print('failed',k,v['error'],flush=True)
            if not ok or k in ('lab/mol/C6H6','lab/mol/CH4','lab/mol/NH3','lab/mol/H2O','lab/mol/CO2',
                              'lab/solid/NaCl','lab/solid/quartz','lab/solid/SO3-ion','lab/solid/ClO4-ion',
                              'lab/mol/S8','lab/mol/artemether','lab/mol/jasmineE','lab/mol/hexene3Z','demos/organic/5','demos/organic/121','demos/organic/192',
                              'demos/motion','demos/ions','demos/cell','board/6','board/12','explore/x2-benzene'):
                shot=s.snapshot(k.replace('/','_'))
            e.record(k,'路由和主要图形可见，显示名称与来源适用范围相符。反应页核对各步式子、物种和计量表，横向无裁切',
                     v,ok,'P1' if v.get('overflow') else 'P0',steps='打开 index.html#'+k+'。按 sweep.py 切换本页全部核对步骤',evidence=shot)
            if i%50==0:
                print('progress',i+1,len(assets),k,flush=True)
                dump(s.out/'progress.json',dict(last=k,done=i+1,errors=s.errors))
        e.record('browser/session','离线加载期间无外网请求、脚本异常和资源载入失败',dict(errors=s.errors,external=s.external,failed=s.failed),
                 not (s.errors or s.external or s.failed))
    e.save()
if __name__=='__main__':
    p=cmdline();p.add_argument('--prefix',default='');p.add_argument('--engine',choices=['Canvas','WebGL'],default='Canvas')
    p.add_argument('--width',type=int,default=1366);p.add_argument('--height',type=int,default=768)
    run(p.parse_args())
