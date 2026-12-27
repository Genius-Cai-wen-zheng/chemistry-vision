"""Independent halide regressions: stored formula, displayed equation, original PDF and reaction-species symbol."""
from pathlib import Path
from screen import Screen
from evidence import BASE,DIST,SRC,sha,read,cmdline,Evidence
from checks import require,equation,Rejected
from reactions import HALIDES,halide,GUARD,clues
from touch import case
import sqlite3

def run(o):
    base=DIST/'data'
    docs=[DIST/'pages/5'/(str(n)+'.webp') for n in (62,63,124)]
    e=Evidence('conditions',o.out,[*docs,base/'library.json',base/'chemistry.sqlite',SRC/'organic-data.json',DIST/'app.js',DIST/'app.css'])
    assets={a['id']:a for a in read(base/'library.json')['assets']}
    source=read(SRC/'organic-data.json')
    db=sqlite3.connect((base/'chemistry.sqlite').as_uri()+'?mode=ro',uri=True)
    e.data['scope']='见 CONDITIONS.md。教材引文特定于底物、图号及所写试剂。下列人为改变的反例均保持元素守恒。'
    for i,eq,condition,reason in [
        (56,'CH₃CH₂Br + NaOH → CH₂=CH₂↑ + NaBr + H₂O','氢氧化钠的乙醇溶液，加热','混入 P56 条件'),
        (56,'CH₃CH₂Br + KOH → CH₂=CH₂ + KBr + H₂O','氢氧化钾的乙醇溶液，加热','漏气体符号'),
        (53,'CH₃CH₂CH₂Br + NaOH → CH₃CH=CH₂↑ + NaBr + H₂O','氢氧化钠水溶液，加热','消去误用水溶液'),
        (55,'CH₃CH₂Br + NaOH → CH₃CH₂OH + NaBr','氢氧化钠的乙醇溶液，加热','水解误用乙醇溶液')]:
        equation(eq)
        try:halide(i,eq,condition,source[i][5],source[i][4]);rejected=''
        except Rejected as ex:rejected=str(ex)
        e.record('guard/'+reason,'虽然守恒，仍应拒绝当前图文与条件组合。',dict(equation=eq,condition=condition,caught=rejected),bool(rejected))
    with Screen(e)as s:
        for i in [52,53,54,55,56,57]:
            k='demos/organic/'+str(i);r=source[i];a=assets[k];spec=r[-1]
            with case(s,k,'P0','打开 #'+k+'，依次展示预测、结构、守恒。对照教材原图及导出数据。','各处反应式、溶剂、碱、无机盐、气体符号和主教材页一致。','organic-'+str(i))as d:
                s.route(k);d['key']=a['key'];d['source']=a['source'];d['condition']=r[3];d['note']=r[4];d['steps']=[]
                dbsymbols=dict(db.execute('select label, symbol from reaction_species where visual=? and side="product"',(k,)))
                d['productSymbols']=dbsymbols
                steps=read(base/'media'/(a['key']+'.steps.json'))
                for j in range(3):
                    s.tap('orgStep:'+str(j));s.settle()
                    screen=s.p.locator('.orgTitle').inner_text()
                    static=base/'media'/(a['key']+'.s0'+str(j+1)+'.webp')
                    d['steps'].append(dict(page=j,title=screen,exported=steps[j]['caption'],sha256=sha(static)))
                    if j:require(''.join(screen.split())==''.join(spec['equation'].split()),'显示不符')
                equation(spec['equation'])
                if i in HALIDES:halide(i,spec['equation'],r[3],r[5],r[4])
                clues(r[3],GUARD[i])
                require(a['reaction']['equation']==steps[-1]['caption']==spec['equation'],'导出图文不符')
                expected='↑' if i in (53,54,56) else None
                require(next(iter(a['reaction']['products'])).get('symbol')==expected and dbsymbols[a['reaction']['products'][0]['label']]==expected,'物种数据库或 JSON 符号遗漏')
                if expected:require('↑'in spec['equation'],'消去方程式未标气体')
                if i==54:require(spec['equation']=='CH₃CHBrCH₃ + KOH → CH₃CH=CH₂↑ + KBr + H₂O','异构体或产物错误')
    db.close();e.save()
if __name__=='__main__':run(cmdline().parse_args())
