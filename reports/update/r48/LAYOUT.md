# 首屏布局与操作对照

同一套 Firefox 断网脚本，同型号模拟浏览器和 CSS 视口，同一课件和苯 GLB。各行的操作是进入三维库、点保存与取材、查看网格、打开对应文件，然后先不滚动。检查各控件边界、中心命中、尺寸和横向溢出。模型区及放大、缩小、旋转和复位应直接可用。历史次要控件需滚动和字体换行列作 P2，建议的最小目标为 44 × 44 CSS 像素。

[输入指纹](identity.json) · [源代码与数据关联](association.json) · [逐动作记录](NATIVE.md)

|视口和文件|旧版需滚动或首屏命中异常|新版需滚动或首屏命中异常|保存按钮宽度变化|横向超出变化|新版最小控件边长|级别与本轮结论|
|---|---|---|---|---|---|---|
|1024x600 PPTX|[保存核对记录、SHA 摘要](before/ff-1024x600/ppt-fit.jpg)|[无](native/ff-1024x600/ppt-fit.jpg)|255.28 → 147.05|0 → 0|44.00|P2 通过|
|1024x600 GLB|[SHA 摘要、保存核对记录](before/ff-1024x600/glb-fit.jpg)|[无](native/ff-1024x600/glb-fit.jpg)|147.05 → 147.05|0 → 0|44.00|P2 通过|
|1366x768 PPTX|[无](before/ff-1366x768/ppt-fit.jpg)|[无](native/ff-1366x768/ppt-fit.jpg)|273.07 → 151.25|0 → 0|44.38|P2 通过|
|1366x768 GLB|[保存核对记录](before/ff-1366x768/glb-fit.jpg)|[无](native/ff-1366x768/glb-fit.jpg)|151.25 → 151.25|0 → 0|44.38|P2 通过|
|1920x1080 PPTX|[打开模型、SHA 摘要](before/ff-1920x1080/ppt-fit.jpg)|[无](native/ff-1920x1080/ppt-fit.jpg)|269.32 → 205.07|0 → 0|54.55|P2 通过|
|1920x1080 GLB|[打开模型、SHA 摘要、保存核对记录](before/ff-1920x1080/glb-fit.jpg)|[无](native/ff-1920x1080/glb-fit.jpg)|205.07 → 205.07|0 → 0|54.55|P2 通过|
|3840x2160 PPTX|[后续模型项、SHA 摘要](before/ff-3840x2160/ppt-fit.jpg)|[无](native/ff-3840x2160/ppt-fit.jpg)|256.42 → 389.93|67 → 0|104.30|P2 通过|
|3840x2160 GLB|[无](before/ff-3840x2160/glb-fit.jpg)|[无](native/ff-3840x2160/glb-fit.jpg)|389.93 → 389.93|0 → 0|104.30|P2 通过|

## 触摸目标与末项

实际打开第 11 页的四氯化碳。浏览器使用 Chromium 触控输入。必要时只在列表中向上滑动，每次最多 475 个 CSS 像素，末项中心命中后按屏幕坐标实点。上版 4K 需要 5 次上滑。观察模型名和化学式是否被拆成逐字纵排，以截图和文字的逐行边界为准。脚本中的行数辅助判断，未拿来评估教室后排可读性。

|视口|实际选择|滑动次数|行数最大值|级别与结论|
|---|---|---|---|---|
|[1024x600](native/reach-1024x600/actual.json)|[lab/mol/CCl4](native/reach-1024x600/last-item.jpg)|0|[2](native/reach-1024x600/initial-list.jpg)|P1 选择 通过，P2 换行 通过|
|[1366x768](native/reach-1366x768/actual.json)|[lab/mol/CCl4](native/reach-1366x768/last-item.jpg)|0|[2](native/reach-1366x768/initial-list.jpg)|P1 选择 通过，P2 换行 通过|
|[1920x1080](native/reach-1920x1080/actual.json)|[lab/mol/CCl4](native/reach-1920x1080/last-item.jpg)|0|[2](native/reach-1920x1080/initial-list.jpg)|P1 选择 通过，P2 换行 通过|
|[3840x2160](native/reach-3840x2160/actual.json)|[lab/mol/CCl4](native/reach-3840x2160/last-item.jpg)|0|[2](native/reach-3840x2160/initial-list.jpg)|P1 选择 通过，P2 换行 通过|

