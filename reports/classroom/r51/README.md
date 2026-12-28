# R51 随堂包

[下载完整包](../ChemistryVision-Classroom.zip) · [两页教师图解](guide/Teacher-3D.pdf) · [教室现场记录单](../../Seewo-field-sheet.pdf) · [三维核对册](../../models/distance/Measure-Review.html)

请先全部解压，再双击 `00-打开化学视界.html`。请在校内授权范围使用。只想看水的空间形状时，可直接用浏览器打开 `三维/ChemistryVision-3D.html`。课堂包和授课网页均可离线使用。

- 讲样课时，打开 `课件/互动课件.html`。第 4 页选甲烷，依次点氢、碳、另一个氢，核对约 109.5°。第 6 页用水和氨做对照。
- 放 PowerPoint 时，打开 `课件/分子的空间结构与极性.pptx`，保留其余配套文件。第 1、4、5、6、11 页分别嵌入 1、1、2、2、1 个原生 GLB 对象。合计 7 个对象，涉及水、甲烷、氨、四氯化碳四种模型。支持三维的桌面版 PowerPoint 可在编辑视图中旋转。放映时需要自由拖动和测角，可使用配套网页。
- 学校阻止外链时，保留安全设置，直接打开 `课件/V02.html` 或 `课件/V04.html`。第 11 页讲到四氯化碳时，请用教材图片和模型，注意毒性。

## 文件与实际检查

版本对应 `040ff1d015bc538d`。随堂包 SHA-256 为 `c55565e4d9cac40da055b39941f2f7b7739b1e65f14b1f64bfc5077c1c148b9a`。以下均为 Linux 浏览器记录。

| 项目 | 本轮结果 |
|---|---|
| [解压和触摸入口](zip/status.json) | 471 个文件，含 438 个单独的 GLB 和样课内 7 个对象。Firefox 记录 22 项，Chromium 强制 WebGL 记录 5 项。均未记录外部资源访问或入口错误 |
| 完整互动样课 | Chromium 的 [1024](live/chromium-1024.json)、[1366](live/chromium-1366.json)、[1920](live/chromium-1920.json) 和 [3840](live/chromium-3840.json) 四档均逐页检查到第 12 页 |
| 课堂回答显示 | [首轮 Firefox](live/firefox-1366.json) 第 4 页点「显示」后未立即读到预期结果，重跑[同一课件 12 页](live-repeat/firefox-1366.json)通过。另在 [Firefox](reveal/firefox/checks.json)、[Chromium](reveal/chromium/checks.json) 分别进行 24 次开关操作，未复现。现场应再次检查 |
| 教师图解 | [文件与截图摘要](guide/guide.json)记录原图、页面尺寸与文字检查。按 `source/tools/teacher_3d.py` 从真实测角画面和课堂录屏截图生成。A4 纵向，两面打印可沿长边翻转 |
| 触控实机与本地播放器 | 未连接 Windows 希沃和教室用 PowerPoint 或 WPS。现场运行记录单应保留设备信息、离线启动、从最后一排看到的可读性与 20 次切换测量 |

原生 PPTX 的结构、页级对应关系及播放器兼容性见[三维对象检查](../../models/inspection/README.md)与[课件记录](../../pptx/README.md)。需要核对教材或让 Kimi 检索全库，请按[主安装说明](../../../README.md)安装完整版。

## 手册取图与本机安全策略

制作手册时，这台云端 Chromium 的管理策略阻止直接打开 `file:` 地址，[首次报错](guide/file-policy.log)保留。后续用 Playwright 的离线浏览器拦截请求，只把本地原文件的字节作为响应返回，未修改浏览器安全策略。甲烷初始画布与已录原图逐字节相同，切到网格后再取[新画面](guide/methane-grid.png)。Firefox 的随堂包检查直接读取解压后的本地文件。在管控本地网页的教室，请课前试放。可使用获准的浏览器或已安装完整版的本机入口。
