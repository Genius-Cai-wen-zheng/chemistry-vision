# 浏览、取材与课堂操作

本轮在 Linux 上用安装程序对应的 `2288ce7ae9` 版程序、本机回环服务、隔离用户目录和离线导出的网页测试。每项有独立命令。[输入资源摘要](inputs.txt)、[程序与证据清单](tests.json)、[全部九次执行的结束时间与退出码](status.tsv)可用于定位本轮结果。

**保留一次超时。** 首轮八个任务中七个一次完成。[首次个人导出](personalqa-1798371402.log)通过 MCP、GUI、个人三维模型插入与 PPTX 解包检查后，在浏览器读取离线 HTML 时等待 load 超过 5 秒。首轮记录没有标明两份网页中的哪一份。其时有多项并发任务，具体原因尚不明确。未更改代码或 5 秒超时，在同一隔离目录用全新临时数据[重跑整项](personalqa.log)，两份网页均成功执行，核对了步序、原图、学习卡、模型与来源。此结果不能证明这项等待在教室电脑上一定低于 5 秒。此处时间均为 UTC，日志中的本地试验路径已替换。

| 怎样操作 | 核对内容 | 记录 |
|---|---|---|
| 建立个人版本 | 选用新稿，查找或排除个人材料，插入实际 PPTX，读取离线稿件的模型与学习卡 | [MCP 与导出](personalqa.log) · [个人稿](rev2-s.png) · [学习卡](revAdvance-s.png) |
| 在界面管理 | 新建、换样式、比较、修改、审核、切换、加入备课夹和导出 | [流程](mineQA.log) · [比较](userCompare-s.png) · [版本](userHistory-s.png) |
| 从 Kimi 说明取样课 | 7 个窗口尺寸检查控件，读取教案、预览、互动课件与 PowerPoint 资料包 | [结果](lesson-dialog/report.json) |
| 保存素材 | 分子、并排对照、晶体等不同操作，检查下载内容与尺寸 | [下载记录](downloads/results.json) |
| 用按钮改变角度 | 四种桌面尺寸各测两种渲染方式，检查目标大小、位置、是否被挡住 | [转动控制](pose-control/results.json) |
| 量键长和键角 | 从三维坐标投影计算实际点击位置，在 10 种屏幕和渲染组合上测试 | [读数](measurements/qa.json) · [命令输出](measurementqa.log) |
| 插入互动页 | 真实离线导出，检查较小画框内的模型、操作区和内嵌行为 | [软件路径](inline/cpu.json) · [WebGL](inline/gpu.json) · [本地文件](inline/file.json) |
| 动画中写板书 | 三类浏览器配置共 30 组，检查书写暂停和退出后的状态 | [软件路径](inkqa/cpu.json) · [WebGL](inkqa/gpu.json) · [Firefox](inkqa/firefox.json) |

从 [source](../../../source/README.md) 构建后，使用临时用户和隔离工作目录运行。将 `URL` 设为本机服务打印的地址。`--online` 会测试额外的个人分子模型来源，不属于课堂离线播放要求。不要把试验数据写入教师的真实资料夹。

```bash
python tools/personalqa.py --online
python tools/mineQA.py
python tools/kimi_dialog_qa.py
python tools/downloadqa.py
python tools/angle_controls.py
python tools/measurementqa.py
python tools/inlineqa.py
python tools/inkqa.py
```

触摸和指针来自浏览器自动化。实际希沃设备的多点触控、驱动、浏览器缩放和末排阅读距离见[现场清单](../../independent/SEEWOCHECK.md)。
