# R47 复跑指南

测试机为 Linux x86_64，Python 3.12.14，Playwright 1.62.0，Firefox 153.0，Chromium 156.0.8078.79。项目环境可先在根目录执行 source env.sh，新环境按 [requirements.txt](requirements.txt) 安装依赖，配置 Playwright Firefox 及 /usr/bin/chromium。执行新一轮时使用空输出目录，避免覆盖已有报告。先进入本证据目录，再执行以下各节。

## 归档与单文件

运行只读校验，能重新核对清单、JPEG、文档链接、图片匹配、触点、课件对象和预期失败。校验命令成功代表档案未变，保留的 P2 仍须另行解决。

```bash
sha256sum --check --quiet SHA256SUMS.txt
python -B verify.py
D="$PWD"
T="$(mktemp -d ../r47-replay-XXXXXX)"
W="$T/results"
python -B "$D/fixtures.py" restore "$D" "$W"
python -B "$D/operation.py" "$W/new" "$W/new/run"
python -B "$D/cross.py" "$W/new" "$W/new/cross"
python -B "$D/cross.py" "$W/old" "$W/old/cross"
python -B "$D/markers.py" "$W/new"
python -B "$D/detail.py" "$W"
```

两版各五个 HTML 由[压缩原件](fixtures.tar.xz)还原。浏览器打开 file 协议页面，使用 offline=True 及 tap，设置精确进度时使用 input。R46 当时的三项失败和 R47 结果见 [DETAIL.md](DETAIL.md)。运行中断与结论失败分开查看，执行结束后检查新目录内各条 conclusion。

## 三维网页与触摸

请将 PPT 指向发布版 Polarity-3D.pptx，完整 SHA-256 见 [README.md](README.md)。另有同版 HTML 与苯 GLB 已保留。使用 Bash。

```bash
APP="$T/ChemistryVision-3D.html"
xz -dc "$D/ChemistryVision-3D.html.xz" >"$APP"
GLB="$D/bc0558825d3f9f2c31.glb"
sha256sum "$APP" "$PPT" "$GLB"
ARGS=("$W/native" "$APP" "$PPT" "$GLB")
python -B "$D/native_first.py" "$APP" "$PPT" "$GLB" "$W/pilot"
python -B "$D/mesh_gui.py" "${ARGS[@]}" 1024x600 1366x768 1920x1080 3840x2160
python -B "$D/mesh_touch.py" "${ARGS[@]}" 1024x600 1366x768
python -B "$D/recovery.py" "${ARGS[@]}" ffx1024x600 touchx1920x1080
python -B "$D/reach.py" "${ARGS[@]}" 3840x2160
python -B "$D/native_detail.py" "$W"
```

首个脚本验证原始操作路径。mesh_gui 使用断网 Firefox，其他触控扩展使用 Chromium 本机服务，阻止非本机请求。测到的 4K 文字溢出与换行请用窗口截图和点击事件一起复核。指针轨迹受浏览器、字体、视口和缩放影响，浏览器自身操作记录无法测量物理反馈延迟。

## 随堂包和教材

将 BOOKS 指向获得许可的五册教材 PDF 目录，PACKAGE 指向 R47 的 reports/classroom/ChemistryVision-Classroom.zip，PREVIOUS 指向 R46 的 e840cf44 开头的同名归档，两个版本摘要见总报告。临时工作区建议预留 400 MB。如仅有 R47，将 PREVIOUS 也设为 PACKAGE 可测当前行为，这时新生成的差异清单只代表单版自比。

```bash
python -B "$D/origins.py" "$W" "$BOOKS"
python -B "$D/restore_kit.py" "$D" "$W" "$PACKAGE"
python -B "$D/kit_images.py" "$W" "$BOOKS"
python -B "$D/catalog.py" "$W" "$PACKAGE"
python -B "$D/kit_pages.py" "$W" "$PREVIOUS" "$PACKAGE"
python -B "$D/detail.py" "$W"
python -m zipfile -e "$PACKAGE" "$T/unpacked"
python -B "$D/classroom/audit.py" --package "$PACKAGE" --unpacked "$T/unpacked" --books "$BOOKS" --expected-sha b43ef807583cf677f53dea712c1230bd942c632d2cf4cb42fe8db6d0972cea8a --out "$T/recheck"
python -B "$D/classroom/describe.py" "$T/recheck"
python -B "$D/ethyl.py" "$W" "$T/unpacked" 360 teacher
python -B "$D/ethyl.py" "$W" "$T/unpacked" 0 fast
python -B "$D/native_detail.py" "$W"
```

[原件恢复校验](restore.log)和[重新渲染教材比对](restored-images.log)涵盖两个版本的十份 HTML、15 个独立主题、页图和教学步骤。网页每个资源的实际开窗和当前步骤均有记录。课件核对文件与 Windows 和真实放映的效果需在现场另证。

## 重新导出

如具备旧版与候选版的冻结开发目录，将 OLD_PROJECT 与 NEW_PROJECT 指向相应项目根，需包含 dist、work/chemview 和 work/build/scene-version.json。对比新旧导出的材料索引和 SHA-256，勿把执行时间和运行标签纳入内容一致性判据。

```bash
A="$T/fresh"
mkdir "$A"
python -B "$D/export.py" --project "$OLD_PROJECT" --out "$A/old" --label R46 --build a670a74a9cd963e2
python -B "$D/export.py" --project "$NEW_PROJECT" --out "$A/new" --label R47 --build 0686ebc454fe5127
python -B "$D/kit_export.py" --project "$NEW_PROJECT" --out "$A/classroom/materials" --label R47 --build 0686ebc454fe5127
python -B "$D/kit_images.py" "$A" "$BOOKS"
```
