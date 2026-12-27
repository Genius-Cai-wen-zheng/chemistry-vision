"""Generate a short Chinese summary with direct links to the model records."""
from pathlib import Path
import json,re,hashlib
out=Path(__file__).resolve().parent
def read(p):return json.loads((out/p).read_text())
def make():
    doc=read('results.json');axes=read('axis-results.json');a=doc['countByMode']['software'];g=doc['countByMode']['gpu'];t=doc['total']
    inp=read('inputs.json');shape=read('shape-results.json')
    assert doc['acceptance']=='pass' and not doc['issues']
    assert t['wrongPicks']==0 and t['far']==0 and a['raw']==0
    rigid=sum(row['matched'] for row in axes.values());disjoint=sum(row['robust'] for row in axes.values())
    gap=[i['endGap']for i in axes['software']['cases']]
    browser=read('full/'+doc['batches']['gpu'][0]+'.json')
    files=sorted((out/'full/selected').glob('*.png'))
    surface=read('surface-results.json')['summary']
    diag='、'.join(f"{case['id'].rsplit('/',1)[1]}（{case['order']} 杆）" for case in axes['software']['cases'])
    high=g['highestRawRate'];sample=high[1][0];frame='旋转前' if not high[1][1] else '旋转后'
    sub=read('subpixel.json')
    assert sub['cases']==g['additional128Check']
    example=next((x for x in sub['details'] if x['id'].endswith('HNO2')),None)
    subnote=(f"若把整个邻域也按 128 二值化，仍有 {sub['cases']} 个点与理论中心射线不符。对每个像素再按 32 × 32 个子样本积分，{sub['areaAgrees']} 个点的面积判定符合实际。"
             if sub['cases'] else '整个邻域也按 128 二值化时未见额外差异。')
    if sub.get('guides'):
        subnote+=f"其中 {sub['guides']} 个点只涉及晶胞线，计入线的不透明度 0.7 后，全部 {sub['cases']} 个点中有 {sub['opacityAgrees']} 个符合实测二值。"
    if example:
        subnote+=f"例如，亚硝酸旋转后，像素 {tuple(example['pixel'])} 的中心射线穿过两根键杆的窄隙，但该像素 {example['predictedArea']:.2%} 的面积被杆覆盖。"
    if sub.get('revisited'):
        subnote+=f"另在浏览器中复拍 {sub['revisited']} 个涉及该诊断的模型，{sub['sameAlpha']} 个模型复拍前后两张图的透明度摘要均与主测试一致。"
    colour=read('colour-depth.json')
    cs=colour['software'];cg=colour['gpu']
    sy=read('symbol-visibility.json');sym=sy['software']['totals'];symg=sy['gpu']['totals']
    tc=read('rod-taps.json')
    ts=tc['software'];tg=tc['gpu']
    cross=''
    if (out/'release-compare.json').exists():
        cr=read('release-compare.json')
        assert cr['assets']==cr['identicalGlb']==438 and cr['modelsSameBytes']
        cross='[逐项比对](release-compare.json)确认 R45 和本次构建的 models.json 和 438 个 GLB 逐字节相同。资源目录文件有更新，涉及单视图的 438 项记录相同。'
        if (out/'capture-compare.json').exists():
            proven=read('capture-compare.json')
            cross+=f"在两次独立采集的同角度画面中，软件 {proven['software']['counts']['sameCanvas']} / 876 帧和 WebGL {proven['gpu']['counts']['sameCanvas']} / 876 帧的 PNG 字节摘要一致。详见[画布比较](capture-compare.json)。"
    
    raster=read('raster.json');pix=raster['stats']
    assert g['raw']==pix['raw']
    bound=(f"每处都能在距采样中心不超过 {raster['largestSampledDistance']:.3f} 个画布像素处找到前后景发生变化的射线。"
           if not raster['beyondOne'] else f"其中 {len(raster['beyondOne'])} 处未能在距中心 1 个画布像素以内找到相反射线，已单列复查。")
    gl_cap=read('axis/gpu.json')['capabilities']
    quant=f"作为补充，按 1/16 像素取整顶点、逐个检测网格三角形的 4 个子点并按左上填充规则计数，{pix['solidQuantizedTopLeft']:,} / {pix['solid']:,} 处与实际透明度相差不超过 1。另行查询的 WebGL 上下文报告每像素 {gl_cap['samples']} 个样本、子像素精度 {gl_cap['subpixelBits']} 位。"
    if raster['remainingAlphaCases']:quant+=f"尚有 {len(raster['remainingAlphaCases'])} 处未逐值吻合，索引见 remainingAlphaCases。"
    if pix['guides']:quant+=f"另外 {pix['guides']} 处涉及半透明晶胞辅助线，按线宽单独比对轮廓。其中 {pix.get('isolatedGuide',0)} 处仅涉及辅助线，{pix.get('guideAlphaQuarters',0)} 处的实际透明度与 0.7 不透明度下按四分之一像素计的覆盖相差不超过 1 级。"
    quant+=f"在左下角为坐标原点的画布上，把恰落在三角形左边或下边的点算作覆盖，实体网格的 {pix['solidQuantizedBottomLeft']:,} / {pix['solid']:,} 处达到同样精度。四种边界规则的结果都保留。这些额外测算来自观察差异后的诊断。"
    if pix['isolatedGuide']:
        quant+=f"在仅触及辅助线的点中，用 4 个子样本按相交线数叠加透明度，{pix['isolatedGuide4x']} / {pix['isolatedGuide']} 处在 1 级之内。实际线段光栅化与世界坐标细圆柱的覆盖存在差异。"
        special=[(r,e)for r in raster['details']for e in r['events']if e['guideOnly']and max(e['guideCounts'])>1 and abs(e['guideAlpha4x']-e['actualAlpha'])<=1 and e['actualAlpha']==103]
        if special:
            r,e=special[0]
            quant+=f"在 {r['id'].split('/')[-1]} 的像素 {tuple(e['xy'])}，两条线有交叠，预测透明度 {e['guideAlpha4x']:.2f}，实测 {e['actualAlpha']}。"
    unresolved=[i for i in sub['details'] if not i['opacityMatchesBinary']]
    if unresolved:
        lookup={(r['id'],r['frame'],e['index']):e for r in raster['details']for e in r['events']}
        matched=sum(abs(lookup[(i['id'],i['step'],i['sample'])]['approxQuantized'][2]*255-i['alpha'])<=1 for i in unresolved)
        names='、'.join(i['id'].rsplit('/',1)[-1]for i in unresolved)
        subnote+=f"按面积计仍有差异的 {len(unresolved)} 个点涉及 {names}，其中 {matched} 个与四点采样、左下规则的透明度相差不超过 1 级。"
    quant=quant.replace('另外 ','\n\n另外 ').replace('在左下角为坐标原点的画布上','\n\n在左下角为坐标原点的画布上').replace('在仅触及辅助线的点中','\n\n在仅触及辅助线的点中')
    if pix['guides']:
        quant+=f"\n\n另从 GLB 的线段端点直接投影，在屏幕空间生成一个像素宽的矩形，再与实心三角形按子样本叠加。涉及晶胞线的 {pix['guides']} 处中，{pix['screenLinesWithinOne']} 处的透明度与实测差值不超过 1 级。"
        if raster.get('screenLineExceptions'):
            quant+=f"其余 {len(raster['screenLineExceptions'])} 处保留坐标和透明度差异，见 screenLineExceptions。"
    lines=read('line-depth.json');ls=lines['summary']
    line_note=(f"**透明线交叠时的深度。** [另行复算](line-depth.json)按 GLB 中的线段顺序逐个处理四个子样本，"
               f"仅在通过深度测试后累加不透明度。涉及线框的 {ls['orderedAlphaWithinOne']} / {ls['probes']} 处与实测的差异不超过 1 级，"
               f"最大差异 {ls['maxAbsoluteError']:.3f} 级。把线段顺序反转作对照，{ls['reversedAlphaWithinOne']} / {ls['probes']} 处达到同样精度。")
    crossings=[e for e in lines['details'] if e['overlap']]
    if crossings:
        line_note+='\n\n| 交叠模型 / 姿态 | 画布像素 | 直接叠加 | 有深度写入 | 反转顺序 | 实测 alpha |\n| --- | --- | ---: | ---: | ---: | ---: |'
        for e in crossings:
            turn_label='旋转后' if e['turn']else '起始'
            line_note+=f"\n| {e['id'].rsplit('/',1)[-1]} / {turn_label} | {tuple(e['pixel'])} | {e['simpleAlpha']:.2f} | {e['orderedAlpha']:.2f} | {e['reversedAlpha']:.2f} | {e['observed']} |"
        single=next((e for e in crossings if e['skipped']),None)
        if single:
            dropped=single['skipped'][0]
            line_note+=f"\n\n在坐标 {tuple(single['pixel'])} 处，一个子样本已记录前方线的深度 {dropped['stored']:.3f}，后续第 {dropped['line']} 条线在该处的深度为 {dropped['rejected']:.3f}，被前方线挡住。两条线在这里仅能计入一层。以上为这两张画面的补充解释，提前设定的验收条件保持不变。"
    count,(target,turn)=a['deepestOverlap']
    item=next(row for row in map(json.loads,(out/'full/software.jsonl').read_text().splitlines()) if row['id']==target)
    pick=item['frames'][turn]['pick']
    example_name=read('../../screen-source/dist/data/models.json')[target]['name']
    layered=f"在 {example_name} 的{'旋转后' if turn else '起始'}视角，穿过 #{pick['centre']} 投影中心的射线经过 {count} 个球。两条路径都选中了最近的 #{pick['actual']}。"
    text=f"""# 438 个三维模型全量旋转复核

**构建 {doc['scene']['build']}。** 逐一打开 414 个分子和 24 个晶体或离子，分别在软件射线和 WebGL 2 路径中拖动。两条路径都核对了全部 438 个单视图的旋转前后实际画布，主测试未发现超出判定阈值的模型。另有 8 组多重键定向试验，单独统计。

[查看原始画布样图](gallery.html)　[汇总](results.json)　[输入与文件哈希](inputs.json)　[软件逐项记录](full/software.jsonl)　[WebGL 逐项记录](full/gpu.jsonl)

**这两条路径都在实时计算三维几何。** 核读实现时，WebGL 路径的 render3d.js 用 buildGL 建立球和圆柱网格，将鼠标位移换算为旋转，对整个模型组更新同一四元数。软件路径的 raycast.js 在当前视角计算球面和圆柱深度。下方的任意方向拖动、前后遮挡和多重键侧视试验对应这两种计算。未观察到依靠预先绘制的角度图切换来代替旋转的迹象。前端在单视图内使用内置模型，独立核验程序另从导出的 GLB 读取几何。

{cross}

## 全量结果

| 检查项 | 软件射线 | WebGL 2 |
| --- | ---: | ---: |
| 单视图 / 帧数 | {a['objects']} / {a['frames']} | {g['objects']} / {g['frames']} |
| 透视 / 正交模型数 | {a['perspective']} / {a['orthographic']} | {g['perspective']} / {g['orthographic']} |
| 射线采样 | {a['n']:,} | {g['n']:,} |
| 最先击中球 / 实体杆 / 辅助线 | {a['sphere']:,} / {a['rod']:,} / {a['guides']:,} | {g['sphere']:,} / {g['rod']:,} / {g['guides']:,} |
| 轮廓二值差异点 | {a['raw']:,} | {g['raw']:,}（{g['raw']/g['n']:.3%}） |
| 一像素内仍找不到相符覆盖 | {a['far']} | {g['far']} |
| 测量栏编号符合前景球 | {a['picked']-a['wrongPicks']} / {a['picked']} | {g['picked']-g['wrongPicks']} / {g['picked']} |
| 点击射线同时穿过多个球 | {a['throughTwoOrMore']} | {g['throughTwoOrMore']} |
| 点在后球中心、正确选中前球 | {a['differentFromCentre']} | {g['differentFromCentre']} |

每个模型都通过真实鼠标事件完成一次横纵位移均非零的拖动，转角覆盖 {a['minDegrees']:.2f}° 至 {a['maxDegrees']:.2f}°。每个对象在两条路径使用相同的投影和拖动。主测试共 {t['frames']:,} 帧、{t['n']:,} 个射线样本、{t['picked']:,} 次点击。两条路径在同一位置完成的测试分别计数。{layered}

**边界和邻近样本。** WebGL 二值差异占比最高的是 {sample} 的{frame}，占该帧 {high[0]:.3%}。判定先以 alpha ≥ 128 表示前景，二值不符的位置再看 3 × 3 邻域。预测前景时邻域应有非零覆盖，预测背景时应有未完全覆盖的像素。所有差异均保留原始 alpha 和邻域极值。软件路径要求二值差异为零。两条路径均要求原子编号无错、画布占用轮廓至少变化 20 个像素、固定采样网格至少有 3 个位置在前后帧均吻合且确实发生变化。WebGL 另要求单帧原始差异不超过 3.5%。实际最少的有效网格变化为软件 {a['lowestMoved'][0]} 个、WebGL {g['lowestMoved'][0]} 个。[边界样本](full/gpu-boundary.json)和[最小变化样本](full/gpu-subtle.json)可在样图库定位。

[逐点边缘复算](raster.json)对每处原始差异都记录了几何中心、面积采样和有限网格的预测。实际透明度介于 0 和 255 之间的有 {pix['actualPartial']:,} 个，其中 {pix['halfAlpha']:,} 个刚好是 128。{bound}用 4 个子样本近似网格边缘时，不涉及晶胞辅助线的 {pix['solid']:,} 处中，{pix['solidAlpha4xB']:,} 处与实际透明度相差不超过 1。{quant}这里的 4 点位置只是诊断假设，未用它替代上述验收阈值。

{line_note}

[子像素诊断](subpixel.json)保留较严格的补充结果。{subnote}

**实际三角网格。** 从每份 GLB 的二进制部分解出顶点、法线和三角形索引，核对引用网格和变换。文件中共用 {surface['distinctBuffers']} 种基础几何，按节点实例合计 {surface['trianglesInstanced']:,} 个三角面。合并接缝重合点后，每条棱都由方向相反的两个面共享。各模型逐个原子与模型 JSON 对照，除整体平移之外的最大坐标差为 {surface['maxTranslationSpread']:.3g} 个模型单位，未见导出时发生镜像或错序。[网格核验](surface-results.json)记录每个模型的实例和基础网格。

**额外的空间接触核对。** 全部 GLB 共 {shape['atoms']:,} 个球、{shape['ordinaryRods']:,} 根普通连接杆、{shape['otherRods']:,} 根环内圆或氢键分段、{shape['cellLines']} 条晶胞辅助线。默认球棍表示下未发现球面重叠，也未发现普通连接杆穿过非端点球。每根杆的端面都落入对应的端点球。该项由 [GLB 几何](shape-results.json) 单独复算，未把氢键虚线、环内圆或晶胞框当作普通连接杆。

**杆遮住球心时的成对点击。** 逐帧筛查全部姿态，要求前方杆遮住球心且同一个球仍有可稳定点击的露出部分。软件路径在 {ts['testedModels']} 个模型中执行 {ts['pairs']} 对，WebGL 路径在 {tg['testedModels']} 个模型中执行 {tg['pairs']} 对。全部遮挡点均无选中结果，露出点均正确选中后方球。每条路径另有 {ts['excludedAtoms']} 个候选达不到安全间距要求，未作为配对试验。[配对记录](rod-taps.json)与主点击次数分开。

**前后遮挡的颜色旁证。** 对全部主测试画布的颜色进行筛查，两条路径分别检查 {cs['testedFrames']} 帧和 {cg['testedFrames']} 帧。先依据 GLB 几何和材质筛出前后球颜色有明确区别的重叠点，再读取实际 RGB。软件覆盖 {cs['models']} 个模型，{cs['clear']} / {cs['probes']} 个点呈现预期前景色。WebGL 覆盖 {cg['models']} 个模型，{cg['clear']} / {cg['probes']} 个点呈现预期前景色。[记录](colour-depth.json)包含每个点、前后球号和颜色。此项只为有足够色差的遮挡提供旁证，不能区分同色球。

## 多重键的分杆会随分子旋转

对乙炔、乙烯、丙烯腈的两处不同键、E/Z-1,2-二氯乙烯、二氧化碳和氢氰酸额外各做一次定向旋转。由 GLB 中平行分杆的轴间向量推算拖动方向，在正交投影下令它们趋于重合。旋转后，两外侧杆的投影中心距最大为 {max(gap):.3f} CSS 像素。

另算一个对照，保留原子、键轴、长度和杆径，只把这组平行杆强制转回面向屏幕、保持分离的方向。取两种预测明确相反、且周围半径 1.25 画布像素的 8 个方向上各自预测都不变的点。两条渲染路径的 {disjoint:,} 个判别点中，有 {rigid:,} 个符合实际三维刚体旋转。此项只在额外 8 组试验中作定向判别，未假设所有角度都能看见两杆或三杆。详见 [定向试验汇总](axis-results.json)、[软件原始数据](axis/software.json)和 [WebGL 原始数据](axis/gpu.json)。

## 前景杆遮挡的额外点取

在 C₆₀、黑磷和葡萄糖模型中，另外选取前景杆遮住后方球心的视线。每对测试先点击覆盖球心的杆，再点击同一后方球仍然露出的区域。软件和 WebGL 分别执行 {axes['software']['occlusionPairs']} 对和 {axes['gpu']['occlusionPairs']} 对。点击前景杆均没有选中后方原子，点击露出球面均选中该原子。包括之前发现问题的 C₆₀ 初始透视视角，杆 #40 挡住原子 #58。上述点击不计入主测试次数。

## 元素符号与遮挡

在 C₆₀、黑磷、葡萄糖、E/Z-1,2-二氯乙烯和氢氰酸中，另外开启元素或粒子符号。软件和 WebGL 各检查 {sy['software']['frames']} 个姿态。由 GLB 球心投影和最近交点判断应显示的符号，再用相同浏览器字体在独立的离屏画布排字，和实际透明标记层逐像素比较。初次使用全白字参考图，软件与 WebGL 分别有 {sym['whiteMaskMismatch']} 和 {symg['whiteMaskMismatch']} 个边缘像素的透明度跨过二值阈值。另开空白离线页，复现原始参考图后，只把文字颜色改为界面实际采用的深浅配色，保持位置、字号、深度顺序和判定标准不变。两项结果均保留在[字色对照](glyph-reference.json)。

每条路径预计显示 {sym['visibleLabels']} 个符号，另有 {sym['byRod']} 个球心被杆挡住，{sym['bySphere']} 个球心被前球挡住。采用界面对应字色后，软件和 WebGL 在符号层的透明度二值差异分别为 {sym['binaryMismatch']} 和 {symg['binaryMismatch']} 像素。进一步逐像素比较四通道，实际符号层与对应字色的参考图分别有 {sym['rgbaMismatchPixels']} 和 {symg['rgbaMismatchPixels']} 个不同像素。C₆₀ 的 #58 是被杆挡住的例子。[符号抽检](symbol-visibility.json)记录每个姿态的结果。画廊保留底图及对应的实际透明符号层。

## 复算依据和边界

- 主画布来自独立回环服务上的原始页面。浏览器只允许加载首页、样式表和应用脚本，首屏载入后断网。逐批核对实际脚本响应的 SHA-256。未修改产品代码或替换渲染器。
- 独立解码 GLB 场景根节点、球心和圆柱的旋转、平移、尺度。拖动矩阵作用于所有球和杆。用实际视口推算相机射线，求球面和有限圆柱的最近交点。晶胞辅助线按界面线宽处理。抽样覆盖固定 37 × 33 网格、每个球心及每根实体杆的 ¼、½、¾ 位置，映射到像素中心并去重。实际像素来自主画布 PNG，测量栏和数字标记在画布之外。
- 点取优先选择会穿过多个球的射线，并检查目标周围 8 个方向仍落在同一前景球上。每次点击后读取测量栏实际编号，随即清除选择。抽检对象是可见球面，未穷尽空白区域的触控吸附、所有遮挡和全部角度。
- Chromium {browser['browser']}，视口 {inp['viewport'][0]} × {inp['viewport'][1]}，DPR 1。WebGL 2 由 ANGLE SwiftShader 模拟。此记录只支持本次构建、默认球棍单视图及这些姿态的几何与选取结论，未覆盖教师 Windows 真机、实体 GPU、触摸屏、真实帧率或化学数据来源的重新审定。
- [复测说明](README.md)列出断点续跑方法、逐项字段与复算入口。全量阶段仅保留 {len(files)} 个代表性、极值或遮挡配对用的原始 PNG，所有模型均保留预期与实测压缩位图、逐采样点 RGBA、差异坐标、姿态、画布摘要和点击信息。
"""
    for name in re.findall(r'\]\(([^)]+)\)',text):assert (out/name).exists(),name
    (out/'REPORT.md').write_text(text)
if __name__=='__main__':make()
