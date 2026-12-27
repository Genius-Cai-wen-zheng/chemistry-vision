# 网页课件与批注复验

[更新后的课件入口与原页复查](../update/README.md) · [R49 个人版本与板书](app-r49/README.md) · [R48 基线](app-r48/README.md) · [从 PPTX 实际取出模型](../models/inspection/README.md)

以下为早期前端构建 `fb37c21bd6369d8c`，场景 `75ca6398b267311f`。使用 Playwright 的浏览器触摸输入，全部为桌面模拟。报告中的次数描述测试操作，不能推算教师实机成功率。

## 从第 3 步直接打开

| 过程 | 结果 | 记录 |
| --- | --- | --- |
| 初查 | 698 份导出中，`demos/organic/46` 从第 3 步打开时有一次未在时限内收到回执 | [失败记录](steps/entries-before-all.json) |
| 复现与邻近对照 | 把第 45、46、47 项连续各测两次，18 个步骤均可定位，另 5 个错误输入按预期拒绝 | [邻项数据](steps/organic46-repeat.json) |
| 重跑全套 | 698 份导出，3,535 次指定步骤均得到确认，另 295 个错误输入按预期拒绝 | [逐资源与事件毫秒数](steps/clean-all.json) |

第 46 项前后导出内容相同，摘要 `2436d0fdaca78a4386521dd5f1b68914157d26e7df58062239c92e395f07a19b`。重跑从首次请求至第 3 步回执 564 毫秒。首次未响应的唯一原因未确定。重跑改为由回环地址测相同导出字节，保留旧观测。程序与课件并未为测试延迟而改写化学状态。

在[源码目录](../../source/README.md)构建后，运行以下命令。前两条由真实 MCP 输出互动网页。第三条需要本机应用在 `URL` 指定的端口运行。

```bash
ENTRY_REPEAT=2 ENTRY_LOG=neighbors python tools/entryqa.py demos/organic/45 demos/organic/46 demos/organic/47
ENTRY_LOG=all python tools/entryqa.py --all
URL=http://127.0.0.1:3547/ python tools/inkqa.py
```

## 播放、批注、继续

针对甲烷、水与二氧化碳对照、微观碰撞、电池、离子反应、滴定、平衡与三项探究，记录播放前、运动中、进入批注、画线、恢复后的画布摘要。三组各十项均完成，批注期间底图保持原状。

[Chromium 软件路径](ink/cpu.json) · [Chromium WebGL](ink/gpu.json) · [Firefox 独立文件](ink/firefox.json)

## 单文件示范课

《分子的空间结构与极性》十二页在以下五组浏览器与视口中各检查一次。页面顺序、元素命中、溢出与外部资源均在记录中。1366 × 768 的两组还分别检查了 11 次跳转，样课脚本和重建命令见[开发说明](../../source/README.md)。

| 浏览器 | 检查情况 |
| --- | --- |
| Chromium 156 | [1024 × 600](lesson/chromium-1024.json) · [1366 × 768](lesson/chromium-1366.json) · [1920 × 1080](lesson/chromium-1920.json) · [3840 × 2160](lesson/chromium-3840.json) |
| Firefox 153 | [1366 × 768](lesson/firefox-1366.json) |

[第 4 页](lesson/chromium-1366-4.png) · [第 8 页](lesson/chromium-1366-8.png) · [第 12 页](lesson/firefox-1366-12.png)
