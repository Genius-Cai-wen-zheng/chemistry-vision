# 三位 PDF 页号在触屏阅读器里的显示

从完整版「硫的转化」的演示 explore/x1-walk132 进入必修一纸书第 108 页，对应 PDF 第 114 页。在浏览器离线模式下点击页码、检查原始图像解码与 PDF 页锚点、用数字键和翻页按钮跳转、关闭原页并返回同一入口。以下测试使用 Linux 模拟视口，希沃 Windows 实机另验。

| 环境 | R48 | 修复版 |
| --- | --- | --- |
| Chromium · 1366 × 768 | ![原显示](reader-baseline/chromium-1366-d1-controls.png) | ![新显示](reader-fixed/chromium-1366-d1-controls.png) |
| Firefox · 1366 × 768 | ![原显示](reader-baseline/firefox-1366-d1-controls.png) | ![新显示](reader-fixed/firefox-1366-d1-controls.png) |

[问题复现](reader-baseline/result.json) · [修复复测](reader-fixed/result.json)

**P2。** 旧版纸书页、实际图片与 PDF 链接正确，但输入框内的三位 PDF 序号会被原生步进箭头挤掉末位。1366 视口下，两款浏览器均能复现 114、108、100、152、118、147 的裁切，1、88、99 未见异常。保留数字输入、键盘方向操作和左右翻页按钮，取消浏览器自带小箭头的占位，为数字预留最小宽度。

先给未修改的实际控件截图，再用同字体、同位置偏移小数的加宽副本作参照。初次探测把 Firefox 的灰色箭头也算入文字宽度。改用亮度小于 135 的深色像素计算加权面积，按亮度低于约 119 的像素计算左右跨度，重新采集基线和候选。目录中每个原尺寸数字框都附有对应的 -wide.png。候选 16 组浏览器及视口中 144 对数字的墨迹面积比都为 1.0，宽度差均为 0 像素。每组另测清空、0、153 和 2.5 的恢复以及实际点上一页、下一页，共 96 次。每次检查页号、原图可解码、PDF 链接和三个控件尺寸。已测的最小视口为 1024 × 600，最大 3840 × 2160，另含 1.25 和 2 倍设备像素比。

在已恢复的 source 目录，安装 Python 依赖与浏览器后执行以下命令。旧版测试应报告裁切并以非零状态退出，候选报告与具体 app.js 和 app.css 的 SHA-256 绑定。Firefox 离线打开本地文件，Chromium 在断网的浏览器上下文里使用原文件字节回应回环地址。

```bash
python tools/reader_digits.py --app dist --out work/reader-digits
```
