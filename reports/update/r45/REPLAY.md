# 独立复查方法

运行环境为 Linux x86_64、Python 3.12.14、Firefox 153.0。脚本使用 Playwright 1.62.0、Pillow 13.0.0、PyMuPDF 1.26.6、lxml 6.1.1 与 MCP 1.29.0。复跑环境先按 [requirements.txt](requirements.txt) 准备这些版本，并通过 python -m playwright install firefox 安装匹配的浏览器。已有仓库环境时先在项目根目录执行 source env.sh。下列命令使用 Bash，编写结果时都使用空白新目录。不要将还原或复跑输出写回归档目录。

## 一、无需重新导出

从本归档目录执行，第一行用系统工具校验全部存证。第二行还核对每个相对链接、每张截图、各执行脚本和主报告统计。确认快照内的六份 HTML 和两个清单后，在相邻空目录中复跑。所有 script 的退出成功只表示流程完整，具体问题查各次操作的 conclusion。

```bash
sha256sum --check SHA256SUMS.txt
python -B verify.py
D="$PWD"
T="$(mktemp -d ../r45-replay-XXXXXX)"
W="$T/results"
python -B "$D/fixtures.py" restore "$D" "$W"
for label in old new; do
  python -B "$D/witness.py" "$W/$label"
  python -B "$D/edge.py" "$W/$label"
  python -B "$D/operation.py" "$W/$label" "$W/$label/run"
done
python -B "$D/upright.py" "$W/new"
python -B "$D/detail.py" "$W"
```

还原档名 fixtures.tar.xz。恢复后的 old/fixtures、new/fixtures 分别包含 V01.html、V02.html、V03.html，可线下双击手工复查。再次运行的原始时间、点按矩形、暂停位置及画面渲染可能不同，比较具体资源、页面指纹和结论。首次点按与补充判断脚本只采证，详情由 detail.py 按相同逻辑生成。verify.py 是对本轮已冻结结果的完整性复算，不用于判断未来修订版是否通过。

如需与原书独立复算，在同一终端把 BOOKS 指向有授权的教材目录，内含 26-Chemistry-01.pdf 和 28-Chemistry-03.pdf，执行以下命令。

```bash
python -B "$D/origins.py" "$W" "$BOOKS"
```

## 二、具备两份准确的开发构建和发行包时，从零导出

OLD_PROJECT、NEW_PROJECT 分别指向 fb37c21bd6369d8c 和 d628440b6f6aef3d 的构建根，需有 dist、work/chemview 和 work/build/scene-version.json。OLD_REPO 和 NEW_REPO 指向对应 distribution.json 与 payload 的发行根。缺少旧版时采用第一节封存的导出件，不能从新版本追认旧版覆盖。

```bash
A="$T/fresh"
mkdir "$A"
python -B "$D/controls/webp_export.py" --project "$OLD_PROJECT" --out "$A/old" --build fb37c21bd6369d8c --label original
python -B "$D/export.py" --project "$NEW_PROJECT" --out "$A/new" --build d628440b6f6aef3d --label candidate
python -B "$D/manifest_diff.py" "$A" "$OLD_REPO" "$NEW_REPO"
python -B "$D/release_host.py" "$A" "$NEW_PROJECT" "$NEW_REPO"
python -B "$D/origins.py" "$A" "$BOOKS"
```

用本节的 A 替换第一节中的 W，再运行从 for 开始的浏览器复验。服务在各自临时目录使用独立的空个人资料目录，通过 MCP export_materials 导出三个资源，仅取 HTML。项目输入文件在导出前后各验一次 SHA-256。本次项目旧版有独立 WebP 文件，候选输入使用 JS 只读封装。若另行保存的旧版只保留 JS，使用 export.py 执行相同的旧版命令，该脚本校验包裹的页号后只解码图像，未执行页图内脚本。

## 三、随堂包

将 PREVIOUS 指向上次的 ChemistryVision-Classroom-r2.zip，PACKAGE 指向发布根 reports/classroom/ChemistryVision-Classroom.zip。前者的完整指纹见[比较表](README.md)。下面从完整 ZIP 取材，实际可用目录需解压一次，并预留约 120 MB 与浏览器缓存空间。

```bash
mkdir -p "$W/classroom"
python -m zipfile -e "$PACKAGE" "$T/unpacked"
python -B "$D/classroom/compare.py" "$PREVIOUS" "$PACKAGE" "$W/classroom/delta.json"
python -B "$D/catalog.py" "$W" "$PREVIOUS" "$PACKAGE"
python -B "$D/classroom/audit.py" --package "$PACKAGE" --unpacked "$T/unpacked" --books "$BOOKS" --expected-sha ba912344efbdcbcd635b6ae3f2cd7d4534bf1519e869670173ab085fbcb4b4b8 --out "$W/classroom/ba912344"
python -B "$D/classroom/describe.py" "$W/classroom/ba912344"
```

运行 catalog.py 需要旧版 ZIP。没有该 ZIP 时可直接运行 audit.py 和 describe.py 核对本次候选文件，并阅读已存的[逐成员差异](classroom/delta.json)与[课程总表实点记录](classroom/catalog/comparison.json)。核对其他版本需替换指纹、记录输入差异，并在新结果目录报告，不能将已知指纹记录覆盖。

## 检测器本身的早期诊断

- 首次准备候选时预检查找不到独立 WebP。按封装 JS 内页号解码后，与原版 WebP、分卷和浏览器图片的摘要一致。[记录](controls/preflight.txt)
- 首次完整操作中，模型说明弹窗和底层侧栏同时有第 14 页。选择器挑到了被遮挡的同名按钮，因真实触控被弹窗拦截至超时。改为在打开的弹窗内选按钮，再对两版从头执行。未强制穿透点击。[诊断](controls/first-selector/diagnostic.txt) · [保留的未完观察](controls/first-selector/operation.json)
- 课程总表使用“纸书 61 页 · PDF 67 页”定位，与演示中的“第 61 页”不同。先前定位器未命中，按实际文字改为同时核对两种页号后完整重跑。[诊断](controls/first-catalog/diagnostic.txt)

这些工具预检查不作为课件失败。现场另按[随堂逐项表](classroom/ba912344/DETAIL.md)末两项与全套希沃课堂流程执行，保留实际型号、播放器版本、缩放、物理断网、返回路径、触控录像和屏幕可读性结果。
