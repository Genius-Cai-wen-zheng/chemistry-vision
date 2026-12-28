"""Bind measurement instructions to observable controls in the exact release."""
import gzip,hashlib,json,sys
from pathlib import Path
PATHS=['guides/使用指南.md','skill/references/html.md','skill/references/visuals.md']
def capture(root):
    x={k:(root/'runtime/dist'/k).read_bytes().decode()for k in PATHS}
    verify(x,json.loads(gzip.decompress((root/'control/distribution.json.gz').read_bytes())))
    with (root/'control/guide-lines.json').open('x')as f:json.dump(x,f,ensure_ascii=False,indent=1)
def verify(d,manifest):
    assert set(d)==set(PATHS)
    for k in PATHS:assert hashlib.sha256(d[k].encode()).hexdigest()==manifest['files'][k],k
def generate(get,manifest):
    d=get('control/guide-lines.json');verify(d,manifest)
    def line(n,*terms):
        hits=[i for i,x in enumerate(d[PATHS[n]].splitlines(),1)if all(w in x for w in terms)]
        assert len(hits)==1,(PATHS[n],terms,hits)
        return PATHS[n]+' 第 '+str(hits[0])+' 行'
    def raw(source,key):
        return next(c for c in get(source)['cases']if c['id']==key)
    def model(key):return raw('supplement/angles-gpu.json',key)
    b=get('control/fixture.json')['version']['build']
    fixed=b=='040ff1d015bc538d'
    x=model('H2O');z=model('CO2')
    assert x['conclusion']==z['conclusion']=='通过'
    a=x['actual'];u=z['actual']
    for k in ('selected','front','side','back'):
        assert '104.5°'in a[k]['text'] and '180.0°'in u[k]['text']
    assert [q['text']for q in a['selected']['buttons']][-3:]==['正视','侧视','转回']
    assert [q['text']for q in u['selected']['buttons']][-3:]==['横看','沿轴','转回']
    assert a['side']['endGapPx']<.005 and u['side']['allGapPx']<.005
    assert all(t[k]['objects'][t['actor']]['orthographic']for t in (a,u)for k in ('front','side'))
    assert model('ortho-zoom')['conclusion']=='通过'
    compact=raw('raw/inline-view.json','embedded-fullscreen/CH4')
    assert compact['conclusion']=='通过'
    if fixed:
        assert raw('supplement/angles-files.json','mini-V02/entry')['conclusion']=='通过'
        assert raw('supplement/angles-files.json','mini-V02')['conclusion']=='通过'
    notes=[
      ('H₂O',line(0,'104.5°','正视','转回'),line(1,'104.5°','透视截图','转回'),
       '按 H、O、H 顺序选点。正视、侧视和转回均读 104.5°。侧视时两个 H 的屏幕投影重合。另在正交放大后核验转回。','angles-gpu.json 的 H2O、ortho-zoom'),
      ('CO₂',line(0,'横看','沿轴'),line(2,'横看','沿轴','键角'),
       '按 O、C、O 顺序点选，读数 180.0°。共线时显示“横看”和“沿轴”。沿轴观察时三个球心的投影重合。','angles-gpu.json 的 CO2'),
      ('测量入口',line(0,'测量','按顺序'),line(1,'#model','打开完整实验室'),
       '精简嵌入页可进入完整实验室。'+('另在 Firefox 断网从随堂包 V02.html#model 进入完整实验室并选点。'if fixed else '本轮核对精简页切换和完整页选点，各自独立操作。'),'inline-view.json 的 embedded-fullscreen/CH4'+('，angles-files.json 的 mini-V02'if fixed else '')),
      ('双原子分子',line(0,'双原子','只能测距') if fixed else line(0,'测量','按顺序'),line(2,'双原子分子只能测距'if fixed else '二原子分子只能测距'),
       '14 种分子都只给出核间距。'+('实点前及测完后均限定只能测距。'if fixed else '测完仍提示继续点第三个原子，与操作指引不符，记 P2。'),'angles-gpu.json 的 two- 开头各项'),
    ]
    if fixed:
        notes.append(('晶体筛选',line(0,'仅余一个粒子','不一定成键'),line(2,'晶体片段','双原子分子'),
         '12 个单粒子状态及 3 个双粒子状态实点。清除后选择“全部”再回到“内部”，核验提示变化和复位。','angles-fragments.json 的 solid- 各项'))
    notes.append(('原生放映',line(0,'PowerPoint 文件','网页脚本'),line(2,'原生 GLB','PowerPoint'),
         '文档均说明原生模型不携带完整网页测量控件。学校 PowerPoint、WPS 实际放映、链接与安全策略待实机验证。','不计为 PowerPoint 放映通过'))
    rows=['# 课堂指引和实际按钮','',f'构建 {b}。以下按本版随附文档的原始行号定位，动作见[视角截图和原始判定](camera.html)、[少量粒子读数](focus.csv)与[主表](index.html)。原文快照在 `raw.zip` 的 `control/guide-lines.json`，逐文件对照发行清单。这里只复核表中的具体指引。','',
      '|主题|使用指南|配套指引|本次观察|原始记录|','|---|---|---|---|---|']
    rows.extend('|'+'|'.join(t)+'|'for t in notes);return '\n'.join(rows)+'\n'
if __name__=='__main__':capture(Path(sys.argv[1]))
