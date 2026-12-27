"""Replay documented control values on every textbook activity.
The application itself is the system under test. Read the real DOM, not its scene function.
"""
import json,re,os
from collections import Counter
from xml.etree import ElementTree as ET
from screen import Screen
from evidence import DIST,BASE,Evidence,cmdline,read,sha
from checks import require
MEDIA=DIST/'data/media' if (DIST/'data/media').is_dir()else BASE/'dist/data/media'
SET=r"""(series)=>{
 const frame=document.querySelector('.exBody')
 const q=s=>frame.querySelector(s)
 const qa=s=>[...frame.querySelectorAll(s)]
 const norm=t=>(t||'').replace(/\s+/g,'')
 const groups=()=>qa('div[role="group"] button:first-of-type,.x45-controls .x45-row:not([role]),input[type="range"]').map(x=>x.closest('div[role="group"]')||x)
 const reset=()=>q('[data-xreset],[data-reset],[data-rx3="reset"]').click()
 const read=t=>{
   const x='textContent'
   const txt=s=>{
     const elem=q(s)?.cloneNode(true)
     if(!elem)return ''
     for(const tag of elem.querySelectorAll('sub,sup'))tag.replaceWith((tag.tagName==='SUB'?'_':'^')+'('+tag.innerText+')')
     return elem.textContent.trim()
   }
   const title=txt('.xb-screen h2,.rx3-equ strong,.x45-heading h2')
   const sub=txt('.rx3-equ span,.x45-heading span')
   const stats=qa('.xb-metrics>div,.rx3-numbers>div,.x45-stat>div').map(row=>[row.querySelector('span').textContent,row.querySelector('b,strong').textContent])
   const caption=txt('.xb-source,.rx3-hint strong,.x45-caption div')
   const explanation=txt('.xb-answer p,.rx3-hint p,.x45-note')
   const texts=qa('.xb-board svg text,.rx3-drawing svg text,.x45-figure svg text').map(el=>el.textContent)
   return {title,sub,caption,explanation,stats,texts,reference:txt('.x45-caption button:not([hidden])'),pageAction:q('.x45-caption button:not([hidden])')?.dataset.act||''}
 }
 const execute=(row)=>{
   const trace=[]
   try{
     reset()
     for (const [i,val] of row.input){
       const label=row.parameters[i].label
       const list=groups()
       const name=e=>e.getAttribute('aria-label')||e.previousElementSibling?.textContent
       const el=list.find(e=>norm(name(e))===norm(label))
       if(!el)throw new Error('no: '+label+' / '+list.map(name).join('|'))
       if(el.tagName==='INPUT'){
          el.value=val
          trace.push([label,el.value])
          el.dispatchEvent(new Event('input',{bubbles:true}))
       }else{
          const button=[...el.querySelectorAll('button')][val]
          if(!button||button.disabled)throw new Error('disabled: '+label+' / '+val)
          trace.push([label,button.innerText]);button.click()
       }
     }
     return {...read(),trace}
   }catch(e){return {fault:String(e),trace}}
 }
 const base=read(),states=series.map(execute)
 reset()
 return {states,restored:JSON.stringify(base)===JSON.stringify(read())}
}"""

def norm(x):return re.sub(r'\s','',json.dumps(x,ensure_ascii=False)if isinstance(x,list)else str(x))
PROMPTS={
 '先解释图示，再切换到“现代例子”。':'这项发现有哪些现代应用？',
 '点选本行查看':'待分析',
 '点击这一行继续分析':'这一步如何分析？',
 '浅绿色是新接入的甲基，点击任一编号碳原子可换位。':'浅绿色表示新接入的甲基。',
 '点选含氢的碳，绿色框标出等效位置':'绿色框标出等效位置'
}
def static_text(t):
    v=norm(t)
    return PROMPTS.get(v,v.replace('切换水的物态，','水的物态不同，'))

