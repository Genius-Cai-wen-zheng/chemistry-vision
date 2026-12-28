# 在 HTML 幻灯片里嵌入可触摸的场景

网站布局、风格和演示设计由当前创作工具处理。以下仅说明已有页面需要嵌入素材的情况。在需要操作的位置调用 `export_materials`，选择 `visualFormats` 的 `html` 和 `png`。按返回的 `folder` 和 `materials[].files` 读取实际文件名。每个演示的 HTML 已内含本场景、图形程序和所带教材页，可独立打开。

## 在会话中交付一份完整网页

如果老师要便于携带的单文件，请用 `assemble_html`。版式、讲稿、按钮、原生 HTML、CSS 和脚本由当前 Kimi 按需编写。你可直接传 `markup`，或将自己写好的 UTF-8 原稿放入刚导出的批次，使用 `template` 指定该文件名。两者选一个。老师不用操作文件夹或挑选编排模板。

下面是供 Kimi 编排时用的调用示例。把实际选材插入你设计的整份幻灯片，不能只交付这一行。

```json
{
  "batch": "实际导出目录名",
  "template": "分子极性原稿.html",
  "output": "分子极性课堂版.html"
}
```

- 原稿中通过 `<iframe title="水和氨" allowfullscreen src="{{cv:V01.html}}#model?labels=1&amp;pairs=1"></iframe>` 内嵌实际演示。前提是已经用 `read_visual` 和这次的 `materials` 核对 V01 就是该模型。完整实验室可省略片段。个人版可用对应的 `U01.html`。
- 图片可写成 `<img alt="分子极性实验" src="{{cv:F-B4-P57-1.png}}">`。工具会把带标记的文件替换为 data URL。HTML、PNG、SVG、MP4、GLB 均使用本批次清单中的实际文件名。
- 复杂场景建议在脚本字符串中用 `{{cv64:V01.html}}` 只嵌入 Base64，按需解码，见下方 `mountModel`。活跃页再挂载。重复使用同一场景时复用字节，不反复嵌入。原稿不得超过 4 MiB，标记最多 120 个，成品不超过 240 MiB。
- 工具不访问互联网，不执行原稿，不改写其他路径。务必检查所有其他依赖能否离线使用。调用后读 `path`、`inserted`、`warnings`，核对各项来源与文件摘要，实际断网播放成品。后续改动从原稿另存，避免覆盖已交付版本。
- 当老师需要一组分开的相对路径文件时，可按下节嵌入。交付时由你把网页和所引用的附件打包，并检查解压后的相对路径。

## 嵌入方式

把场景 HTML 和一个预览文件随课件复制到相对位置。假定已有 `assets/water.html` 和 `assets/water.png`，可以用下列片段。文件名和替代文本需按实际内容修改。

```html
<section aria-label="分子构型演示">
  <iframe id="scene" title="水和氨的空间结构" allow="fullscreen"
    src="assets/water.html" style="width:100%;height:75vh;border:0"></iframe>
  <button type="button" onclick="sceneCommand('reset')">复位</button>
  <button type="button" onclick="sceneCommand('guide')">教学参考</button>
  <a target="_blank" rel="noopener" href="assets/water.html">独立打开</a>
  <a target="_blank" rel="noopener" href="assets/water.png">看静态图</a>
</section>
<script>
function sceneCommand(action, enabled) {
  const scene = document.getElementById('scene')
  if (!scene) return
  const origin = location.protocol === 'file:' ? '*' : location.origin
  scene.contentWindow.postMessage({type:'chemistry-vision/v1', action, enabled}, origin)
}
</script>
```

- 场景只处理直接父窗口发来的指定动作。`reset` 恢复初始场景，`guide` 打开教学依据。`compact` 配合 `enabled=true` 隐去内层顶栏，若这样做，要在外层另备复位和教学参考入口。普通演示不处理 `card`。对含个人讲解卡的文件，`#card` 可直接打开卡片，也可以发送 `card`。
- 本地文件的不透明来源可能需要 `*`，只向已知的内嵌演示发送以上无敏感内容的显示指令。跨域页面不要发教案、文字或身份信息。用本地 HTTP 地址时保持同源。无需联网，无需在课堂上运行 Kimi。
- 当前页加载一个活动场景，翻走时把 iframe 从 DOM 移除或换成静态图。不要在后台同时运行许多视频或 WebGL 场景。保留按钮导航和大屏触摸区。手指在画布上旋转和缩放，不要在外层抢夺该手势去翻页。
- 网页与附件组成一个文件夹，解压后放映。若老师要单文件，可在编写时把每份场景的原始 HTML 字节编码为 Base64，播放时解码到当前 iframe 的 `srcdoc`。按 UTF-8 解码。先从当前页移除上一份场景，再装载下一份。不要用运行时 `fetch(file://...)`。
- 在断网的播放器里实际打开最终演示，操作单指、触摸按钮、双指、全屏和返回。检查所有可见符号、条件和课本出处。一体机有访问限制时可以独立打开场景或改用静态后备图。

