# 离线验收复跑

环境为 Linux x86_64，Python 3.12.14，Playwright 1.62.0，Firefox 153.0，PyMuPDF 1.26.6，Pillow 13.0.0，MCP 1.29.0，lxml 6.1.1。已有项目环境可先在项目根目录执行 source env.sh。新环境按 [requirements.txt](requirements.txt) 安装依赖并执行 python -m playwright install firefox 安装匹配的浏览器。正式验证时使用 file 协议和独立 offline=True 浏览器上下文，1366 × 768 CSS 像素，支持触屏模拟。部分精确进度用 input 事件赋值。未修改产品文件，没有用截图猜测三维几何。

## 一、只读验证和原件恢复

在当前归档目录打开 Bash。证据验证将校验所有文件、链接、截图、运行版本和记录的检查范围。首轮五个文件与候选五个文件可通过已封存的 [fixtures.tar.xz](fixtures.tar.xz) 还原，全部进行了重读校验。使用新输出路径，避免覆盖归档。

```bash
sha256sum --check SHA256SUMS.txt
python -B verify.py
D="$PWD"
T="$(mktemp -d ../r46-replay-XXXXXX)"
W="$T/results"
python -B "$D/fixtures.py" restore "$D" "$W"
for label in old new; do
  python -B "$D/first.py" "$W/$label"
done
python -B "$D/operation.py" "$W/new" "$W/new/run"
python -B "$D/cross.py" "$W/new" "$W/new/cross"
python -B "$D/detail.py" "$W"
```

[DETAIL.md](DETAIL.md)列出每次点按、期望和实际数据。可从 old/fixtures 和 new/fixtures 分别手动打开两个版本。verify.py 用来复核已封存的结果，包括三处已记录的 P2。操作脚本运行完毕不等于没有缺陷，检查新生成的 operation.json 内的 cases 和 conclusion，再对照截图判断。

## 二、与教材原件比对

指定 BOOKS 为具备授权的五册教材 PDF 所在目录，书名见 [origins.json](origins.json)和[随堂包页图记录](classroom/images.json)。复核五个单文件的两版图片、教学步骤及播放器差异。

```bash
python -B "$D/origins.py" "$W" "$BOOKS"
```

## 三、随堂包复验

将 PACKAGE 指向发布根 reports/classroom/ChemistryVision-Classroom.zip，PREVIOUS 指向上一轮 ba912344 开头的随堂 ZIP。两者完整指纹见 [README.md](README.md)。下列命令在独立目录中展开，预留约 300 MB 临时空间。

```bash
python -B "$D/restore_kit.py" "$D" "$W" "$PACKAGE"
python -B "$D/kit_images.py" "$W" "$BOOKS"
python -B "$D/catalog.py" "$W" "$PACKAGE"
python -B "$D/kit_pages.py" "$W" "$PREVIOUS" "$PACKAGE"
python -B "$D/detail.py" "$W"
python -m zipfile -e "$PACKAGE" "$T/unpacked"
python -B "$D/classroom/audit.py" --package "$PACKAGE" --unpacked "$T/unpacked" --books "$BOOKS" --expected-sha e840cf4419a398603184c4c7356481f3d176a8c8aecf064e39a5403135c0784e --out "$T/recheck"
python -B "$D/classroom/describe.py" "$T/recheck"
```

若无上一轮 ZIP，仍可使用当前 ZIP 和上述命令核验当前行为。把 kit_pages.py 命令的两个 ZIP 参数均设为当前 PACKAGE 即可做单版实点，生成的差异表只反映同一文件自比。真实旧版差异记录在 [delta.json](classroom/delta.json)。初次 79 项与后续 103 次按钮实点使用相同 ZIP，新增检查单独列出。恢复课件由实际打包数据获得，保留独立服务生成的全文件 SHA-256 作为复核基准。

## 四、从对应版本重新导出

如果具备精确开发快照，OLD_PROJECT、NEW_PROJECT 分别指向修前 d628440b6f6aef3d 与修后 a670a74a9cd963e2 的项目根。需要 dist、work/chemview 与 work/build/scene-version.json。可独立重复本地 MCP 导出，无需个人资料或联网。

```bash
A="$T/fresh"
mkdir "$A"
python -B "$D/export.py" --project "$OLD_PROJECT" --out "$A/old" --label before --build d628440b6f6aef3d
python -B "$D/export.py" --project "$NEW_PROJECT" --out "$A/new" --label candidate --build a670a74a9cd963e2
python -B "$D/kit_export.py" --project "$NEW_PROJECT" --out "$A/classroom/materials" --label integrated --build a670a74a9cd963e2
python -B "$D/kit_images.py" "$A" "$BOOKS"
```

将两次 export.json 内的 materials 与归档的 [旧版](old/export.json)、[候选](new/export.json)、[随堂独立导出](classroom/materials/export.json)逐项核对。时间、运行标记、控制框位置、暂停瞬间和截图像素可能随环境变化。首轮随堂导出覆盖独立的 12 个文件，第二轮扩展到全部 15 个唯一内容。两个服务导出结果中重叠的 12 项一致。[首轮记录](controls/first-kit-export.json)与原始脚本均保留。早期页面核对脚本因静态周期表没有 states 字段，先补充对零步骤的处理，再重新运行。页码、原图哈希、步骤和数值后来又从快照还原复核。

## 五、现场限制

真实希沃设备与桌面 PowerPoint 需按[现场项目](classroom/e840cf44/DETAIL.md)最后两行和完整教室流程执行。至少记录设备型号、屏幕分辨率、系统及浏览器、缩放比例，物理断网后重新启动播放器。逐个复现本文的三处跨课题跳转，确认教师能区分页码定位和原图，检查实际手指响应和后排可读性。保留设备记录、现场图像及录屏，原生放映链路需单独复核。
