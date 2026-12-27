# R49 复核方法

## 只读核对现有证据

从报告所在目录运行以下命令，保留同一级的 `suite48` 和 `science48`。要求 Python 3.11 以上，并保留 R48 目录中的 raw.zip。此步读取已归档文件，不重新打开浏览器或运行受测程序。报告内部的核对无法替代从可信来源取得发布清单。

```bash
python -B verify.py
sha256sum -c SHA256SUMS.txt
```

`verify.py` 只用 Python 标准库即可核对两份压缩清单、17,215 条包内文件的记录、两份问答监测记录、安装验收对照、原图引用、页号笔画分析、434 步的点击记录、导出课件内容与教师演练记录。核对时可额外传 `--project` 指向同一版工程，比较验收程序的 SHA-256。页面截图与计算明细可用[原书对照](controls.html)逐条查看。

## 重做当前版本的实际测试

本轮使用 Linux x86_64、Python 3.12、项目的 `acceptance` 依赖、Chromium、Playwright Firefox、Linux 的文件访问通知、LibreOffice、FFmpeg 和 ffprobe。以下命令从具备同版程序、素材和已授权教材的工程根目录执行。R49 开发目录须含 `dist`、`src`、`pack`、`work/chemview`、`work/build/scene-version.json`。输入的程序与发布文件须符合 R49 实际发行清单。课本对照目录 `REF` 需要 778 张 `pages/<册>/<PDF 页>.webp`，脚本会另行从发行版 JS 解出图片并逐个核对摘要。脚本为节省空间使用硬链接，工作目录与素材须在同一文件系统。测试全程不改原件。为复现旧版与新版差异，不同版本的输出不得写进彼此的发布目录。

设 `REPO` 为含本报告的发行目录，`NEW` 为已核对的 R49 开发目录，`REF` 为课本对照根目录。以下按当前开发环境的相对位置举例。

```bash
source env.sh
unset CHEM_SRC CHEM_DIST
REPO=work/repo
NEW=work/ver49/project
REF=dist
E="$REPO/reports/update/suite49"
S="$(dirname "$E")/science48"
B="$(dirname "$E")/suite48"
O="$(mktemp -d work/seewo-audit/r49-XXXXXX)"
cp "$E/"*.py "$E/"*.sh "$O/"
cp -R "$E/fixtures" "$E/assembly" "$O/"
mkdir "$O/raw"
python -B "$O/replica.py" --assembly "$O/assembly" --science "$S" --source "$NEW" --reference "$REF" --out "$O"
python -B "$O/hook_replay.py" --version after --source "$O/runtime" --out "$O/raw/after.json"
CHEM_DIST="$O/runtime/dist" CHEM_SRC="$NEW/src" python -B acceptance/scope_boundary.py --out "$O/raw"
CHEM_DIST="$O/runtime/dist" CHEM_SRC="$NEW/src" python -B acceptance/launchers.py --out "$O/raw"
python -B "$O/lookup.py" --version after --source "$O/runtime" --hooks "$O/raw/after.json" --out "$O/look-after"
python -B "$O/ratings.py" --science "$S" --dist "$O/runtime/dist" --out "$O/d07"
bash "$O/browser.sh" "$O" "$NEW"
# 若上行因截图等待超时返回非零，先查 raw/pages.log，保留现场再做下面的独立重试。
python -B "$O/page_compare.py" --root "$O" --prior "$B" --out "$O"
python -B "$O/cross_steps.py" --root "$O" --prior "$B/steps.csv" --pagebytes "$S/page-bytes.json" --out "$O"
bash "$O/teacher.sh" "$O" "$NEW"
# 其中 edges.py 有意保留首次误判的方向假设，会使本行非零，必须查看日志后独立完成下一行。
bash "$O/derive.sh" "$O" "$NEW" "$B"
python -B "$O/inputs.py" --root "$O" --science "$S" --project "$NEW"
python -B "$O/teacher_checks.py" --root "$O" --prior "$B" --science "$S"
python -B "$O/compare_delivery.py" --root "$O" --prior "$B"
python -B "$O/matrix.py" --root "$O" --prior "$B" --science "$S" --candidate "$NEW" --project .

```

首次运行的 4K 浏览器取图和独立重试使用相同程序与页面。初次 Chromium 和 Firefox 运行在 Linux CPU 0、nice 9。禁用 GPU 的补充运行和步骤点击使用 CPU 0、1，nice 9。独立重试以 CPU 0、1 的默认优先级串行运行。进程重建、系统缓存和其他工作负载均会影响等待时长。这里未进行计时对比。

