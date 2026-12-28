"""Readable evidence for the three rendering paths. Pixel evidence is not used as geometry."""
from itertools import combinations
import math,json,html,hashlib
from pathlib import Path
from page_assess import sha,load

modes=['depth-auto','depth-canvas','depth-webgl']
names=['自动选择','禁用 WebGL','优先 WebGL 2']
mols={'H2O':'水 H₂O','NH3':'氨 NH₃','CH4':'甲烷 CH₄','CO2':'二氧化碳 CO₂','C6H6':'苯 C₆H₆'}
def documents(raw):
    return {g:load(raw/(g+'.json'))for g in [*modes,'browser-modes','renderer']}
def geometry(positions,transformed):
    assert [x[0]for x in positions]==[x[0]for x in transformed]
    distances=[]
    for a,b in combinations(range(len(positions)),2):
        src=math.dist(positions[a][1:],positions[b][1:])
        drawn=math.dist(transformed[a][1:],transformed[b][1:])
        assert src>0 and drawn>0
        distances.append([a+1,b+1,src,drawn,abs(src-drawn)])
    return dict(pairCount=len(distances),maxDeviationA=max(d[-1]for d in distances),distances=distances)
def compare(groups,positions):
    records={g:{r['id']:r['actual']for r in d['cases']}for g,d in groups.items()}
    result=dict(positions=positions,geometry={},renderers={},rays={},projection={},frames={},thumbnail={})
    for name in ('browser/default','browser/disabled'):
        r=records['browser-modes'][name]
        result['renderers'][name]=dict(driver=r['capability'].get('driver'),engine=r['initial']['engine'],projection=r['initial']['projection'],pipeline=r['initial']['pipeline'],flags=r['requestedFlags'])
    for g in modes:
        if g not in records:continue
        d=records[g];result['rays'][g]={};result['projection'][g]=d['projection/Cl2'];result['frames'][g]={}
        for angle in (0,30,75,180,255):
            ray=d['occlusion/HCl/'+str(angle)]
            result['rays'][g][str(angle)]={q:ray[q]for q in ('expected','visible','picked','rayDepthA','meanRGBA')}
        for key in mols:
            data=d['rotate/'+key]
            result['frames'][g][key]=dict(frames=data['uniqueFrames'],total=len(data['rolling']),pipeline=data.get('pipeline'),calls=data['calls'])
            if 'modelViewCenters'in data:
                values=geometry(positions[key],data['modelViewCenters'])
                values.update(trianglesPerSphere=data['trianglesPerSphere'],anisotropy=data['maxAnisotropy'])
                result['geometry'][key]=values
        result['thumbnail'][g]=next(r['conclusion']for r in groups[g]['cases'] if r['id']=='thumbnail/library')
    return result
def basis(file):
    m=load(file)
    return {k:m['lab/mol/'+k]['positions']for k in mols}
def strict(res):
    assert set(res['geometry'])==set(mols)
    assert sum(x['pairCount']for x in res['geometry'].values())==88
    assert all(x['maxDeviationA']<1e-5 for x in res['geometry'].values())
    for g in modes:
        assert set(x['expected'] for x in res['rays'][g].values())=={'Cl','H'}
        assert all(x['expected']==x['visible']==x['picked']for x in res['rays'][g].values())
        assert res['projection'][g]['0']['diametersPx']==res['projection'][g]['2']['diametersPx']
        assert all(x['frames']>=8 and x['total']==10 for x in res['frames'][g].values())
