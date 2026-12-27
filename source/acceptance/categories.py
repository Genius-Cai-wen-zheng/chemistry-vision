"""Independent screen checks for hydrocarbon vs derivative and neighboring examples."""
from evidence import Evidence,cmdline,SRC,DIST,BASE,read,sha
from screen import Screen
from checks import require
import pymupdf
import re

HYDROCARBONS='butadiene isoprene hexadieneEE hexadieneEZ hexadieneZZ pentadieneZ pentadieneE'.split()
CHLORINATED='chloroDiene dichloroetheneZ dichloroetheneE dichloroethene11'.split()
def run(o):
    book=BASE/'books/30-Chemistry-05.pdf'
    e=Evidence('categories',o.out,[book,SRC/'models.json',DIST/'app.js',DIST/'data/models.json',DIST/'data/library.json'])
    s={v['id']:v for v in read(SRC/'models.json')}
    q=read(DIST/'data/models.json')
    with pymupdf.open(book)as doc:
        text=re.sub(r'\s+','',doc[12].get_text());rubber=doc[155].get_text()
    text1='只由碳、氢两种元素组成的有机化合物称为烃'
    e.record('B5-P6/B5-P149','原教材明确定义烃，第 149 页以氯丁橡胶为题。',dict(quote=text1,file=book.name,pdfPage=[13,156],paperPage=[6,149]),
             text1 in text and '氯丁橡胶'in rubber)
    with Screen(e)as browser:
        for k in CHLORINATED+HYDROCARBONS:
            route='lab/mol/'+k
            data=s[k];label=data['shape'];symbols=sorted(set(p[0] for p in data['atoms']))
            actual=dict(classification=label,formula=data['formula'],elements=symbols,book='B5-P6',rule=text1)
            expected='只含 C、H 的共轭二烯可以标为共轭二烯烃。' if k in HYDROCARBONS else '含氯化合物必须标明卤代或衍生物属性，不能归入只含 C、H 的烃。'
            try:
                browser.route(route);browser.settle()
                detail=browser.p.locator('.detail').first.inner_text()
                actual['display']=detail;actual['worldSize']=len(q[route]['positions'])
                require(label in detail and data['name']in detail,'分类或物质名与屏幕不符')
                if k in HYDROCARBONS:
                    require(symbols==['C','H']and label=='共轭二烯烃','母体分类不符')
                else:
                    require(symbols==['C','Cl','H']and 'Cl'in detail,'屏幕未区分卤素')
                    require(any(v in label for v in ('卤代','衍生物','氯代二烯','含氯共轭二烯')),'氯丁二烯含氯，不能标为共轭二烯烃')
                ok=True
            except Exception as err:ok=False;actual['error']=str(err)
            e.record(route,expected,actual,ok,'P0',f'打开 index.html#{route}，读化学式、类别和档案，对照 B5-P6 的烃定义。',browser.snapshot(k))
        e.record('categories/network','离线打开，脚本和本地资源无错误。',dict(errors=browser.errors,failed=browser.failed,external=browser.external),not(browser.errors or browser.failed or browser.external))
    e.save()
if __name__=='__main__':run(cmdline().parse_args())