## 改画面时保护内容

可以改外框、排版或另画与老师风格统一的界面。沿用测得的原子坐标、键连接、箭头、化学式、立体方向、单位、条件与出处。只做统一缩放和刚体变换，不能按长宽分别拉伸。角度从空间坐标求，不能从投影读数。要修改底稿或纳入个人库时先读 [个人扩充规范](extension.md)。

## 演示空间角和投影

如果本页要测距、测角，直接把完整的场景网页放入上面的 iframe，给出独立打开入口。用 `lab/mol/H2O` 时，依次点「测量」、H、O、H。从「正视」到「侧视」，两个氢逐渐在画面上重合，读数仍约为 104.5°。点「转回」可恢复选择时的视角。引用时保留几何数据来源，勿从透视截图量角。双模型可以对比，测量的三个点要在同一侧选取。双原子分子只能测核间距。三点共线时用「横看」和「沿轴」。下方的 `#model` 精简模式要先点「打开完整实验室」才能选点。

## 把可以旋转的模型直接放在讲解文字旁

对 `lab/mol/…`、`lab/solid/…`、`lab/cloud/…` 以及双模型条目，用导出的 HTML 加上 `#model`。同一套三维数据会在幻灯片内实时绘制。此模式有旋转、缩放、自转、复位和教学参考按钮，右上角能展开完整实验室。让内层画布至少有 320 × 300 CSS 像素，课堂双模型尽量给 660 × 440 或更大空间。浏览器若未授权内层全屏，外层需提供扩展画框或独立打开的方式。

```html
<iframe id="molecule" title="比较水和氨的孤电子对"
  src="assets/V01.html#model?pairs=1&amp;labels=1"
  allowfullscreen sandbox="allow-scripts"
  style="width:100%;height:66vh;border:0"></iframe>
```

| 参数 | 用途 |
|---|---|
| `theme=dark` | 适应深色课件，默认白底 |
| `spin=1` | 初始自转，系统开启减少动效时不自动转 |
| `labels=1` | 在可见粒子上写元素或离子符号 |
| `pairs=1` | 为水、氨加孤电子对的方向示意，不增加原子 |
| `style=ball`、`stick`、`space` | 分子采用球棍、棍状或比例模型。孤电子对与比例模型同时请求时用球棍 |

全文件都要用原场景内容。不要替换坐标，不根据一张图猜测背面。老师拖动后能看见原先被遮住的原子，双模型联动时各自的比例尺独立。

## 单文件 HTML 课件

将 **实际导出的 HTML 文件字节** 预先编码为 Base64，按需解码。下面函数在创建放映页时调用一次。每次翻页要运行它返回的清理函数。

```js
function mountModel(frame, base64) {
  const bytes = Uint8Array.from(atob(base64), c => c.charCodeAt(0))
  const url = URL.createObjectURL(new Blob([bytes], {type:'text/html;charset=utf-8'}))
  frame.src = url + '#model?labels=1'
  return () => {
    frame.remove()
    URL.revokeObjectURL(url)
  }
}
```

如果用 `srcdoc`，通过 `new TextDecoder().decode(bytes)` 写入完整 HTML。在加载完毕后从父页发送第一条 `model` 指令切换模式。以下指令只放在父页。不要给无关窗口发消息。

```js
const frame = document.getElementById('molecule')
function tell(action, extra = {}) {
  frame.contentWindow.postMessage({type:'chemistry-vision/v1', action, ...extra}, '*')
}
// 这条命令用在 srcdoc 首次加载后，指定或更新显示偏好
tell('model', {options:{labels:true, pairs:true, theme:'dark'}})
// 下列命令供外层按钮按需要调用
const rotateLeft = () => tell('modelControl', {command:'left'})
const pause = () => tell('modelControl', {command:'pause'})
const reset = () => tell('reset')
```