def compare(actual,record,svg):
    diffs={}
    for key in ('title','sub','explanation','caption','stats'):
        if key=='caption' and actual['reference']:
            page=re.fullmatch(r'参看\s*(\d+)\s*页',actual['reference'])
            if page and actual['pageAction'].endswith(':'+page[1]) and norm(record[key])==norm(actual[key]+actual['reference']):continue
        if norm(actual[key])!=norm(record[key]):
            diffs[key]=[record[key],actual[key]]
    labels=[''.join(t.itertext())for t in ET.parse(svg).findall('.//{*}text')]
    missing=Counter(static_text(t)for t in actual['texts']if norm(t))-Counter(norm(t) for t in labels)
    if missing:diffs['missing']=dict(missing)
    return diffs
def run(o):
    file=DIST/'data/library.json'
    e=Evidence('panels',o.out,[DIST/'app.js',DIST/'app.css',file])
    e.data['scope']='使用控制组标签和真实步骤文件中的操作参数，重放 DOM 选择、滑块输入和复位。核对屏幕标题、说明、读数、SVG 文本与真实导出，单独的触控链路见 touch、crystal-touch。'
    e.data['normalization']='逐字保留上下标语义，静态图的参看页码必须与同一控制状态下网页出处按钮一致。仅将界面交互提示按下列明示词表换为图示问句。'
    e.data['staticPrompts']={**PROMPTS,'切换水的物态，':'水的物态不同，'}
    counts=Counter();shots=0
    with Screen(e)as s:
        for i,a in enumerate(t for t in read(file)['assets']if t['kind']=='extra'and t['id'].startswith(o.prefix)):
            k=a['id'];key=a['key']
            if not a.get('stepCount'):continue
            d=dict(source=a['source'],key=key,frames=[]);ok=True;shot=None
            try:
                f=MEDIA/(key+'.steps.json');d['stepsHash']=sha(f)
                series=read(f)
                s.route(k)
                replay=s.p.evaluate(SET,[{k:t[k] for k in ('input','parameters')}for t in series])
                require(len(replay['states'])==len(series)==a['stepCount'],'步骤数不符')
                d['restored']=replay['restored']
                for j,(u,v) in enumerate(zip(replay['states'],series),1):
                    svg=MEDIA/(key+f'.s{j:02}.svg')
                    row=dict(n=j,trace=u.get('trace'),svg=svg.name);d['frames'].append(row)
                    if 'fault' in u:diffs={'control':u['fault']}
                    else:
                        diffs=compare(u,v,svg);row.update(title=u['title'],stats=u['stats'],labels=len(u['texts']),sourceInPanel=u['reference'],staticPrompts=[[t,static_text(t)]for t in u['texts'] if norm(t)!=static_text(t)])
                    if diffs:
                        row['diffs']=diffs;ok=False;counts.update(diffs.keys())
                        print('failed',k,j,str(diffs)[:240],flush=True)
                    else:counts['matched']+=1
                require(replay['restored'],'复位后未还原初始内容')
            except Exception as exc:ok=False;d['error']=str(exc)[:280];print('failed',k,d['error'],flush=True)
            if not ok and shots<8:
                shots+=1;shot=s.snapshot('reset-'+k.split('/')[1])
            e.record('replay/'+k,'按印刷步骤选择相同参数时，屏幕文字、读数和导出的分步图一致。复位还原初态。',d,ok,'P0',steps='打开 #'+k+'。依次应用 data/media/'+key+'.steps.json 中的参数，核对说明与读数，操作间复位。',evidence=shot)
            if i%50==0:print('progress',i,k,dict(counts),flush=True)
        e.record('panels/browser','无脚本异常与外部请求。',dict(errors=s.errors,failed=s.failed,external=s.external),not(s.errors or s.failed or s.external))
    e.data['stepCoverage']=dict(counts);e.save()
if __name__=='__main__':
    p=cmdline();p.add_argument('--prefix',default='explore/');run(p.parse_args())
