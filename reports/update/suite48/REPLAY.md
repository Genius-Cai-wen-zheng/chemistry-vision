# 本版功能补验复跑

## 核对存档

保留 `suite48` 与 `science48` 两个同级目录，在 `suite48` 中执行下列命令。校验脚本只用 Python 3.12 标准库。可选的 Node.js 脚本在内存里核对检索筛选、分页和五种分子的跳转。

```bash
sha256sum --check --quiet SHA256SUMS.txt
python -B verify.py
node replay/inspect_viewer.cjs
```

[逐项清单](coverage.csv) 的“证据文件”列可直接查阅 [原始档案](raw.zip) 中的路径。以 `../science48/` 起始的文件直接在同级目录。序号从 1 起，在 JSON 的 `cases` 数组内计数。独立基准的 JSON 顶层就是数组。截图保存为短文件名，档案内的 `images.json` 保留原路径、短路径和 SHA-256。未随报告重复分发的教学文件名与摘要列于 `not-redistributed.json`。

[课件与来源](assets.csv) 保留同级科学检查中的原始资产台账，后面增加类别代码和相关检查组的记录序号与结论。各单元格以“序号·结论”显示，对应原始记录包同名试验组（科学记录在同级目录）。留空表示该资源不属于这一列的核查范围。点测按点选、读数、标注和复位的顺序列出。此表用于查找记录，每列会重复覆盖同一资源，不据此累计总成绩。

[分步出处对照](steps.csv) 以专题编号与步号组成联合键，核对课件、离线 HTML 和实际 PNG、SVG 导出。教材图像按原书页对应 JS 解码后的字节摘要核验。

[三点测量](measured.csv) 收录实际点击后的原始距离和角度文字。脚本重新从模型源文件按点号选出三维坐标，统一换算到 Å，用向量叉积模长及点积的 atan2 复算三点几何角，再以 0.1 pm、0.1° 显示精度核对。投影位置只用于把触点落到可见原子。该表重用已列检查组，不另算试题数。分子晶体碘的第三个点来自另一分子，所列角度只表示空间几何关系。

## 重新测试程序

在具备原项目工具和授权教材的 Linux x86_64 开发环境中执行，教师上课无需此环境。需同版源码和 `acceptance`、完整的 `dist`、`work/build/scene-version.json`、课本、Linux 本机程序，以及带 `distribution.json`、`runtime` 与 `source/pack` 的发行树。需要 Python 3.12 与 `acceptance/requirements.txt` 中的依赖、Playwright Firefox、系统 Chromium、Node.js、FFmpeg、LibreOffice、Poppler。各组实际版本与输入摘要在原始结果内。复验器会拒绝覆盖同名记录。

设 `REPO` 为发行树根目录，`E` 为本报告目录。从项目根目录开始。依次运行各个检查批次。下面的命令优先直接使用发行树中的 Linux x64 程序。为复现浏览器前端选择，默认环境、禁用 WebGL 和强制 WebGL 的参数分别由对应测试脚本设置。运行时避免同时扫描临时目录，尤其在资料范围检查中，以免目录盘点混入文件访问事件。

```bash
source env.sh
unset CHEM_SRC CHEM_DIST
REPO=work/repo
E="$REPO/reports/update/suite48"
S="$(dirname "$E")/science48"
R="$E/replay"
O="$(mktemp -d work/seewo-audit/independent-XXXXXX)"
cp "$R/relay.py" "$O/"
python -B "$R/fixture.py" --repo "$REPO" --science "$S" --out "$O"
python -B "$R/relay.py" explicit --name lesson-files --case lesson_files --out "$O"
unzip -p "$E/raw.zip" control/before-media.json > "$O/before-media.json"
python -B "$R/relay.py" explicit --name media --case "media --reuse-decoded $O/before-media.json" --out "$O"
CHEM_DIST="$O/runtime/dist" python -B "$R/relay.py" native --out "$O"
bash "$R/functional.sh" "$O" source classroom playback layouts slides export
```

