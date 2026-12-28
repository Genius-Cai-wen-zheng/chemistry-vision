# R50 独立验收复验方法

## 核实现存记录

用 Python 3.12 或兼容版本在本目录运行。保持本目录与 `../science50/` 的相邻关系。校验器仅用 Python 标准库，不运行课件，原件不会被重写。

```bash
python -B verify.py
node replay/inspect_viewer.cjs .
sha256sum -c SHA256SUMS.txt
```

核验范围包括本次原始记录及截图、分组编号和判据、R49 与 R50 文件差异、9 批独立 HTML 的合并过程、课堂记录单的现场状态、模型点测、摄像机矩阵复算、媒体表格与模拟计时。查看时直接打开 `index.html`，在记录的原始证据字段找到 `raw.zip` 内路径。附加检测另见 `camera.html`、`pages.html`、`media.html`。前两轮报告仅用于复原编号与对比测过的范围，归档中已保存必要的键和摘要。

## 准备可重复的隔离运行

下列命令在具有原版教材使用权限的 Linux x86_64 完整构建工程根目录执行。需要同版课件、教材、验收脚本、Python 包、Chromium、Playwright Firefox、FFmpeg、ffprobe、Node.js、LibreOffice 及本机模型服务器。浏览器测试采用单队列。Linux 和 Windows 的程序均按清单核对，实际服务器执行在 Linux。Windows 和真实希沃须在现场另测。

按实际检出位置设定环境变量。以下约定 `ED` 是带 distribution.json、payload、runtime 的发行目录，`PROJECT` 是带 dist、src、work、pack 和 output 的只读构建目录，`PAGES` 是有教材 WebP 原页的本机目录。脚本以 SHA-256 拒绝意外版本，并从发行包中直接核实所有条目。当前工作区的源目录可能不会单独提供全部书页图和教案中文名别名，详见 `replay/fixture.py`。生成镜像使用同一磁盘的硬链接，输入不得修改。若跨磁盘，复制需要更多可用空间。

```bash
source env.sh
ED=work/ver50/edition
PROJECT=work/ver50/project
PAGES=dist
REPORTS=work/repo/reports/update
R="$REPORTS/suite50/replay"
F="$REPORTS/science50"
D="$(mktemp -d work/seewo-audit/repeat50-XXXXXX)"
S="$D/science"
mkdir -p "$D/raw" "$S"
cp "$R"/*.py "$R"/*.sh "$R"/*.cjs "$D/"
cp "$REPORTS/suite50/index.html" "$D/viewer.template"
cp "$F"/*.py "$F"/*.cjs "$F/viewer.template" "$S/"
python -B "$D/fixture.py" --repo "$ED" --source "$PROJECT" --reference "$PAGES" --out "$D" --manifest 5cf1a4efa0e6f078f8b86cb4f0248256bcaa4818b181c3edfc4f84152219439e
export CHEM_SRC="$D/runtime/src" CHEM_DIST="$D/runtime/dist"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 GOMAXPROCS=1
python -B "$D/guide.py" "$D"
taskset -c 0,1 bash "$D/science.sh" "$D" "$S" "$ED"
```

历史范围可以从归档取出，便于脱离旧项目运行。若同时具备原始 R48 和 R49 报告，另可从旧报告重新执行 `catalog.py --old 路径 --science "$S" --out "$D/control"` 和 `prior.py --r49 路径 --to "$D/control"`。二者与下面的解压路径二选一，勿覆盖旧记录。

```bash
python -B - "$REPORTS/suite50/raw.zip" "$D" <<'PY'
from pathlib import Path
from zipfile import ZipFile
import sys
with ZipFile(sys.argv[1]) as src:
    for name in ('catalog.json','history.json','historical-keys.csv','r49.json.gz','r49-groups.csv','r49-delta.json'):
        key='control/'+name
        with (Path(sys.argv[2])/key).open('xb') as dst:
            dst.write(src.read(key))
PY
```

## 科学、课件和触控

