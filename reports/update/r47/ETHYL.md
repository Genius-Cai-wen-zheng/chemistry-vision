# 关闭教学参考后的侧栏点按复查

从随堂包首页进入第 06 项溴乙烷的消去，按顺序点击步骤编号 0、1、2。分别从教学参考中打开六张图并关闭，随后回到侧栏，逐次点开 117、52、56 页。全部使用 Firefox 断网 file 模式和 1366 × 768 视口。期望窗口打开，图像解码后与对应教材页的发布字节相符，关闭后仍停在步骤 2。

两轮对照只改变主动点按间隔。快点轮仍包含浏览器自动等候目标可点、图像解码、关闭弹窗和取证的时间，不能由此断言高负载下必然没有漏点。7.5 秒为开窗观察上限，不是性能分数。

## 额外点按间隔 360 毫秒

演示/06-溴乙烷消去.html，SHA-256 为 e977ecbde3d8604c2fba46ba8910974752ebee45c644f2d45afebb227dd5bd62。[原始事件](ethyl/teacher/actual.json) · [阶段 2](ethyl/teacher/step2.jpg)。

|入口|源页|预期操作|实际接收的点击|显示与关闭后步骤|级别与结论|
|---|---|---|---|---|---|
|教学参考|B5-P117|source:B5-P117|source:B5-P117|选择性必修 3 · 第 117 页 · PDF 第 124 页，仍为步骤 2 true|P1 通过|
|教学参考|B5-P52|source:B5-P52|source:B5-P52|选择性必修 3 · 第 52 页 · PDF 第 59 页，仍为步骤 2 true|P1 通过|
|教学参考|B5-P56|source:B5-P56|source:B5-P56|选择性必修 3 · 第 56 页 · PDF 第 63 页，仍为步骤 2 true|P1 通过|
|教学参考|B5-P54|source:B5-P54|source:B5-P54|选择性必修 3 · 第 54 页 · PDF 第 61 页，仍为步骤 2 true|P1 通过|
|教学参考|B4-P50|source:B4-P50|source:B4-P50|选择性必修 2 · 第 50 页 · PDF 第 56 页，仍为步骤 2 true|P1 通过|
|教学参考|B4-P57|source:B4-P57|source:B4-P57|选择性必修 2 · 第 57 页 · PDF 第 63 页，仍为步骤 2 true|P1 通过|
|侧栏|B5-P117|page:4:117|page:4:117|选择性必修 3 · 第 117 页 · PDF 第 124 页，仍为步骤 2 true [截图](ethyl/teacher/open-side-B5-P117.jpg)|P1 通过|
|侧栏|B5-P52|page:4:52|page:4:52|选择性必修 3 · 第 52 页 · PDF 第 59 页，仍为步骤 2 true [截图](ethyl/teacher/open-side-B5-P52.jpg)|P1 通过|
|侧栏|B5-P56|page:4:56|page:4:56|选择性必修 3 · 第 56 页 · PDF 第 63 页，仍为步骤 2 true [截图](ethyl/teacher/open-side-B5-P56.jpg)|P1 通过|

## 额外点按间隔 0 毫秒

演示/06-溴乙烷消去.html，SHA-256 为 e977ecbde3d8604c2fba46ba8910974752ebee45c644f2d45afebb227dd5bd62。[原始事件](ethyl/fast/actual.json) · [阶段 2](ethyl/fast/step2.jpg)。

|入口|源页|预期操作|实际接收的点击|显示与关闭后步骤|级别与结论|
|---|---|---|---|---|---|
|教学参考|B5-P117|source:B5-P117|source:B5-P117|选择性必修 3 · 第 117 页 · PDF 第 124 页，仍为步骤 2 true|P1 通过|
|教学参考|B5-P52|source:B5-P52|source:B5-P52|选择性必修 3 · 第 52 页 · PDF 第 59 页，仍为步骤 2 true|P1 通过|
|教学参考|B5-P56|source:B5-P56|source:B5-P56|选择性必修 3 · 第 56 页 · PDF 第 63 页，仍为步骤 2 true|P1 通过|
|教学参考|B5-P54|source:B5-P54|source:B5-P54|选择性必修 3 · 第 54 页 · PDF 第 61 页，仍为步骤 2 true|P1 通过|
|教学参考|B4-P50|source:B4-P50|source:B4-P50|选择性必修 2 · 第 50 页 · PDF 第 56 页，仍为步骤 2 true|P1 通过|
|教学参考|B4-P57|source:B4-P57|source:B4-P57|选择性必修 2 · 第 57 页 · PDF 第 63 页，仍为步骤 2 true|P1 通过|
|侧栏|B5-P117|page:4:117|page:4:117|选择性必修 3 · 第 117 页 · PDF 第 124 页，仍为步骤 2 true [截图](ethyl/fast/open-side-B5-P117.jpg)|P1 通过|
|侧栏|B5-P52|page:4:52|page:4:52|选择性必修 3 · 第 52 页 · PDF 第 59 页，仍为步骤 2 true [截图](ethyl/fast/open-side-B5-P52.jpg)|P1 通过|
|侧栏|B5-P56|page:4:56|page:4:56|选择性必修 3 · 第 56 页 · PDF 第 63 页，仍为步骤 2 true [截图](ethyl/fast/open-side-B5-P56.jpg)|P1 通过|