def render(result,groups,screens):
    tags=['''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; img-src 'self' file:; base-uri 'none'">
<title>三维模型 · 旋转、遮挡和投影的核查证据</title>
<style>
body{font:17px/1.65 "Microsoft YaHei",sans-serif;color:#17324b;margin:0}
main{max-width:1140px;margin:auto;padding:22px}
nav{display:flex;gap:18px;flex-wrap:wrap}h2{margin-top:2em}
a{color:#066562;display:inline-block;line-height:44px;text-underline-offset:4px;min-width:44px}
table{width:100%;border-collapse:collapse;text-align:left;font-variant-numeric:tabular-nums}
td,th{border-bottom:1px solid #c8d5df;padding:5px 9px}th{background:#e9f4f2}
.scenes{display:grid;grid-template-columns:repeat(auto-fit,minmax(285px,1fr));gap:16px;margin:12px 0}
figure{margin:0}figure a{display:block;line-height:normal}img{max-width:100%;height:auto}figcaption{margin:8px 0}
code{overflow-wrap:anywhere}section{overflow:auto}@media print{table,figure{break-inside:avoid}body{font-size:13px}}
</style><main>
<nav><a href="index.html">逐项验收</a><a href="depth.json">88 对距离与绘制数据</a><a href="measured.csv">实际点测读数</a></nav>
<h1>旋转后的几何、遮挡与投影</h1>
<p>证据来自 R50 实际网页。测量用原始模型和 WebGL 球心坐标。像素用来观察投影、前后遮挡及点击对象。所有图片都可打开完整原图。</p>
<p>自动选择、禁用 WebGL 和手动优先 WebGL 2 三组分开运行。Linux Chromium 报告的驱动为 <code>''',
       html.escape(str(result['renderers']['browser/default']['driver'])),'''</code>。即使 WebGL 2 可用，这里的驱动仍为软件模拟。未验证实物显卡和希沃触控硬件。自动与禁用 WebGL 组核对射线绘制路径、实际画布、遮挡与拾取。下表的球心矩阵来自强制 WebGL 组。</p>
<h2>一、拖动后，原子之间的距离变了吗</h2>
<p>单指连续斜向拖动，中途反向，记录十个位置的画布。三列均为十次采样中不同画面的数量，不是帧率。随后读取 WebGL 在模型视图中的球心，对照原始三维点位，逐一计算所有原子对的直线距离。平移、旋转和相机变焦应保持这些距离。</p>
<section><table><thead><tr><th>分子</th><th>自动</th><th>禁用 WebGL</th><th>优先 WebGL 2</th><th>原子对</th><th>最大距离差 Å</th><th>每球三角形</th></tr></thead><tbody>''']
    def file(g,n):
        p=next(v['evidence']for v in groups[g]['cases']if v['id']==n)
        return screens['raw/'+p]['file']
    def link(f,t):return f'<a href="{f}">{t}</a>'
    def gallery(pairs):
        return '<div class="scenes">'+''.join(f'<figure><a href="{p}"><img src="{p}" alt="{label}"></a><figcaption>{label}</figcaption></figure>'for p,label in pairs)+'</div>'
    for key,title in mols.items():
        obs=result['geometry'][key]
        cells=[title]+[link(file(g,'rotate/'+key),result['frames'][g][key]['frames'])for g in modes]+[obs['pairCount'],format(obs['maxDeviationA'],'.3g'),int(obs['trianglesPerSphere'])]
        tags.append('<tr>'+''.join(f'<td>{x}</td>'for x in cells)+'</tr>')
    tags.append('</tbody></table></section>')
    tags.append(gallery([(file(g,'rotate/C6H6'),names[i]+'，拖动后的苯')for i,g in enumerate(modes)]))
    tags.append('''<h2>二、遮挡前后的原子能否点对</h2>
<p>以氯化氢比例模型为例。按 15° 左转按钮累计点击 0、2、5、12、17 次。按两球与中心视线的交点判断前景，再比对中心颜色和实际点击结果。角度表示相对初始姿态左转的累计量。表中每格依次为理论前景、画面原子、点中原子。</p>
<section><table><thead><tr><th>左转</th><th>自动</th><th>禁用 WebGL</th><th>优先 WebGL 2</th></tr></thead><tbody>''')
    for a in ('0','30','75','180','255'):
        row=[a+'°']
        for g in modes:
            r=result['rays'][g][a]
            row.append(link(file(g,'occlusion/HCl/'+a),' / '.join(r[x]for x in ('expected','visible','picked'))))
        tags.append('<tr>'+''.join(f'<td>{t}</td>'for t in row)+'</tr>')
    tags.append('</tbody></table></section>')
    tags.append(gallery([(file('depth-auto','occlusion/HCl/'+a),'左转 '+a+'°，前景为 '+result['rays']['depth-auto'][a]['visible'])for a in ('0','75','180')]))
    tags.append('''<h2>三、同样大小的球如何投影</h2>
<p>氯气模型向左转 30°。不改变球半径或观察姿态，依次查看两次透视及中间的正交视图。数字是两个氯原子球在画布上的直径，单位为像素。原子实体半径和键长不能从下表推断。</p>
<section><table><thead><tr><th>绘制选择</th><th>透视</th><th>正交</th><th>切回透视</th></tr></thead><tbody>''')
    for i,g in enumerate(modes):
        row=[names[i]]
        for j in ('0','1','2'):
            z=result['projection'][g][j]
            row.append(link(screens['raw/'+z['screenshot']]['file'],' / '.join(map(str,z['diametersPx']))))
        tags.append('<tr>'+''.join(f'<td>{t}</td>'for t in row)+'</tr>')
    tags.append('</tbody></table></section>')
    tags.append(gallery([(screens['raw/'+result['projection']['depth-webgl'][str(i)]['screenshot']]['file'],t)for i,t in enumerate(['透视','正交','切回透视'])]))
    tags.append('<h2>四、模型库缩略图</h2><p>在实际缩略栏和打开的分子库中，检查前四个可见缩略图的画布与绘制调用。以下链接为对应记录截图。整库另见逐项核查中的“模型库缩略图”。</p><nav>')
    for i,g in enumerate(modes):
        rec=next(r for r in groups[g]['cases']if r['id']=='thumbnail/library')
        tags.append(link(file(g,'thumbnail/library'),names[i]+' · 缩略栏'))
        tags.append(link(screens['raw/'+rec['actual']['proof']]['file'],names[i]+' · 模型库'))
    tags.append('</nav><p>原始记录在 raw.zip 的 raw/depth-auto.json、raw/depth-canvas.json、raw/depth-webgl.json、raw/browser-modes.json 和 raw/renderer.json。此补表引用这些记录，不额外计入通过项。</p></main></html>')
    return '\n'.join(tags)
