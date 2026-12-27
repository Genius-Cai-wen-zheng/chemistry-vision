"""Run the nine independent conservation fixtures through the actual blackboard. No silent balancing."""
from pathlib import Path
import re
from evidence import cmdline,Evidence,DIST,dump
from checks import equation,Rejected,require
from screen import Screen
from touch import case
from baseline import fixtures
from reactions import SIGNATURES

STATE=r"""()=>{
 const t=s=>document.querySelector(s)?.textContent.trim()
 return {input:document.querySelector('#eq').value,error:t('.blackInner .err'),display:t('.bigEq'),
  status:t('.blackInner .condition'),mode:t('#steps'),warning:t('.boardFoot .writtenHint'),
  rows:[...document.querySelectorAll('.chkTable tbody tr')].map(tr=>[...tr.cells].map(td=>td.innerText.trim()))}
}"""
def inspect(s,d,raw,label=None,expect_error=False):
    s.p.locator('#eq').fill(raw);s.tap('bCheck');s.settle()
    d.update(s.p.evaluate(STATE))
    require(d['input']==raw,'输入被改写')
    if expect_error:
        require(d.get('error') and '请检查输入'in d['error'] and not d['rows'] and not d.get('display'),'应明确拒绝输入')
        return
    expected={}
    try:equation(label or raw,output=expected)
    except Rejected:
        if not expected:raise
    require(not d.get('error') and '保留输入系数'in d['mode'] and '守恒不能证明反应可行'in d['warning'],'模式、提示或输入解析不符合要求')
    require(d['display'].replace(' ','')==(label or raw).replace(' ',''),'显示与输入的系数、上下标或物态箭头不同')
    left,right=expected['left'],expected['right']
    atoms=set(left['atoms'])|set(right['atoms'])
    if any(k in raw for k in ('⁻','⁺','^+','^-','^2+','^2-')):atoms.add('电荷')
    require(atoms=={r[0]for r in d['rows']},'缺失或多出核对项')
    mismatches=[]
    for element,lhs,rhs,note in d['rows']:
        v=lambda side:side['q']if element=='电荷'else side['atoms'].get(element,0)
        a,b=v(left),v(right)
        require((int(lhs.split('=')[-1]),int(rhs.split('=')[-1]))==(a,b),'原子或电荷合计不同')
        if a!=b:
            mismatches.append(element)
            require(note=='相差 '+str(abs(a-b)),'不守恒差值错误')
        else:require(note=='守恒','守恒结论错误')
    d['expectedRows']=expected
    if mismatches:require('未守恒'in d['status'] and all(x in d['status']for x in mismatches),'未指出全部守恒错误')
    else:require('元素与总电荷守恒'in d['status'],'正例未识别')

def run(o):
    e=Evidence('board',o.out,[DIST/'app.js',DIST/'app.css',DIST/'index.html'])
    with Screen(e) as s:
        s.route('board/6')
        for i,(label,reason,fn) in list(enumerate(fixtures(),1))[-9:]:
            raw=label if label!='空反应' else ''
            with case(s,f'board/F{i}','P0','在 #board 输入「'+raw+'」，点击核对原式。',
                (reason or '接受')+'。显示输入的系数、元素和电荷，不调用自动配平。',f'written-{i}')as d:
                inspect(s,d,raw,expect_error=i in (37,38))
        for j,(raw,label) in enumerate([
            ('2H⁺ + 2OH⁻ → 2H₂O',None),
            ('H^+ + OH^- = H2O','H⁺ + OH⁻ → H₂O'),
            ('CaCO3 + 2H^+ = Ca^2+ + CO2↑ + H2O','CaCO₃ + 2H⁺ → Ca²⁺ + CO₂↑ + H₂O'),
            ('Zn → Zn²⁺ + 2e⁻',None),('Cu²⁺ + 2e⁻ → Cu',None),
            ('2H⁺ + OH⁻ → H₂O',None)]):
            with case(s,'board/neighbor-'+str(j+1),'P0','打开 #board，输入「'+raw+'」，点核对原式。','逐项与独立守恒计算相同。')as d:inspect(s,d,raw,label)
        with case(s,'board/solver-recovery','P0','错误的碳酸钙反应中点核对原式，再点按骨架配平，最后重新核对原式。','核对保留原始错误，自动配平显示 2H⁺，再次核对仍按用户写法计算。','solver') as d:
            raw='CaCO₃ + H⁺ → Ca²⁺ + CO₂↑ + H₂O'
            d['before']={};inspect(s,d['before'],raw)
            s.tap('solve');s.settle();d['solver']=s.p.evaluate(STATE)
            require('2H⁺'in d['solver']['display'],'未还原系数 2')
            s.tap('bCheck');s.settle();d['again']=s.p.evaluate(STATE)
            require(d['before']['rows']==d['again']['rows'],'自动求解污染核对输入')
        e.record('board/network','运行时无外部加载和脚本错误。',dict(failed=s.failed,errors=s.errors,external=s.external),
                 not(s.errors or s.failed or s.external))
    e.save()
if __name__=='__main__':run(cmdline().parse_args())
