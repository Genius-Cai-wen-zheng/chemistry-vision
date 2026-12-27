"""Pin the original failing ID even when a longer same-element asset becomes representative."""
from evidence import Evidence,DIST,cmdline
from overlays import GEOMETRY
from screen import Screen
from touch import same
from checks import require

SINGLE='lab/mol/isobutylcyanoacrylate'
PAIR='lab/mol/butylcyanoacrylate/isobutylcyanoacrylate'
def run(o):
    e=Evidence('overlay-replay',o.out,[DIST/x for x in ['app.js','app.css','data/models.json','data/library.json']])
    e.data['scope']='前一版因氢图例覆盖向左旋转按钮的原始资源。元素组的新代表不替代原来的具体分子。锁定单模型与相邻双模型，检查按钮中心和实际旋转。'
    with Screen(e,size=(1024,600))as s:
        for w,h in [(1024,600),(1024,576),(1024,624),(1366,768)]:
            s.p.set_viewport_size(dict(width=w,height=h))
            for i,k in enumerate([SINGLE,PAIR]):
                code=f'overlay/{k}@{w}x{h}';d={};pic=None
                try:
                    s.route(k)
                    btn=s.p.locator('[data-act="mv:fine"]').first
                    if not s.p.locator('.anglePad').first.is_visible():btn.tap()
                    s.settle();d.update(s.p.evaluate(GEOMETRY))
                    d['targets']=s.buttons('.anglePad button')
                    require(d['pads']and d['targets']and not d['overlap']and not d['overflow'],'重叠、裁切或没有微调')
                    b=s.p.locator('[data-act="rotateStep:0:left"]').first
                    require(b.is_visible(),'缺少向左 15° 按钮')
                    d['before']=s.view();b.tap();d['after']=s.view()
                    require(not same(d['before'],d['after']),'向左旋转不生效')
                    require(not (s.errors or s.external or s.failed),'网络或页面出错')
                except Exception as err:d['error']=str(err)[:400]
                pic=s.snapshot(f'pin-{i}-{w}x{h}')
                e.record(code,'图例不会挡住微调，关键容器没有横向裁切，向左 15° 可以点按',d,'error'not in d,'P1',
                         f'CSS 视口 {w}×{h}，进入 #{k} 打开微调，检查图例和按钮后，点按左转。',pic)
    e.save()
if __name__=='__main__':run(cmdline().parse_args())
