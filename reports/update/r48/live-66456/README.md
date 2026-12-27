# 讲稿关闭后触屏复查

在新建 Firefox 断网上下文，以 1366×768 CSS 像素从互动课件独立打开各页。先确认原图中的模型可见，再揭示答案、打开讲稿、关闭讲稿。第 6 页点一次并排测量，第 4 页点一次打开三维测量，第 5 页切换两次孤电子对。课件文件摘要为 324a85b77cd9de96c8cedd3e8ad43f7f944c5a6e9b25ee249423950d02035204。

展开窗口须在等待 7.5 秒内显示 iframe，随后另核读所加载的对象编号和视图。每个触点检查中心命中、可信的指针按下与抬起、点击的实际对象、打开后内容和返回状态。第一次点讲稿时按下、抬起命中讲稿，浏览器生成的 click 可能落在已经打开的 dialog。因而同时检查讲稿文字、可信事件和实际按钮。

按原始事件时间戳分段，直到下一次记录目标之前。原始 targets 数组中的 events 仅列出从该时刻到本轮结束、同名操作累计收到的事件，重复的“返回”和“孤电子对”可能重叠。下表依据根级 checks 每项的原始 events 重新分段，未重复计数。

[原始事件](actual.json) · [逐次分段](windows.json) · [复跑脚本](../live.py)

|页码与轮次|展开前模型|预期|实际及证据|级别与结论|
|---|---|---|---|---|
|1-page6|lab/mol/H2O/NH3|打开相同模型，返回原页|lab/mol/H2O/NH3，2 个视口，回到 #p6 [展开图](1-page6-open.jpg) [结果](1-page6-after.jpg)|P1 通过|
|2-page6|lab/mol/H2O/NH3|打开相同模型，返回原页|lab/mol/H2O/NH3，2 个视口，回到 #p6 [展开图](2-page6-open.jpg) [结果](2-page6-after.jpg)|P1 通过|
|3-page4|lab/mol/CH4|打开相同模型，返回原页|lab/mol/CH4，1 个视口，回到 #p4 [展开图](3-page4-open.jpg) [结果](3-page4-after.jpg)|P1 通过|
|4-page5|lab/mol/CH4/NH3|显示与隐藏孤电子对|隐藏孤电子对 → 显示孤电子对 [结果](4-page5-after.jpg)|P1 通过|
|5-page6|lab/mol/H2O/NH3|打开相同模型，返回原页|lab/mol/H2O/NH3，2 个视口，回到 #p6 [展开图](5-page6-open.jpg) [结果](5-page6-after.jpg)|P1 通过|

## 逐个按钮

|轮次|标签|目标|实际按下与抬起|浏览器 click 目标|级别与结论|
|---|---|---|---|---|---|
|1-page6|看答案|show|show → show|show|P1 通过|
|1-page6|讲稿|notes|notes → notes|dialog|P1 通过|
|1-page6|返回|close|close → close|close|P1 通过|
|1-page6|并排测量|lab/4|lab/4 → lab/4|lab/4|P1 通过|
|1-page6|返回|close|close → close|close|P1 通过|
|2-page6|看答案|show|show → show|show|P1 通过|
|2-page6|讲稿|notes|notes → notes|dialog|P1 通过|
|2-page6|返回|close|close → close|close|P1 通过|
|2-page6|并排测量|lab/4|lab/4 → lab/4|lab/4|P1 通过|
|2-page6|返回|close|close → close|close|P1 通过|
|3-page4|看答案|show|show → show|show|P1 通过|
|3-page4|讲稿|notes|notes → notes|dialog|P1 通过|
|3-page4|返回|close|close → close|close|P1 通过|
|3-page4|打开三维测量|lab/2|lab/2 → lab/2|lab/2|P1 通过|
|3-page4|返回|close|close → close|close|P1 通过|
|4-page5|看答案|show|show → show|show|P1 通过|
|4-page5|讲稿|notes|notes → notes|dialog|P1 通过|
|4-page5|返回|close|close → close|close|P1 通过|
|4-page5|显示孤电子对|pairs|pairs → pairs|pairs|P1 通过|
|4-page5|隐藏孤电子对|pairs|pairs → pairs|pairs|P1 通过|
|5-page6|看答案|show|show → show|show|P1 通过|
|5-page6|讲稿|notes|notes → notes|dialog|P1 通过|
|5-page6|返回|close|close → close|close|P1 通过|
|5-page6|并排测量|lab/4|lab/4 → lab/4|lab/4|P1 通过|
|5-page6|返回|close|close → close|close|P1 通过|
