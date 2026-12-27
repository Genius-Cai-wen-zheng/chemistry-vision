"""Responsive layout of the *shipped* 12-slide lesson, including inset model controls.
The dimensions refer to browser emulation only. They do not certify a physical panel.
"""
from checks import require
from evidence import Evidence,cmdline
from lesson_touch import LessonScreen,URL,LESSON,GEOMETRY,inner,load,nav,settle,fingerprint
from lesson_files import document,ENTRIES,compact
from touch import case
ACTIVE={1:6,4:2,5:3,6:4,8:6,9:8,11:5}
LEVELS=[(1024,600,1),(1920,1080,1),(3840,2160,1),(1920,1080,2),(1280,720,1.5)]
def report(s,page,dimensions,entry):
    w,h,dpr=dimensions;factor='x'.join(str(k) for k in dimensions)
    key='examples/polarity.html#p'+str(page)+'/'+factor
    steps=f'将视口设为 {w}×{h} CSS px，DPR 为 {dpr}。切到第 {page} 页，逐一观察正文、工具栏和三维窗口。'
    shot='p'+str(page)+'-'+factor if page in (4,5,6,8,10,12) else None
    with case(s,key,'P1',steps,'标题和主要操作可见，按钮中心能触及，当前页模型在视口内，正文无横向截断。',shot)as a:
        info=s.p.evaluate(GEOMETRY)
        a['main']=info;a['inset']=[]
        require(compact(info['heading'])==compact(entry['title']),'标题与讲稿不符')
        require(not s.p.evaluate('navigator.onLine'),'浏览器非离线状态')
        if page in ACTIVE:
            frame=inner(s)
            a['model']=frame.locator('main').get_attribute('data-visual')
            layer=frame.evaluate(GEOMETRY.replace('nav button,#page button,.inlineTools button','.inline3D button'))
            a['inset']=layer
            require(a['model']==ENTRIES[ACTIVE[page]],'载入了不同的模型')
            n=2 if a['model'].count('/')==3 else 1
            require(len(layer['panes'])==n and len(layer['controls'])==10,'缺少视口或三维按钮')
            a['drawing']=[fingerprint(frame,j)for j in range(n)]
            require(all(t and t['pixels']>15 and t['meanRGB']>12 for t in a['drawing']),'嵌入模型空白')
        view=[info]+([a['inset']]if a['inset']else [])
        overflow=[e for i in view for e in i['overflow']]
        controls=[t for i in view for t in i['controls']]
        a['overflow']=overflow;a['untouchable']=[t['name']for t in controls if not t['hit']or not t['onscreen']]
        a['undersize']=[t['name']for t in controls if min(t['width'],t['height'])<43.99]
        require(not overflow and all(u['scrollWidth']<=u['viewport'][0]+1 for u in view),'横向截断 '+str(overflow))
        require(not a['untouchable'],'按钮中心遮挡或越过首屏 '+str(a['untouchable']))
        require(all(t['onscreen']and t['height']>45 and t['width']>65 for i in view for t in i['panes']),'视口超出首屏')
        require(all(i['fonts']=='loaded' for i in view),'字体未就绪')
    if 'undersize'in a:
        s.e.record(key+'/targets','触控按钮达到项目建议 44×44 CSS px。',dict(undersize=a['undersize'],minDimension=min(min(t['width'],t['height']) for t in controls)),
            not a['undersize'],'P2',steps)
def run(o):
    e=Evidence('lesson-layout',o.out,[LESSON])
    e.data['scope']='离线 Chromium 控件命中和绘制测试。1024×600、1920×1080、完整 4K CSS 视口及 DPR 1.5、2 均为桌面模拟，不能代替最后一排目视。'
    allpages=document()['pages']
    for x,y,dpr in LEVELS:
        with LessonScreen(e,size=(x,y),dpr=dpr,engine='Auto',url=URL)as s:
            load(s,1)
            try:
                for n,page in enumerate(allpages,1):
                    if n>1:nav(s,'next');settle(s,n)
                    report(s,n,(x,y,dpr),page)
                nav(s,'next');settle(s,1)
                good=not(s.failed or s.external or s.errors)
            except Exception as ex:
                good=False;s.errors.append(str(ex)[:240]);s.snapshot('navigation-'+str(x)+'-'+str(dpr))
            e.record('examples/polarity.html/navigation/'+str(x)+'x'+str(y)+'x'+str(dpr),'十二张均可前进，末页回首页，离线无外部资源、内嵌脚本或网络错误。',dict(errors=s.errors,failed=s.failed,external=s.external,served=s.served),good,'P0',
                '在同一视口逐页点下一页，到第十二页后点回到首页。')
        print('layout',x,y,dpr,'done',flush=True)
    e.save()
if __name__=='__main__':run(cmdline().parse_args())
