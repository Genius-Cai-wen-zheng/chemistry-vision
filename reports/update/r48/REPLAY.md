# R48 独立复验命令

Linux x86_64，Python 3.12.14，Firefox 153.0，系统 Chromium 156.0.8078.79。项目根可先运行 source env.sh。新环境参见 [requirements.txt](requirements.txt)，另需匹配的 Playwright Firefox、/usr/bin/chromium 以及 xz。所有输出写入新目录，不覆盖原始证据。

## 先校验并还原

在本证据目录使用 Bash。将 PACKAGE 设为 reports/classroom/ChemistryVision-Classroom.zip 本版原件的完整路径，PREVIOUS 指向 b43ef807 开头的上一版 ZIP。PPT 指向 Polarity-3D.pptx，LIVE 指向 Polarity-Live.html。两者均可直接用解压后同内容的文件。BOOKS 为授权教材 PDF 所在目录。

```bash
D="$PWD"
sha256sum --check --quiet SHA256SUMS.txt
python -B verify.py
W="$(mktemp -d ../r48-replay-XXXXXX)"
U="$W/pack"
python -m zipfile -e "$PACKAGE" "$U"
APP="$W/ChemistryVision-3D.html"
xz -dc "$D/ChemistryVision-3D.html.xz" > "$APP"
cmp "$APP" "$U/三维/ChemistryVision-3D.html"
PPT="${PPT:-$U/课件/分子的空间结构与极性.pptx}"
LIVE="${LIVE:-$U/课件/互动课件.html}"
GLB="$D/bc0558825d3f9f2c31.glb"
ARGS=("$W/native" "$APP" "$PPT" "$GLB")
```

## 网格与课堂动作

```bash
python -B mesh_gui.py "${ARGS[@]}" 1024x600 3840x2160 1920x1080 1366x768
python -B trace_tap.py "${ARGS[@]}" 1920x1080
python -B reach.py "${ARGS[@]}" 3840x2160 1024x600 1366x768 1920x1080
python -B mesh_touch.py "${ARGS[@]}" 1024x600 1366x768 1920x1080 3840x2160
python -B recovery.py "${ARGS[@]}" ffx1024x600 touchx1920x1080
python -B lesson.py "$W/native" "$U"
python -B reset_trace.py "$W/native" "$U"
python -B scroll_probe.py "$W/native" "$U" 1024x600 1920x1080
python -B restore_kit.py "$D" "$W" "$PACKAGE"
python -B ethyl.py "$W" "$U" 360 teacher
python -B ethyl.py "$W" "$U" 0 fast
python -B native_detail.py "$W"
python -B live.py "$W" "$LIVE" 66456
python -B live_report.py "$W"
```

首次 1920 × 1080 操作未见菜单。原件保留在 controls/first-1920，随后使用相同 mesh_gui.py 和同一组文件以 taskset -c 2,3 再跑 1920x1080 1366x768。出现中断时将对应失败文件夹整体保留，在新目录复跑失败项和相邻项。不要继续写入已存在的用例目录。trace_tap.py 为单独捕获程序。live.py 的参数 66456 按单个数字指定相互独立的首次进入页码。第 6 页检查 3 次。触控脚本运行结束后须查看逐项 conclusion。

## 教材与课程包

```bash
python -B classroom/audit.py --package "$PACKAGE" --unpacked "$U" --books "$BOOKS" --expected-sha 67da851033eaafaec02e2b547446253efad603524da9af9b6f65c349655ae17c --out "$W/recheck"
python -B classroom/describe.py "$W/recheck"
python -B kit_images.py "$W" "$BOOKS"
python -B -c 'from kit_pages import *; compare(*(Path(p) for p in sys.argv[1:]))' "$W" "$PREVIOUS" "$PACKAGE"
mkdir "$W/new"
cp new/export.json "$W/new/export.json"
python -B catalog.py "$W" "$PACKAGE"
```

只需当前课堂操作时，PREVIOUS 可设为 PACKAGE，此时只能得到单版自比，历史差异见 [原对比](classroom/delta.json)。本轮只调用 kit_pages.compare 做 ZIP 和原始字节交叉验证。若需重跑所有原页按钮，可另以 python -B kit_pages.py "$W" "$PREVIOUS" "$PACKAGE" 运行，结果需单列。本轮的 103 次关联记录来自 R47。

## 发行源与独立服务

PROJECT 指向本版真实项目根，RELEASE 指向 cc62538037 开头的 distribution.json，OLDER 指向 R47 证据目录。重导出与已有实测分开保留。

```bash
A="$W/fresh"
mkdir "$A"
python -B identity.py "$A" "$PROJECT/dist" "$RELEASE" "$APP" "$PPT" "$PACKAGE" "$PREVIOUS"
python -B export.py --project "$PROJECT" --out "$A/new" --label R48 --build 228b2e9e54286732
python -B kit_export.py --project "$PROJECT" --out "$A/classroom/materials" --label R48 --build 228b2e9e54286732
cp -r "$W/native" "$A/native"
python -B association.py "$A" "$OLDER"
python -B layout.py "$A" "$OLDER"
```

浏览器脚本中的环境、UI 术语、前端指纹和原件均在 JSON 内。系统负荷、截图像素和浏览器事件时序可能变化。归档校验通过表示现有记录完整，未替代用户设备的实际课堂验收。
