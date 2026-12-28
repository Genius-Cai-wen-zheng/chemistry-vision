# 测量与转动复核 · R50

[一分钟操作录像](Measure-3D.mp4) · [独立复核报告](independent/独立复核报告.md) · [438 个模型的测量记录](independent/全库逐件核对.csv) · [三种渲染环境的实测汇总](report/summary.json) · [逐场景结果](report/cases.csv)

这里保存测试所用的 [R50 单文件](ChemistryVision-3D.html)。它的 SHA-256 为 `180ad28b38668bc8246833e86731f1d673a985e3a33892077d3d30d6d5f89760`。初版仍会给双原子分子提示「再选一点测角」，也没有为晶胞仅剩一个或两个粒子的情况单独提示。日常使用请从项目首页下载新版。这里的记录只对应本次文件。

## 老师可以这样观察

- 水分子按氢、氧、氢的顺序选择三个原子。正视时三点所在的平面平行于屏幕，读数为 104.5°。侧视时两个氢前后重合。转回可恢复选择时的视角、投影和缩放。
- 甲烷选氢、碳、氢后自由拖动，显示的 109.5° 来自三维原子核坐标。透视画面中的夹角会随观察方向改变。
- 二氧化碳依次选择氧、碳、氧。三个原子共线。横看读到 180°，沿轴观察时三个中心重合。投影重合并不意味着原子消失。
- 只有所选两对原子分别成键时，才把空间角称为键角。晶体中两粒子的中心间距也不能单独证明成键。模型颜色、球棍半径与测量虚线均服务于辨认结构。

## 证据的范围

[空间计算结果](results.json)包含 438 件资产、6,981 个粒子中心、11,764 组连接形成的三点和 834 组附加三点。对每组验证正交投影、刚体旋转、两点投影重叠和双画布普通或镜像联动。113 组为共线特例，1,152 组正视时仍有标记可能被前景挡住。14 件双原子分子没有第三个原子。另有 7 种非法输入应拒绝。计算使用模型中的点与杆，不从图片推断空间角。

独立检查从每件 GLB 解出坐标，另在浏览器中实际选择 1,300 次，比较距离、角度、画面和转回后的像素。424 件可测角的模型中，410 件的三个中心标记在正视时可见，另外 14 件有遮挡，见[逐项说明](independent/独立复核报告.md)。每件的抽查点序可查，未将一次抽查扩展成对任意角度全部像素的保证。

浏览器测试分组保存为 [Chromium 软件三维](browser/software/observations.json)、[Chromium WebGL 2](browser/webgl/observations.json)和 [Firefox 本地文件](browser/firefox/observations.json)。54 个用例共 162 次转向。对所选点的投影，正视夹角与 GLB 空间角最大相差 0.000000854°，侧视首末两点投影的最大间隔小于 0.000001 CSS 像素。转回后逐例比较原始画布。仅对本组测量控件做 44 CSS 像素检查。这是项目建议值。

Linux 浏览器模拟触控，没有学校的希沃大屏。Chromium 在断网的浏览器上下文里截获唯一的文档请求，返回同一文件的本地字节。Firefox 直接打开本地文件。强制 WebGL 允许使用 SwiftShader。高负载及减少动画的用例一并保留，按钮事件到最后一次绘制的最大间隔达 3,020 毫秒。这包括过渡时间，不能换算成手指到屏幕的实测反馈。请在真实教室另录冷启动、后排可读性、放映器和手势。

## 发现的情况及复验

1. [早期计时样本](before/m1/webgl/observations.json)中，甲烷正视按钮点下约 990 毫秒后，采到的画面夹角为 109.77928°，GLB 空间角为 109.47122°。程序读数始终为 109.5°。对[原版](before/ChemistryVision-3D.html)保留固定延迟采样，再等待绘制稳定，[第二轮](before/m2/webgl/observations.json)和[第三轮](before/m3/webgl/observations.json)均得到 109.47122°。新版显示「转动中」，两画布都结束时才解除忙碌标志。自动检查用这个标志和后续帧判断完成，不以角度达到预期作为结束信号。
2. 横屏按钮遮挡、快速切换后误读上一模型的控件、被杆挡住的选点和双原子提示分别见[独立首测与复验](independent/阶段性失败与复测.md)。独立检查按实际控件是否出现重试，保留原始失败行。
3. 最初一次[录像检查](before/load-take0/angle-tour/replay.json)中，水分子正视一节内部仅有 4 帧达到约定的明显变化阈值，少于 5 帧。重录时在点正视之前先自由拖动。新录像[检查记录](angle-tour/replay.json)中该段有 49 帧变化。保留相同阈值。
4. [新录像](Measure-3D.mp4)来自浏览器实际操作的 [WebM](angle-tour/page@297aefe3266f8e436f2bffaa0d422ce6.webm)，删去开头 4.08 秒空白，保留后续 1,502 个连续时间戳。25 帧每秒，60.08 秒。下方增加文字带。帧比较对上方应用区域取亮度样本，未发现空白帧。重复帧也如实保留，编码帧率不等于真实场景刷新率。

## 如何复核

还原仓库 source 开发环境后，在其中执行。若证据另行解压，请把第一个变量改为相应目录。

```bash
E=../reports/models/angles
(cd "$E" && sha256sum --quiet -c SHA256SUMS)
(cd "$E/independent" && sha256sum --quiet -c evidence.sha256)
python -B tools/measure_report.py --evidence "$E" --page "$E/ChemistryVision-3D.html" --out work/r50-record
diff -r "$E/report" work/r50-record
python -B tools/classroom_tour_qa.py --raw-dir "$E/angle-tour" --movie "$E/Measure-3D.mp4" --out work/r50-replay.json
bash "$E/independent/replay/rerun.sh" "$PWD" "$E/ChemistryVision-3D.html" "$PWD/work/independent-replay"
```

重新测量当前开发构建的命令如下。请使用未写入其他结果的目录，勿覆盖上述归档。

```bash
python -B tools/model_pack.py
node tools/measure_views.cjs
python -B tools/measure_view_qa.py
python -B tools/measure_report.py
```

原始数据、检测逻辑和系统假设分别见 `source/tools/measure_views.cjs`、`source/tools/measure_view_qa.py`、`source/tools/angle_tour.py` 及[独立重跑说明](independent/复跑说明.md)。录制时间与浏览器调度有关。更换输入文件时须另外记下文件摘要。
