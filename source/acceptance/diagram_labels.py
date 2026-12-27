"""Two test cases where a structural arrow and a route label need different interpretations."""
from xml.etree import ElementTree as ET
from evidence import DIST,Evidence,cmdline,read,sha
from screen import Screen
from touch import case
from panels import compare
from step_pages import SELECT
from checks import require,equation,formula

def compact(t):return ''.join(t.split())
def run(o):
    base=DIST/'data';lib=base/'library.json'
    e=Evidence('diagram-labels',o.out,[lib,DIST/'app.js',DIST/'app.css'])
    e.data['scope']='检查真实图内标注及静态单张图。只比较路线指定的分子骨架时，不推断未给出的试剂和条件。两条制丁醇路线另按总式核算。'
    catalog={a['id']:a for a in read(lib)['assets']}
    with Screen(e,size=(1366,768)) as s:
        for slug in ('x5-gluepath','x5-greenbrief'):
            key='explore/'+slug;a=catalog[key]
            s.route(key)
            w=base/'media'/(a['key']+'.steps.json')
            series=read(w);glue=slug.endswith('gluepath')
            for i,t in enumerate(series,1):
                central=(glue and i==2) or (not glue and i in (3,4))
                aim='当前步骤的界面、导出读数和说明一致。'
                if central:aim+=('羧基旁氯代明确为转化示意，省略其他物质。' if glue else '路线编号与反应式区分，总式满足元素与电荷守恒。')
                with case(s,key+'/'+str(i),'P2' if central else 'P0',
                      '打开 #'+key+'，选择第 '+str(i)+' 步「'+t['name']+'」，对照单张 SVG 文字和相邻步骤。',aim,
                      slug+'-'+str(i) if central else None) as d:
                    svg=base/'media'/(a['key']+f'.s{i:02}.svg')
                    labels=[''.join(el.itertext())for el in ET.parse(svg).findall('.//{*}text')]
                    actual=s.p.evaluate(SELECT,[{q:t[q]for q in ('input','parameters')}])['states'][0]
                    d.update(file=svg.name,svgHash=sha(svg),labels=labels,stepsHash=sha(w),state=actual,source=t['source'])
                    require('fault'not in actual,'界面选步失败')
                    diff=compare(actual,t,svg);require(not diff,'导出与界面不同 '+str(diff)[:140])
                    for seq in [labels,actual['texts']]:
                        norm=[compact(v)for v in seq]
                        if glue:
                            require(dict(t['stats'])['累计碳数']==['2','2','6','7','8','8'][i-1],'碳数追踪出错')
                        if not central:continue
                        if glue:
                            target='CH₃COOH→ClCH₂COOH'
                            require(target in norm and '转化示意，省略其他物质'in norm,'图内只列含碳物质，缺少单独转化示意标注')
                            require('H 被 Cl 取代'in t['caption']and '连接次序'in t['caption'],'羧基旁取代范围未交代')
                            delta={}
                            for factor,part in zip((-1,1),target.split('→')):
                                atoms,_=formula(part)
                                for k,value in atoms.items():delta[k]=delta.get(k,0)+factor*value
                            d['change']=delta
                            require(delta==dict(H=-1,Cl=1,C=0,O=0),'氯化位置的组成变化错误')
                        else:
                            expected=('C₃H₆+CO+2H₂→C₄H₁₀O','2C₂H₄+O₂+2H₂→C₄H₁₀O+H₂O')[i-3]
                            lab='路线'+'甲乙'[i-3]
                            require(any(v.startswith(lab) for v in norm),'未标路线编号 '+lab)
                            require(expected in norm,'图中式子混入路线标号或化学式不同')
                            d['equation']={};equation(expected,output=d['equation'])
        e.record('diagram-labels/network','没有联网、页面异常或资源加载错误。',dict(external=s.external,failed=s.failed,errors=s.errors),not(s.external or s.failed or s.errors))
    e.save()
if __name__=='__main__':run(cmdline().parse_args())