实际首次运行时，自动提示和 20 项边界直接使用同摘要的 R49 开发目录，之后实际主入口、直接申请检索及界面使用 `replica.py` 建立的对照目录。复制的索引、程序和构建号均受摘要约束。`hook_replay.py` 新建空目录和非个人的识别样本，监测程序是否读取索引、判别词表、资料、题库或教案。运行期间请避免并发扫描这些临时目录，独立检查中目录扫描本身就会触发监测。实际问答只测试本地索引与上下文，没有生成对话回答，也未联网搜索。

## 跨版复现

若具有旧版工程根目录和旧版的实际发行程序，另设 `OLD` 和 `OLDREPO`。例如 `OLD` 可指向原验收建立的 `suite48/runtime`，应至少含 `dist`、`work/chemview` 和 `work/build/scene-version.json`。若缺少旧版，可读取本报告原有的 `raw/before.json` 和 `look-before/lookup.json`，并明确声明引用旧版结果。

```bash
python -B "$O/hook_replay.py" --version before --source "$OLD" --out "$O/raw/before.json"
python -B "$O/lookup.py" --version before --source "$OLD" --hooks "$O/raw/before.json" --out "$O/look-before"
python -B "$O/comparisons.py" --root "$O" --out "$O"
```

如果要重新逐包读出 49 个压缩包，必须具备两版清单与 R49 原始发行包、程序、安装入口和当时的 `SHA256SUMS`。若在报告归档后刷新了安装入口校验表，校验表摘要与装配时记录会相应改变，应逐文件核对差异。`OLDPROJECT` 须为旧工程源目录，含 `src`、`server`、`dist` 和构建标记。

```bash
python -B "$O/pack_capture.py" --old "$OLDREPO" --new "$REPO" --source "$NEW" --science "$S" --out "$O/recaptured"
python -B "$O/diff_source.py" --before "$OLDPROJECT" --after "$NEW" --assembly "$O/recaptured" --out "$O/differences.json"
```

### 读数与出处的独立观察

1. `page_number.py` 在 1024×600、1366×768、1920×1080、3840×2160 四个视口运行 Chromium 与 Firefox。Chromium 使用本地路由返回实际文件，Firefox 用 file 直接打开。保留 `offline=True`、触屏模拟、DPR 1。另用 `page_retry.py` 禁用 GPU 重放两个 Chromium 视口。读取输入框实际内容、链接和教材图加载状态，同时留原图。取图超时必须保存首次记录。
2. 打开 `#explore/x1-walk132`，从顶栏进入纸书第 108 页，PDF 显示 114。依次点前页、后页，再输入 14、99、100、152 并回车。关闭后核对原主题。`page_assess.py` 只读取原始 PNG，排除所有数字中位置和形状均不变的固有标记。比较 114 和 14 的末位宽、高及像素数。无横向溢出且宽、高比均至少为 0.8 时列为通过，溢出和笔画判断相冲突时需核查原图。此为辅助判据，未对拍摄的希沃字形打分。
3. `acceptance/review_sources.py` 同时核对 46 个讲评专题 219 步的图内题干、按钮、步骤出处及 SQL。`acceptance/step_pages.py` 在 107 个课件中实际点开 434 个步骤的图旁和页顶按钮。每次核对原书图像字节与 PDF 链接，再复位。跨版对照脚本按资源 ID 和步骤联合匹配，分别校验 434 条与旧版同一出处。原版导出 HTML 与图片只供对照，不作为 R49 重新导出结果。
4. 真机验收仍按[教师操作单](../suite48/SEEWOCHECK.md)单独进行。两轮本机题目与 31 题出页数、三条点名路径、整套 R48 旧编号为重叠集合，不能简单相加。

## 教师操作复验

使用同一发行件副本，在 `teacher.sh` 和 `derive.sh` 中逐项完成。为保留首轮现场，两份命令可各自完成全部后续分项，同时将先前的非零退出码传回终端。请检查分组日志。程序和桌面环境限定在 Linux，包含局域回环响应和 Firefox 本地文件。原始记录中若有数值计时，仅供了解本次执行顺序和诊断等待原因。此队列与 R48 低负载计时组分别运行。