若要把所有媒体从头解码，可在新建的结果目录中用 `python -B acceptance/run.py --group media --out "$O/raw"` 代替上面的媒体行。这项工作单独占用解码时间。复核历史样本来源时，`control/before-media.json` 须为完全解码的第一代记录，文件 SHA-256 应为 `2e00db69146a465da70875454044f2934a642daa58bad22c953c53c55993a1a2`。只在同名原件摘要相同时引用既有解码数据。SVG、文件清单、状态、图注及数据库关联会重查。

运行器的 `control` 子目录按批次列出实际原命令、起止时间、退出码和结果摘要。单项记录内的 `work/seewo-audit/current` 为默认示例路径，独立运行时应替换成新的结果目录。依赖前置结果的检查请保留批次次序，例如分步题页依赖讲评复核，分子语义依赖逐页浏览，独立课件交互依赖真实导出。首轮另外运行了本地开发程序作为对照。其与发行程序的结果比较在档案内 `control/native-comparison.json`。对照原件单列，不重复计入通过数。

## 补测页码输入框

[页码证据](pages.html) 独立于原验收表。下面的第一条命令在两款浏览器依次执行 1366、1024、1920、3840 宽的相同流程。第二条关闭 Chromium 加速，补测小屏与 4K。每组保留输入值、归属页、左右翻页动作、原始 PNG、元素尺寸及离线状态。首次 4K 自动截取输入框超时会在完整保存记录后返回非零，保留原始记录再执行其余命令。可用 `--proofs` 从 PNG 重新计算深色笔画像素，结合原图确认。该统计仅用于定位异常，不表示在教室后排已经读清文字。

```bash
python -B "$R/page_number.py" --dist dist --out "$O/page-control"
python -B "$R/page_retry.py" --dist dist --out "$O/page-gpuoff" --engine chromium --width 3840 --width 1024 --disable-gpu
python -B "$R/page_assess.py" --pages "$O/page-control" --out "$O/control/pages-summary.json" --proofs
python -B "$R/page_assess.py" --pages "$O/page-gpuoff" --out "$O/control/pages-gpuoff.json" --proofs
```

## 另测桌面计时

在其他浏览器、编码和导出任务结束后单独运行 `bash "$R/low-load.sh" "$O"`。脚本通过同一批次导出的六个教学页复查本地文件入口，另开浏览器测试默认模式、关闭加速、三种绘制设置各 20 次往返，以及独立冷启动和真实 Linux 服务。只要存在超出目标的计时，批次可返回非零，须逐项检查记录。桌面计时与真实设备分开。

低负载测试也结束后，可把当前结果合起来核对原始清单、素材、课程与分步出处对应关系。该步骤不会开启浏览器或重新执行教学演示。

```bash
CHEM_DIST="$O/runtime/dist" python -B "$R/consistency.py" --root "$O" --science "$S" --out "$O/control/consistency.json"
python -B "$R/join_steps.py" --raw "$O/raw" --science "$S" --out "$O/steps.csv"
python -B "$R/measured.py" --raw "$O/raw" --models dist/data/models.json --out "$O/measured.csv"
python -B "$R/depth_index.py" --raw "$O/raw" --models dist/data/models.json
python -B "$R/frame_probe.py" --root "$O" --out "$O/control/frame-observations.json"
```

## 结果边界

`fixture.py` 在结果目录内建立同一文件系统的硬链接，逐一核对清单中 17,215 个文件，另放入发行版 x64 主程序和 3 个批处理入口，以及 778 张已核对发行版页图字节的测试对照图片。原课本、程序和分发目录均不接收导出内容。导出的 PNG、SVG、HTML、PPTX 及静态预览只在本轮专用工作区中处理。报告不重复打包整册教材或独立授课文件。

`catalog.py` 使用上一轮的 `records.js`、`summary.json` 和 `raw.zip` 提取核查组、编号、级别及预期摘要，`previous.py` 读取当时的历史问题和首次解码记录。原始检索数据按 JSON 读取。课件内容变化或旧断言失效须保留原始失败，逐项判断。现场操作单必须由教师在实际终端完成。此处的 Linux 断网模拟与浏览器帧间隔不能代替手指接触到屏幕反馈的实拍，也不能代替 Windows、希沃白板、PowerPoint 或 WPS 的真实放映。
