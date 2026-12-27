"""Touch the actual crystal controls. Query visible source dialogs, controls and canvas pixels."""
from screen import Screen
from touch import case,capture,same
from evidence import DIST,Evidence,read,cmdline
from crystal_data import CODES,SECONDARY
from pair_basis import PAIRS
from checks import require

def run(o):
    e=Evidence('crystal-touch',o.out,[DIST/'app.js',DIST/'app.css',DIST/'data/models.json'])
    env=read(DIST/'data/models.json')
    with Screen(e,size=(1024,600))as s:
        for key,number in {**PAIRS,**CODES,**SECONDARY}.items():
            k='lab/solid/'+key
            layered=key in ('blackP','graphite')
            action='切换层数' if layered else '触碰位置筛选、扩展、剖切'
            with case(s,k+'/touch','P1','1024×600，'+action+'、连线、投影、微调和复位。','所有选项可点击、调整有效。恢复初始显示范围和连线，再复位后与初始姿态一致。',key+'-restored')as d:
                s.route(k);s.settle(4);initial=capture(s,d,'initial')
                d['initialShot']=s.snapshot(key+'-initial');d['initialText']=s.body()
                controls=s.buttons('.layerChoice button,#tools button,#mode button')
                d['controls']=controls
                require(all(c['hit']for c in controls),'首屏主要控件无法命中')
                filters={c['act']for c in controls if c['act'].startswith('kind:')}
                acts={c['act']for c in controls}
                if layered:
                    require(not filters and 'mv:cut'not in acts,'层片含无关的晶胞操作')
                    if key=='blackP':
                        s.tap('repeat:3');one=capture(s,d,'monolayer')
                        require(not same(initial,one),'切换单层无效')
                        d['oneLayerShot']=s.snapshot(key+'-one')
                    s.tap('repeat:2');three=capture(s,d,'trilayer')
                    require(not same(initial,three)and (key!='blackP'or not same(one,three)),'切换三层无效')
                    s.tap('repeat:1');require(same(initial,capture(s,d,'bilayer')),'恢复双层无效')
                else:
                    if key in PAIRS:require(filters=={'kind:all',*('kind:'+v for v in env[k]['sites'])},'筛选项缺失或多余')
                    for op in sorted(filters-{'kind:all'}):
                        s.tap(op);v=capture(s,d,op);require(not same(initial,v),'位置筛选未生效 '+op)
                    s.tap('kind:all');require(same(initial,capture(s,d,'all')),'筛选全部后姿态不同')
                    s.tap('repeat:2');doubled=capture(s,d,'extended')
                    s.tap('mv:cut');cut=capture(s,d,'half')
                    require(not same(initial,doubled)and not same(cut,doubled),'扩展或剖切无效')
                    d['cutShot']=s.snapshot(key+'-cut');s.tap('mv:cut');s.tap('repeat:1')
                s.tap('mv:links');nolinks=capture(s,d,'hidden')
                require(not same(nolinks,initial),'连线开关无效')
                s.tap('mv:links')
                s.tap('mv:projection');s.tap('mv:fine');s.tap('rotateStep:0:left')
                require(not same(capture(s,d,'rotated'),initial),'微调无效')
                s.tap('mv:reset');restored=capture(s,d,'restored')
                require(same(initial,restored),'复位后姿态不同')
                d['legend']=s.p.locator('.legend').inner_text()
                require(s.p.locator('.legend').is_visible() and d['legend'],'图例没有恢复')
            with case(s,k+'/sources','P0','点击模型说明和来源，核对空间群、条件、单位及原始数据链接。','模型说明与实际 COD 条目、参考相态、晶格参数相符。',key+'-sources')as d:
                s.route(k);s.tap('sources');s.p.locator('#modal[open]').wait_for()
                d['text']=s.p.locator('#modal').inner_text()
                d['links']=s.p.locator('#modal a').evaluate_all('els=>els.map(el=>el.href)')
                v=env[k];required=[str(v['cell']['number']),str(v['cell']['lengths'][0]),v['cell']['condition'],'Å','直角坐标']
                if key=='CO2-dry':required+=['1.154','1.162','6.06','不能直接得到干冰']
                if key=='BaTiO3':required+=['压电性','高温','室温']
                if key=='Mg':required+=['120°','1.624']
                if key=='MgO':required+=['205 pm','210.55 pm','276 pm','282.005 pm']
                if key=='SiC':required+=['188.3 pm','4.348(5)']
                if key=='I2-crystal':required+=['270.3 pm','底心正交','Cmca']
                if key=='blackP':required+=['293 K','295 K','222.5','224.5','中面','跨层']
                require(all(q in d['text']for q in required)and any(number in url for url in d['links']),'温度、物相、晶格参数或来源缺失')
            if s.p.locator('#modal[open]').count():s.tap('close')
        e.record('crystal/browser','无浏览器异常。',dict(errors=s.errors,failed=s.failed,external=s.external),not(s.errors or s.failed or s.external))
    e.save()
if __name__=='__main__':run(cmdline().parse_args())