- `page-retry` 把原 4K Chromium 的七次页码读数完整再做一次。独立保留 `page-control` 第一次操作与 `page-gpuoff` 禁用 GPU 下的结果。浏览器截图等待超时应按未完成上报。修复后的正例另看 `page-narrow` 的 800 与 801 CSS 像素两种布局。
- `edges.py` 在 1024×600 二次打开本题，按次序输入 1、0、−1、空值、1.5、152、153、999 和 114，观察首末页按钮是否禁用、错误输入后页号和原图是否保持。初次检查要求“适应页面”恢复初始方向，两次均在此停止。独立的 `fit.py` 重新执行相同步骤，另按实际按钮含义检查横向放大后适应、居中和边界，顺时针再旋三次后核对正向原图。随后测试遮挡、解除遮挡、检索文字、返回图像、关闭。检查教材页号、原始 PDF 链接、图片字节和图文提示。检查器不能模拟 Windows 软键盘的遮挡或手感。
- `acceptance/presentation.py` 用新的三页练习模板和 Linux 发行程序执行真实的 `export_materials` 与 `insert_pptx`。核对图形、相对文件关系、GLB、MP4 和静态图片，再交给 LibreOffice 输出 PDF 静态预览。FFmpeg 每秒抽取两帧检查两段视频。此项不判断 PowerPoint 是否准许外链、是否实际播放或显示可交互网格。
- `acceptance/portable.py` 在 Firefox 的离线上下文中相继打开实际主入口和六份独立 HTML，再用测试页嵌入水分子和碰撞。测量放大、复位、切换、播放、暂停后画面变化，最后打开教学参考。保留本轮[三页核对样本](fixture.zip)，请先解压到同一文件夹。压缩包内有起始 PPTX、插入后的 PPTX、两个相对链接页面、嵌入测试页及两张嵌入页。其余动态导出文件的摘要见[输入和导出记录](inputs.json)，可按上文命令重新导出。
- `acceptance/inline_export.py` 单独选取十二份精简展示文件。其 V02 是甲烷，V04 是水和氨。三页模板批次的 V02 是苯。核对时以批次及课件 ID 为准。`inline_gestures.py`、`app_pen.py`、`app_fast.py` 验证双指转单指、抬手移出、系统取消、复位、书写及立即收笔。事件来自浏览器的触摸协议。使用者手指、触摸控制器、屏幕刷新和外部录像需现场另测。
- `browser_modes.py` 使用全新 Chromium 进程，默认和禁用 GPU 两种配置分别触拖水分子并复位。`board.py` 核对原始守恒输入及邻例，保留处理前后读数。`field_export.py` 导出两个刻意未确认硬件的演练记录。合成触控失败仅检验导出器是否保留故障。不能借此断言在教室记录过成功或失败。
- `inputs.py` 重新读取发行内容的每个字节，以文件名和摘要构造有序清单，核对全部 778 份本地页图，保存两批导出文件大小与摘要。`teacher_checks.py` 独立检查网络失败、版本号、重放输入、实际画面、事件和触控分项，生成[逐项核对](teaching.csv)与[两版文件](exported.csv)。若任一断言失败，请先保留原始输出，复测时新建目录。

## 重导出、旧记录和新记录

- `reexport.py` 从 R48 的原始记录提取十个 `export_materials` 请求。同一次只保留一批，共 107 件课件和有机反应 45、46、47。比较导出 HTML 和批次清单。旧版的浏览器点击与计时保留原版和实际环境，不加到本轮实点中。逐件见[表格](html.csv)和[请求数据](html-results.json)。
- `acceptance/printed_pages.py` 对照五本教材的题号、短语及续页。`acceptance/step_references.py` 实际调用本机程序读取 488 个探究课件的 2,877 步，并选择跨页、邻页和讲评中的 434 步导出。使用源 SVG 字节和 WebP 图像独立核对 SVG、PNG。PNG 和 WebP 解码器可能有轻微色差，沿用原组逐通道绝对差均值小于 2.5 的判据。`compare_delivery.py` 将本次原书点击、选步数据、导出图和旧版读数按编号交叉检查，见[选步表](selected.csv)。
- `matrix.py` 按原[明细表](../suite48/coverage.csv)的项目编号，在两个版本之间匹配真实复测、文件摘要和证据边界。只按“项目”行统计。直接复测需要同组验收脚本指纹、相同原编号、同严重性及本次实际记录。字节相同仅作旧结果保留，单文件需要比对新程序的实际导出。凡引用已改变的运行文件，未直接复跑的原组按旧版本处理。“本版未直接复验”只指本验收目录的范围。

## 归档与路径

`package.py` 收集经核验的原始问答结果、截图和数值，保留两套清单和程序指纹。若堆栈中带有本机验收工作目录，仅去掉脚本文件名前的目录，原始日志及相对化版本的摘要均列在[路径记录](relative.json)。不复制运行目录、LibreOffice 配置或无须重复归档的导出媒体。生成的表格中，`raw/` 目录内的图片路径以该目录为起点，动态导出物仍以原批次记录，可用 `inputs.json` 映射。核对版本、用例和实机状态后方可用于报告。
