# 课件里的三维对象与放映兼容性

[打开课件里的原生三维对象](../models/inspection/README.md) · [逐帧核查三维转动](../models/rotation/README.md) · [用课堂样例试讲](../classroom/README.md)

以下保留初版全量格式核查。后续增加从课件反读真实三角网格的操作，实测 438 个模型在 19 份新生成的课件中的传递与显示。没有把兼容图片计为原生三维交互。

在 PowerPoint 编辑视图中试用时，选中老师插入的模型，检查是否出现「3D 模型」工具，试着改变朝向并保存副本。兼容播放器可能只显示一张预览图。需要在放映中用手触控、测量和切换模型时，请保留[配套网页](../classroom/README.md)。

这一轮检验 Open XML 文件、对象内容和兼容渲染。Windows 桌面版 PowerPoint、受管教室电脑、手势和外部链接策略尚待现场验收。

## 从课件反查原始素材

从 MCP 导出的素材插入九页测试母稿，生成 231 份批量测试稿和 4 份控制稿。批量稿的 [5,129 个位置](placements.csv) 可按演示 ID 筛选。逐项跟踪幻灯片顺序、对象编号、Open XML 关系、媒体文件和出处，核对[逐份结果](inventory.json)。涉及同一母稿多次使用的素材按插入次数计算。

| 批量素材 | 数量 | 核查 |
| --- | ---: | --- |
| 原生 GLB | 438 | 包含 414 个分子和 24 个晶体或片段。逐个从 3D 对象取回二进制文件，与发行清单对应的 GLB 字节相同。 |
| SVG | 493 | 每项与原文件相同。 |
| MP4 | 663 | 每项与原文件相同。播放器中的自动播放及音视频策略须现场试放。 |
| 分步图 | 3,535 | 2,907 份 SVG 与原文件相同。628 份 PNG 与导出文件字节相同，另与独立解码的 WebP 源图核对尺寸、完整透明度和白底图像。最长边不超过 512 像素的比较图平均绝对差最大 0.287，限值 3.5，色阶 0 至 255。 |

另检查了 [113 个有明确立体标记的嵌入对象](../models/native-stereo-pptx.json)。检查对象位置与投影只能核对课件组合，科学几何另见[模型独立导入](../models/README.md)。

## 文件与兼容渲染

- [插入及投影](all/checks.json)　[调用日志](all/run.log)　[接口定义](all/schema.json)
- [Open XML 检查](all/sdk.log)　[PDF 转换](all/libreoffice-pdf.log)　[对象逐项结果](all/render.json)　[ODP 转换](all/libreoffice-odp.log)

连同原母稿，236 份文件在 Microsoft Open XML SDK 3.5.1 的 Office 2010、2016、2019、Microsoft 365 和原始 XML 检查下均无报错。旧版软件可读兼容分支。模式名称不代表实际安装了这些版本的 Office。

LibreOfficeDev 26.8.0.0.alpha0 将 235 份结果和母稿分别转换为 PDF。4 份控制稿另有 12 个位置，其中一份只检查跳转。共 5,141 个插入位置均有可见变化。用 0.75 倍 PDF 渲染的亮度差至少 12 的像素占比须大于 0.1%，最小实测 2.33%。此项检出空白位置，不能代替逐字审校。

其中 441 处原生模型用相机参数和球体投影推算包围框，和预览图透明通道边界的最大差为 0.813 像素，限值 4 像素。兼容预览与素材合成图的 RGB 平均绝对差最大 8.763，限值 15，色阶 0 至 255。另从转换的 ODP 核对两个出现效果和三处内部链接。

| 实际渲染的测试稿 | 用途 |
| --- | --- |
| [乙醇、甲烷、水和氨](all/glb-001-p1.png) | 核对 4 个不同的模型和取景 |
| [长碳链与苯环](all/glb-193-p5.png) | 包含本次预览差值最大的十六烷 |
| [视频首图](all/mp4-433-p2.png) | 包含本次相对母稿变化最小的区域 |
| [有机推断的分步图](all/steps-3526-p1.png) | 核对同一页多个步骤的位置 |

## 版本与复跑

对应发行清单 `741d29b7e84d9ccf7ec264757a7cb5ff02da133832893ecd753564e26bf9338e`。批量稿从较早的 Linux 测试程序 `491ea1ee50da0e5bedb7499e0b1b776663c39598ad78aae4c915ffff71839100` 产生，已反查上述发行版中的实际素材。后续构建的两个程序各独立跑了控制稿，批量结果只计一次。日志里的工作目录均处理为相对路径。临时输出未随库分发。

| 后续控制测试 | 记录 |
| --- | --- |
| Linux 本机构建 | [运行](native/run.log) · [对象](native/checks.json) · [结构](native/sdk.log) · [渲染](native/render.json) |
| Windows x64 通过 Wine 运行 | [运行](wine/run.log) · [对象](wine/checks.json) · [结构](wine/sdk.log) · [渲染](wine/render.json) |

两次分别通过 5 份文件的结构验证和 12 处插入位置检查。各含 3 个原生 3D 对象，预览最大 RGB 平均误差 3.202 以内。测试使用 .NET SDK 8.0.428，所有 PDF 与 ODP 转换均运行于 Linux。

在[构建后的源码目录](../../source/README.md)中执行。完整测试需要额外临时空间，建议不少于 12 GB。用实际日志中的输出目录替换 `run目录`。

```bash
source env.sh
python tools/pptxqa.py --full
python tools/pptx_inventory.py work/pptxqa/run目录 --repo ..
python tools/native_stereo.py --pptx-dir work/pptxqa/run目录 --out work/native-stereo-pptx.json
```