```bash
taskset -c 0,1 bash "$D/functional.sh" "$D" local classroom
taskset -c 0 bash "$D/media.sh" "$D"
taskset -c 0 nice -n 16 python -B -u "$D/media_support.py" --root "$D"
taskset -c 1 python -B "$D/flat_page.py" --root "$D"
taskset -c 0,1 python -B "$D/media_index.py" --root "$D" --out "$D/media-review"
```

主测试中媒体使用独立任务，示例按顺序列出。媒体组会对每个 H.264 片段重新调用 FFmpeg 完整解码。本轮没有指定任何复用参数。普通图片解码用 Pillow，SVG 核查 XML 和脱机依赖，彩页脚本另拆出 WebP，B4 第 142 个 PDF 页面还核对了相邻原页。

以下两段脚本保留触发的全部失败记录。双原子分子和晶体筛选后的提示问题会使复现 R50 的脚本以非零状态退出。检查日志后继续其他独立组。原始结果不覆盖。视角测试先抓取实际 WebGL 球心和投影，再按同一视口的相对点位触碰软件三维与浏览器离线文件。4K 与 Firefox 复查记录实际的字形边界和祖先裁切条件。打断过渡的首轮高层 tap 没有捕获进行中的转动，跟进脚本 angle_transition.py 的触点坐标制式与选点辅助函数不一致，未触发所需场景。保留这两次原始尝试。改用 angle_contact.py 做触点坐标换算，并记录实际浏览器事件发生时的转动状态。晶体筛选的第一版脚本在 Mg 的两个状态里沿用了错误的着色程序矩阵，点击落在空处。angle_sites.py 按当前绑定的 WebGL 程序读取球心，并逐个断言实际点中。请使用复验批次的结果。

```bash
taskset -c 0,1 bash "$D/camera.sh" "$D"
taskset -c 0,1 bash "$D/camera_follow.sh" "$D"
taskset -c 0,1 bash "$D/recheck.sh" "$D"
taskset -c 0,1 bash "$D/functional.sh" "$D" slides links
taskset -c 0,1 bash "$D/pinch.sh" "$D"
taskset -c 0,1 bash "$D/functional.sh" "$D" playback layouts web export
```

`web` 将 107 个需要核对的图解按清单顺序分成每批至多 12 个，分别用本版服务导出，Firefox 断网访问。每批都保存请求、原始结果和摘要。只合并相同语义的全局断网断言，验证所有分步状态集合相同。生成的课堂资源和临时服务目录不作为附件再发布，原始结果中保留校验值。

## 独立计时

功能检查完成后，先退出其他高负载任务，再按现场可用 CPU 设定亲和性。本机仅代表 Linux 模拟器。主测功能命令与补测控制分别留证。计时未达建议值也会让低负荷脚本返回非零退出码，请核对各组 JSON 和终端输出，保留首次与补测数据后继续复算。对外部拍摄、Windows 系统和真机触控的要求另见 `SEEWOCHECK.md`。记录所有超过建议值的观测。

```bash
taskset -c 0,1 bash "$D/low-load.sh" "$D"
python -B "$D/frame_probe.py" --root "$D" --out "$D/control/frame-observations.json"
python -B "$D/consistency.py" --root "$D" --science "$S" --out "$D/control/consistency.json"
python -B "$D/coverage.py" --root "$D" --science "$S" --snapshot "$D/control/full-counts.json"
cp "$S/dist.sha256.xz" "$D/control/dist.sha256.xz"
python -B "$S/release_check.py" "$D/control" "$D/runtime" "$ED/distribution.json" after
```

完成后可使用以下命令复算双指转单指的事件身份。原始 6 条触控记录和对照实例分开统计。若只复核原有触控记录，在命令末尾加 `--primary-only`。也可用新运行目录替换命令中的 `raw.zip` 路径。

```bash
python -B "$R/pinch.py" --evidence "$REPORTS/suite50/raw.zip"
```

以上命令生成新的原始记录、计时明细和逐组覆盖清单。每次使用新的临时目录。首次观测和复查相互独立，不能用一次成功回写历史失败。复验中优先对比文件版本、操作路径、真实资源编号、结论与相邻正例，时间戳和浏览器截图的摘要不预期逐次一致。