def publish(groups,screens,dest,app=None):
    raw={g:groups[g]for g in [*modes,'browser-modes','renderer']}
    f=(app or Path.cwd())/'dist/data/models.json'
    assert all(d['input']['dist/data/models.json']==sha(f)for d in raw.values())
    data=compare(raw,basis(f));strict(data)
    (dest/'depth.json').write_text(json.dumps(data,ensure_ascii=False,indent=1)+'\n')
    (dest/'depth.html').write_text(render(data,raw,screens))
    return dict(pairs=sum(x['pairCount']for x in data['geometry'].values()),modelsSha=sha(f),geometrySha=sha(dest/'depth.json'),pageSha=sha(dest/'depth.html'))
def verify(summary,src,screens,folder,project):
    raw={g:src('raw/'+g+'.json')for g in [*modes,'browser-modes','renderer']}
    data=load(folder/'depth.json')
    assert all(item['input']['dist/data/models.json']==summary['modelsSha']for item in raw.values())
    if project:
        m=project/'dist/data/models.json'
        assert sha(m)==summary['modelsSha'] and basis(m)==data['positions']
    strict(data);assert compare(raw,data['positions'])==data
    assert render(data,raw,screens)==(folder/'depth.html').read_text()
if __name__=='__main__':
    import argparse
    ap=argparse.ArgumentParser();ap.add_argument('--raw',type=Path,required=True);ap.add_argument('--models',type=Path,required=True)
    o=ap.parse_args();q=compare(documents(o.raw),basis(o.models));strict(q)
    for k,v in q['geometry'].items():print(k,v['pairCount'],v['maxDeviationA'])
