# 本机浏览器帧间隔

[R51 浏览器帧间隔](r51/README.md) · [可复算的原始结果](r51/summary.json)

[R49 浏览器观察](r49/README.md)列出新版两种分辨率的原始帧间隔和复跑方法。每一组都单独计数。到教室还要记录手指操作与真实放映效果。

## 历史轮次

**此前独立记录的 24 项中有 19 项未达标，仍按 P2 保留。** 见[原始结论](../independent/REPORT.md)。以下是额外的定位试验。云端 Linux 使用 Chromium 156、Firefox 153 和本机回环服务，无希沃、实屏独显、外拍或 Windows 课堂播放器。加载、屏幕比例、显卡和并行任务的差异都会改变结果。

教学上先保留自动模式。安装后打开「10 希沃课堂演练」，在计划使用的实际分辨率、浏览器缩放与系统缩放下录一轮。若硬件加速不可用，可尝试软件三维，或使用随课 MP4 讲解。软件三维直接对空间球面和有限圆柱面求交，按深度判断遮挡。强制 WebGL 是否能加速取决于显卡及驱动。

## 已运行服务上的回放

老师的本机服务在前台运行，以浏览器逐次新建会话。测试监听请求，网页仍从真实本机服务获取文件。每次检查空白基线、静止状态、旋转、停止、复位、碰撞播放、暂停和继续播放。依据 `requestAnimationFrame` 的回调间隔取第 95 百分位，用代码对同范围内的画布、滑块或状态复位作独立断言。每段活动约 2.2 秒。回调次数不能替代屏幕上真正呈现的帧数。

| 视口，DPR 为 1 | 水分子旋转 p95，毫秒 | 碰撞播放 p95 | 继续播放 p95 |
| --- | ---: | ---: | ---: |
| Chromium 自动 1366 × 768 | 16.8 / 33.3 / 16.8 | 16.8 / 16.8 / 16.8 | 33.3 / 16.8 / 16.8 |
| Chromium 自动 1920 × 1080 | 49.9 / 16.8 / 16.8 | 16.8 / 16.8 / 16.8 | 16.8 / 16.8 / 16.8 |

[六次观测的原始序列](frames-loopback.json) · [最初负载观测](frames-under-load.json)

在这 18 段活动中，17 段的 p95 不超过 33.3 毫秒，最长单次间隔仍有 300 毫秒。启动新浏览器至出现水分子画布缓冲区用时 1,703 至 2,948 毫秒。这里只测到了指定浏览器节点，不能用作真实冷启动或点击到实屏反馈的成绩。

## 高分辨率和桌面缩放模拟

这一组在后台导出课件、大文件传输等负载下进行，进程绑定到两个逻辑 CPU。各条件各一次。DPR 是浏览器模拟比例，未修改真实桌机设置。每一行的链接都保留原始样本、长帧和状态。33.4 按超过建议值记录，数值精度受浏览器影响。

| 测试组合 | 旋转 p95，毫秒 | 播放 p95 | 继续 p95 |
| --- | ---: | ---: | ---: |
| [Chromium 自动 3840 × 2160](frames-4k-auto.json) | 50.1 | 50.0 | 33.4 |
| [Chromium 禁用 WebGL 3840 × 2160](frames-4k-software.json) | 50.1 | 50.0 | 50.0 |
| [Chromium 强制 WebGL 3840 × 2160](frames-4k-webgl.json) | 700.0 | 100.1 | 116.6 |
| [Firefox 3840 × 2160](frames-4k-firefox.json) | 17.44 | 67.10 | 67.32 |
| [Chromium 自动 2560 × 1440，DPR 1.5](frames-dpr-2560x1440.json) | 33.4 | 33.4 | 33.4 |
| [Chromium 自动 1920 × 1080，DPR 2](frames-dpr-1920x1080.json) | 16.8 | 16.8 | 33.3 |
| [Chromium 自动 1536 × 864，DPR 1.25](frames-dpr-1536x864.json) | 16.8 | 16.7 | 16.8 |

前四种设置使用相同 CSS 视口。自动路径选择了三维光线求交。强制 WebGL 使用网格管线，运行在此云端无硬件加速的浏览器环境下，不能据此断言学校显卡的性能。DPR 1.5 和 2 两行输出均对应约 3840 × 2160 设备像素。DPR 2 的继续播放虽然 p95 符合目标，最大单间隔达 350.1 毫秒。最后一行对应约 1920 × 1080 设备像素。

## 复跑

[从源码构建](../../source/README.md)，另开终端启动 `work/chemview --root "$PWD/dist" serve --no-open`。按实际端口修改 `URL`。下面的处理器编号对应当时的 Linux 测试机。

```bash
source env.sh
export URL=http://127.0.0.1:50761/
taskset -c 0,1 python tools/frameqa.py --trials 3 --sizes 1366x768 1920x1080 --out work/frames-loopback.json
taskset -c 0,1 python tools/frameqa.py --sizes 3840x2160 --engines auto software webgl firefox --out work/frames-4k.json
taskset -c 0,1 python tools/frameqa.py --sizes 2560x1440 --dpr 1.5 --out work/frames-150.json
taskset -c 0,1 python tools/frameqa.py --sizes 1920x1080 --dpr 2 --out work/frames-200.json
taskset -c 0,1 python tools/frameqa.py --sizes 1536x864 --dpr 1.25 --out work/frames-125.json
```

加入模拟比例选项后，复跑脚本还会检查完整画布指纹。早一轮记录使用画布编码前段作为复位标志。独立浏览器复验及现场表单另列，不把不同环境的次数相加。