`modelControl` 接受 `left`、`right`、`up`、`down`、`in`、`out`、`play`、`pause`、`toggle`、`reset`。单次转动 15°。复位将停止自转，回到原始姿态和缩放。直接父页还可接收 `event` 为 `expanded` 或 `model` 的同协议消息，分别对应展开实验室和回到嵌入模型。先验证 `e.source === frame.contentWindow` 和 `e.data?.type === 'chemistry-vision/v1'`。只用于显示切换，勿把收到的数据当成脚本执行。

放映机禁用脚本或内嵌页时，保留导出的预览 PNG、分步图或 MP4，作为讲课备用。图片和视频没有空间测量与实时旋转功能。

## 从指定环节开始讲

在 `read_visual` 里核对该资源的 `steps`、标题和页码。对提供分步的教材图解或反应演示，使用 **从 1 开始** 的步号。演示的独立 HTML 本身就能定位步骤。单文件课件可把片段加在 Blob URL 后。展示第 2 步时可以这样写。

```html
<iframe id="motion" src="assets/V04.html#step=2"
  title="第二步演示" sandbox="allow-scripts" allow="fullscreen"
  style="width:100%;height:82vh;border:0"></iframe>
```

同一场景中切换步骤无需重载整个文件。下面的 `step` 指令只在场景就绪后发送。先监听回复，再导航到 `#step=N` 就能收到首次定位结果。

```js
const motion = document.getElementById('motion')
const protocol = 'chemistry-vision/v1'
window.addEventListener('message', e => {
  if (e.source !== motion.contentWindow || e.data?.type !== protocol) return
  if (e.data.event === 'step') console.log('已到第', e.data.step, '步')
  if (e.data.event === 'invalidStep') console.warn('请核对资源和步号')
})
function toStep(n) {
  motion.contentWindow.postMessage({type:protocol, action:'step', step:n}, '*')
}
```

不要给单个分子、静态原图、没有分步的场景或个人版本套用这组编号，也不要把 `#model` 与 `#step` 混写。演示的操作可以改变画面。若教师要求回到某一固定状态，重新发送对应步号。保留原始物态、单位、反应条件和近似说明。让教案备注与实际打开的步骤一致，并在放映尺寸上核验全屏、手写、退出、翻页和恢复。

例如讲 O=C=O 时，可以先给学生看能转动的模型，再让老师按“一起看箭头”，打开 `explore/x4-vectors` 的第 2 步。下一步改变夹角的是假设模型，不能把它说成二氧化碳分子的平衡构型。

## 画批注和复用三维视角

批注属于屏幕上的线条。若要在水分子的两条 O—H 键上画箭头，先暂停模型，锁住下层交互。教师想转动模型时，先隐藏线条。恢复线条之前把模型放回当时的观察角度。单文件样课第 8 页可参考这一流程。

```js
let bookmark
const adapter = ({source, data}) => {
  if (source !== frame.contentWindow || data?.type !== 'chemistry-vision/v1') return
  if (data.event === 'pose') {
    bookmark = data.pose
    // data.boxes 给出各画布在内层窗口中的 x、y、width、height
    frame.inert = true
    // 在外层画布上启用手写
  }
  if (data.event === 'poseRestored') {
    frame.inert = true
    // 依据当前 data.boxes 重新定位笔迹，再显示批注
  }
  if (data.event === 'invalidPose') {
    frame.inert = false
    // 保持批注隐藏，提示教师检查模型和显示模式
  }
}
window.addEventListener('message', adapter)
const startDrawing = () => tell('capturePose')
const showSavedInk = () => bookmark && tell('restorePose', {pose:bookmark})
// 关闭这页时调用 window.removeEventListener('message', adapter)
```

`capturePose` 在内嵌模型模式下暂停自转，返回该资源的相机状态，包括每个视角的单位四元数与统一缩放。原样保留 `pose` 对象。在相同资源、球棍或比例模式、标记和孤电子对设置下恢复。若改变了显示设置，先用 `model` 恢复设置，等到 `event="model"` 再恢复视角。不要让任意网页修改相机记录。恢复失败时不会只改变对照图中的一半。

批注坐标以所在视图中心为原点，以该视图宽高中较小者为单位。屏幕尺寸变化后，用 `tell('modelBounds')` 取新边界，等待 `event="modelBounds"` 的 `boxes`，按同一规则重画。停止书写且隐藏批注后，设 `frame.inert = false` 以恢复旋转和缩放。每次改变观察角度都应重新核对指示线。
