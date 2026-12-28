# 先记录失败，再核对修复结果

以下有开发快照、重跑和工具误差。供复验使用。请在教室打开[本轮模型库](../../ChemistryVision-3D.html)。未发布的错误草稿仅在 [DO-NOT-TEACH.zip](slice-first/DO-NOT-TEACH.zip) 留样。

## P0 · 剖切晶胞曾套用分子提示

在测量模式进入晶体的「内部」，再打开「剖切」。在三种结构中选取当前只显示的两个粒子。故障草稿 `a2c62ce3` 把它们称为「双原子分子」。这样会把晶格局部误解成孤立分子。出错的是解释，原始坐标保持不变。

| 资源 | 所选中心 | 草稿实测 | 修复后实测 | 预期 |
|---|---|---|---|---|
| lab/solid/C | C #1 与 C #2 | 252.2 pm，双原子分子仅测距 | 252.2 pm，当前仅测距 | 金刚石的两个可见格点 |
| lab/solid/Si | Si #1 与 Si #2 | 384.0 pm，双原子分子仅测距 | 384.0 pm，当前仅测距 | 硅晶体的两个可见格点 |
| lab/solid/SiC | C #1 与 C #2 | 307.5 pm，双原子分子仅测距 | 307.5 pm，当前仅测距 | 立方碳化硅中的两个碳中心 |

这里的距离均对应相应立方常规晶胞的 a/√2。两个格点间的距离不能直接当作最近邻键长。第三行尤其不代表 C—Si 键长。

- [初版提示](slice-r50/software/checks.json)只查了部分筛选状态。[扩展到所有少粒子状态](slice-first/software/checks.json)后发现 3 处 P0 和 27 项提示问题。全表包含 223 项状态，12 项只显示一个粒子，3 项只显示两个粒子。
- [修复草稿](slice-fixed/software/checks.json)用相同 15 项重查，108 条断言均通过。[本版软件绘制路径](slice-run/software/checks.json)和[独立复验记录](../independent/筛选与剖切对照.csv)保留了实际操作和读数。氯化钠只显示一个钠离子时提示选「全部」后再测距。
- [第一轮 WebGL](slice-run/webgl/checks.json)完成 14 项后，MgO 的一次重新载入超过 17 秒，[运行中止](qa51-slices.log)。原超时门限下重跑 [WebGL](slice-repeat/webgl/checks.json) 和 [Firefox](slice-repeat/firefox/checks.json) 均完成 15 项。首次超时仍保留，不将未运行的项目算入首轮。

## P2 · 指引、剪贴板与版式

1. 在双原子分子中打开测量，连续选第一和第二个原子，混合另一种模型后再复制给 Kimi。[R50 首轮](before-check/software/checks.json)共 329 条断言，其中 92 项提示不符合预期。[第一轮草稿](preview-check/software/checks.json)仍有 2 项。[下一轮短测](preview2-check/software/checks.json)只核对了 149 条。最终各模式完整检查 20 个场景，分别 329 条断言，见 [WebGL](../diatomic/webgl/checks.json)、[软件绘制](../diatomic/software/checks.json)、[Firefox](../diatomic/firefox/checks.json)和[独立复制记录](../independent/浏览器复制原文.csv)。
2. 核对册早期手机页[底部拥挤](atlas-trial/390-SO4-ion.png)。在 1081×600 和 1200×675，分类按钮内文字所需宽度曾超出 [Chromium 3 px](atlas-check-v2/chromium/result.json) 和 [Firefox 2 px](atlas-check-v3/firefox/result.json)。改版后这两个尺寸均重新检查。见 [Chromium 窄屏](../browser/chromium/1081x600.png)、[Firefox 窄屏](../browser/firefox/1200x675.png)和[手机布局](../browser/firefox/390x844.png)。极小的手机横屏双模型虽能操作，画布高度仍有限。

## P1 风险 · 保留首次未重现的触控读数

- [Firefox 首轮](view-first/firefox/observations.json)跑完 6 项后，水和氨双模型从侧视转回，点清除测量。[立即断言](qa51-angles.log)没有读到预期状态，[现场截图](view-first/firefox/failure.png)保留。[汇总工具](qa51-measure.log)拒收不完整输入。对同一文件重新执行 [18 项 Firefox 操作](view-repeat/firefox/observations.json)，逐一通过。又在 [Firefox](../after-return/firefox/events.json) 和 [Chromium](../after-return/chromium/events.json) 各轮换 12 组，观察清除和复位共 24 次操作。均收到对应按下、抬起、点击和状态变化。
- [样课 Firefox 首次操作](../../../classroom/r51/live/firefox-1366.json)第 4 页，触控结束时未立即读到答案显示。相同网页[连续放映 12 页](../../../classroom/r51/live-repeat/firefox-1366.json)通过，又单独在 [Firefox](../../../classroom/r51/reveal/firefox/checks.json) 和 [Chromium](../../../classroom/r51/reveal/chromium/checks.json) 各开关 24 次。
- 以上两次立即读取失败的原因尚未确定。后续实际重跑成功，仍需在教室复测这两处，并记录首次响应和恢复情况。没有用等待至目标出现的方式覆盖原始断言。

## 验收脚本修正

触控指令发出后，须追踪页面收到的 pointerId。[早期脚本](interrupt-before-contact/webgl/checks.json)在双指变单指时有机会重新按下已离屏的手指，该转接证据撤回。[四种抬指与移动组合](trace-lift.json)查明当前 Chromium CDP 实际释放的编号，修正后分别抬起两根手指中的一根，保留另一根继续移动。新脚本核对位置、编号、捕获与事件顺序，见[有效复测](../interrupt/webgl/checks.json)。工具开发期还发现视口假设和事件目标类型问题，原始记录在 [1](interrupt-1.log)、[2](interrupt-2.log)、[3](interrupt-3.log)。这些记录不计入产品成绩。

## 低并发下的 15 项完整复测

沿用 17 秒的页面超时限制和相同课堂文件。暂停其他可协调的版本导出与媒体任务后重新运行全部 15 项。[软件绘制](../filtered/software/checks.json)、[WebGL](../filtered/webgl/checks.json)、[Firefox](../filtered/firefox/checks.json) 每种配置 108 条断言均通过，包含上次超时的 MgO 与相邻的 SiC 剖切。实际执行摘要见[运行记录](../filtered/idle.log)。共享主机的测试无法保证教室设备上的加载时间。