## 与此前版本字节相同的教学材料

此处只做内容关联。R47 的证据仍归属于 R47。R48 用独立的发行端重新导出了这些网页，并逐字节比对。两版模板、场景指纹、教学内容和引用图片都必须一致。下方 103 次原页点按为上轮记录，未合并为 R48 的新操作。五个交叉课题的 113、109、24 项原记录同理，校验输入见 [上轮关联摘要](association.json)。

|主题|上轮原页点按数|对应来源|本轮独立导出 SHA-256|
|---|---|---|---|
|demos/ions|5|B1-P58、B1-P61、B3-P120|8a316868e9e213128b333aa797b867e869655cb1b69df908c313492a43df26c0|
|demos/organic/2|24|B2-P110、B4-P39、B4-P53、B4-P57、B5-P117、B5-P130、B5-P48、B5-P64、B5-P70|938a7222b02cfe36955ad3ca6d1d1bad122cbd42c6217814f404817a25d6e4b9|
|demos/motion|3|B3-P78、B3-P79|b6b16fbc7df6329d12c95703fdfa2f078f427b1c94fad8bcdd288e15e26638fe|
|demos/ph|3|B3-P135|829d9e544c69337fac69d2d8fa22b9d5130aa6b404628c755828e09419a36c40|
|demos/organic/56|12|B4-P50、B4-P57、B5-P117、B5-P52、B5-P54、B5-P56|e977ecbde3d8604c2fba46ba8910974752ebee45c644f2d45afebb227dd5bd62|
|lab/mol/H2O/CO2|9|B4-P44、B4-P53、B4-P54、B4-P57、B4-P58|983a5f90faacef1c07bf319373f65b381a9876a803c7628e2a398bf0fa13999e|
|lab/mol/CH4|3|B4-P49|3a245a02d21d692a94a0c68903976e5529f5b5475e0d3eb2a079fe8f89d5d33c|
|lab/mol/CH4/NH3|9|B4-P44、B4-P49、B4-P51、B4-P53、B4-P54|706019b4c59ff3e827e6bb5cf1bfeeb5a2aefcb045a757de490c8d8573ac0a38|
|lab/mol/H2O/NH3|9|B4-P44、B4-P51、B4-P53、B4-P54、B4-P57|5f1d168ec5fa014a2b6ed258f22bf1143963680ffa308e2ab7aadf135a58961e|
|lab/mol/CCl4|4|B4-P53、B4-P57|32b68aee972411c84b922b2ab19299a714bc38a653864239bd9d3cb6cf55d995|
|explore/x4-vectors|2|B4-P58|a762746a50cc0f1de17a2a61bacff07445d9570edf3d5583926190bd7cf7366c|
|explore/x4-pairs|7|B4-P44、B4-P49、B4-P51、B4-P52、B4-P53、B4-P54|3a2f9083f61163b4a7e4144a5e65cae9de6040013f5d8fce7c4b1e65febff71c|
|lab/mol/H2O|6|B4-P44、B4-P53、B4-P54、B4-P57|9c7c164b9a1dd8dec4e00d1539f13744b772dc243ab41bb24d7497e4964f1fa9|
|lab/mol/CO2|3|B4-P58|706b49bcb6c6e6f1e6ed76ed303cc1ee0cc2ee3e8564f7b1032621dd4955b477|
|explore/x4-centers|4|B4-P57、B4-P58|b5a24226ce877a252944ed1f35ab63011c11ca4042e3ff73a38eef868342ea59|
