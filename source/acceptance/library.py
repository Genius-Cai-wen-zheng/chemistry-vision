"""Walk real, lazy-loaded model-library thumbnail viewports. No use of static previews."""
from collections import Counter
from evidence import cmdline,DIST,SRC,read,Evidence,dump
from screen import Screen
from depth import INSTRUMENT
from checks import require
from touch import case

VISIT=r"""async()=>{
 const labels=[...document.querySelectorAll('.libgrid .libitem')]
 const samples={},rows=[], errors=[]
 const wait=()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)))
 function collect(){
  for(const b of labels) {
   const id=b.dataset.act.slice(6); if(!(id in samples)){
     const c=b.querySelector('canvas[data-ready="1"]')
     if(!c)continue
     const d=_traceCanvas(c);delete d.draws
     const ctx=c.getContext('2d'),data=ctx.getImageData(0,0,c.width,c.height).data
     let area=0,hash=2166136261,x0=c.width,y0=c.height,x1=0,y1=0
     for(let i=0;i<data.length;i+=4){
        if(data[i+3]<5)continue
        const x=(i>>2)%c.width, y=Math.floor(i/4/c.width)
        x0=Math.min(x,x0);x1=Math.max(x,x1);y0=Math.min(y,y0);y1=Math.max(y,y1)
        area++
        hash=Math.imul(hash^((data[i]<<24)+(data[i+1]<<16)+(data[i+2]<<8)+data[i+3]),16777619)
     }
     samples[id]={...d,area,bounds:[x0,y0,x1,y1],hash:hash>>>0,label:b.innerText,source:c.dataset.thumb,pipeline:c.dataset.pipeline}
   }
  }
 }
 await wait();collect()
 for(let i=0;i<labels.length;i++){
   const b=labels[i],id=b.dataset.act.slice(6)
   if(samples[id])continue
   b.scrollIntoView({block:'start',behavior:'instant'})
   for(let t=0;t<8;t++){
     await wait();collect()
     if(samples[id])break
   }
   rows.push({id,seen:Object.keys(samples).length})
 }
 return {entries:labels.length,samples,rows}
}"""
def run(o):
    e=Evidence('library',o.out,[DIST/'app.js',DIST/'app.css',DIST/'data/models.json',SRC/'render3d.js',SRC/'raycast.js'])
    catalog=read(DIST/'data/models.json')
    with Screen(e) as s:
        s.p.add_init_script(INSTRUMENT)
        for slug,initial in [('mol','H2O'),('solid','NaCl'),('cloud','1s')]:
            prefix='lab/'+slug+'/'
            s.route(prefix+initial);s.tap('lib');s.settle(4)
            with case(s,'library/'+slug,'P1','点击模型库「全部」，向下滚动直至末尾。','目录名称和数量与实际三维来源一一对应。','library-'+slug)as d:
                before=s.snapshot('library-'+slug+'-start');d['header']=before
                result=s.p.evaluate(VISIT)
                d['scrollRows']=result['rows']
                expected=[k for k in catalog if k.startswith(prefix)]
                d['counts']=dict(expected=len(expected),drawn=len(result['samples']),buttons=result['entries'])
                print(slug,d['counts'],flush=True)
                for k in expected:
                    asset=catalog[k];mid=k[len(prefix):];v=result['samples'].get(mid,{})
                    expected_name=asset.get('name')or asset['orbital']
                    ok=(v.get('source')==mid and expected_name in v['label'] and v['pipeline']=='raycast-zbuffer'
                       and v['calls'].get('putImageData',0)>0 and v['area']>18 and v['area']<v['size'][0]*v['size'][1])
                    e.record('thumbnail/'+k,'名称、画布和三维模型 ID 一致，逐像素输出，有非透明内容。',v,ok,'P1',
                        steps='打开实验室的「全部」模型库，定位 '+expected_name+'。')
                require(len(expected)==len(result['samples'])==result['entries'],'缩略图数量异常')
            s.tap('close')
        s.route('lab/mol/H2O');s.settle(5)
        with case(s,'library/live','P1','水模型库中定位苯。仅为检查实时绘制，移动测试指针经过苯缩略卡，再离开。','画布接收多帧来自几何渲染的像素数据，离开后停止并恢复。课堂操作另用触控接口测试。','rotating')as d:
            t=s.p.locator('.tile[data-act="model:C6H6"]')
            get=lambda:t.locator('canvas').evaluate('el=>({n:_traceCanvas(el).calls.putImageData||0,hash:Array.from(el.getContext("2d").getImageData(0,0,el.width,el.height).data).reduce((p,v)=>Math.imul(16777619,p^v),2166136261)>>>0})')
            d['before']=get();t.hover();s.settle(8);d['animated']=get()
            d['inMotion']=s.snapshot('thumbnail-active');s.p.mouse.move(1,1);s.settle(5);d['after']=get()
            require(d['animated']['n']>d['before']['n']+2 and d['animated']['hash']!=d['before']['hash']==d['after']['hash'],'实时预览未工作')
        e.record('library/network','无网络请求、失效缩略图或脚本异常。',dict(errors=s.errors,failed=s.failed,external=s.external),not(s.errors or s.failed or s.external))
    e.save()
if __name__=='__main__':run(cmdline().parse_args())
