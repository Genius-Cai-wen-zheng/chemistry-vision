# 教师常用操作复测

本轮在隔离目录启动 R51 的本机服务并验证十组操作。用于测试的教案、版本和个人资料都在独立测试目录内。每次选用只改变测试账户。以下结果来自 Linux 无头浏览器。触控输入由浏览器模拟，分辨率为视口配置，不能据此认定 Windows 希沃触控和字体显示已经过现场确认。

[执行顺序和退出码](status.tsv) · [运行时输入](inputs.txt) · [脚本与结果文件 SHA-256](tests.json) · [验收流程](../../../../source/acceptance/SEEWOCHECK.md)

| 教师操作 | 这次核对的范围 | 示例 |
|---|---|---|
| 转动模型 | [angle_controls](angle_controls.log) 在 1024 × 600、1024 × 768、1366 × 768 和 1920 × 1080 中使用软件三维与 WebGL，核对按钮和角度变化 | [测量视图](measurements/WebGL-1440-shared.png) |
| 测量 | [measurementqa](measurementqa.log) 使用两条绘制路径，含 3840 宽度、网络结构和双模型 | [逐项记录](measurements/qa.json) |
| 在课件中嵌入三维 | [inlineqa](inlineqa.log) 导出九份演示，在三种浏览器配置检查显示和手势 | [WebGL](inline/gpu.json) · [软件三维](inline/cpu.json) · [本地文件](inline/file.json) |
| 暂停画面和批注 | [inkqa](inkqa.log) 选取十个场景，在两种 Chromium 配置和 Firefox 检查定格、书写和接续 | [碰撞过程](inkqa/firefox-2.png) · [液流偏转](inkqa/gpu-9.png) |
| 修改个人资料 | [mineQA](mineQA.log) 从新建、换风格、比较版本到选用、切换、取材和导出，在 1366 × 768 记录溢出情况 | [依据](userCheck-s.png) · [对照](userCompare-s.png) |
| 请 Kimi 备课 | [kimi_dialog_qa](kimi_dialog_qa.log) 检查七种窗口大小和四份配套文件，窄屏可纵向滚动 | [1920 宽](lesson-dialog/1920.png) · [480 宽](lesson-dialog/480.png) |
| 取用文件 | [downloadqa](downloadqa.log) 双模型、氯化钠、轨道及有机反应检索 | [原始记录](downloads/results.json) |
| 带入个人版本 | [personalqa](personalqa.log) 以测试账户核对 MCP、界面、PPTX 原生对象和离线 HTML 读取 | [个人版本预览](revCard1-s.png) |
| 从教材找素材 | [coverageqa](coverageqa.log) 核对 753 个主题、1,369 项素材、4,874 个图表区域与 778 页，检查 13 个布局 | [目录](coverage-qa/chromium-main.png) · [教材定位](coverage-qa/chromium-reader.png) |
| 切换教学参考 | [guideqa](guideqa.log) 由 MCP 导出 11 项，在两个浏览器各完成 120 项核对。包括电池与电解切换、五种碰撞条件及反应讲解弹窗 | [Chromium](guide-qa/chromium/result.json) · [Firefox](guide-qa/firefox/result.json) |

## 复跑方法

按[源码说明](../../../../source/README.md)在独立目录准备相应浏览器、Python、Node 与程序。切勿让测试使用老师实际的个人资料目录。在 `source` 内还原本版 `dist`，按源码说明运行 `npm ci` 和 `bash build.sh` 写入构建标识，再执行以下准备操作。若已经按源码说明构建并核对过本机程序，可以沿用 `work/chemview`。

```bash
source env.sh
bash tools/server.sh
python -B tools/coverage_report.py
work/chemview --root "$PWD/dist" serve --no-open
```

记录本机服务显示的回环网址。在同一目录的新终端执行以下命令，并把 `URL` 设为本机实际地址，保留末尾的斜线。

```bash
set -e
source env.sh
export URL=http://127.0.0.1:50761/
for task in angle_controls measurementqa inlineqa inkqa mineQA kimi_dialog_qa downloadqa personalqa coverageqa guideqa
do
  python -B "tools/$task.py"
done
```

本轮 `personalqa` 另加了 `--online`，借助公开 PubChem 来源核对溴乙烷素材。复现该项时使用 `python -B tools/personalqa.py --online`。其余界面检查不以 Kimi 模型联网应答为条件。这里的 MCP 及课件验证不含 Windows 桌面放映或付费模型推理。
