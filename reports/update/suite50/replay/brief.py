"""Render the brief from the same signed input tables as the detailed report."""
import json,collections,math
from pathlib import Path
def brief(r,get):
    build=r['version']['build'];stage=r['version']['sceneVersion']
    n={'69350c6f0f146867':50,'040ff1d015bc538d':51}[build]
    fixture=get('control/fixture.json');manifest=fixture['distribution'];a=fixture['standalone'];sc=f'science{n}'
    acts=r['status'];tim=acts['模拟性能'];st=r['stepDetails'];media=r['media'];files=media['gallery'];extra=media['extra']
    cr=r['camera'];proof=cr['classification'];aux=sum(proof['auxiliary'].values())
    count=proof['actual'];failed=sum(v for k,v in count.items()if k.endswith('/失败'))
    good=sum(v for k,v in count.items()if k.endswith('/通过'))
    hints=proof['focus']['measurements'];nerr=sum(v['hint']!='通过'for v in hints)
    assert len(hints)==29
    readings=[v for v in hints if v['key'].startswith('solid-')and v['count']==2]
    assert len(readings)==3
    text='、'.join(v['key'][6:-4]+' '+str(v['displayPm'])+' pm'for v in readings)
    trial=get('raw/lesson-layout.json');firefox=get('raw/lesson-offline.json')['browser']
    controls=r['extraPageControls']['page-control'];links=r['continuation']
    prior=get('control/r49-delta.json') if n==50 else get('control/r50-delta.json')
    assert r['assessedProject']==11224 and not r['remainingProject']
    project=acts['项目'];status=project.get('失败',0)
    description=(f"另有 {nerr} 条提示需要修订。" if nerr else '测量后提示的 29 个原始问题均已按本版实点复核。')
    version=f'R{n}'
    lines=[
        f'# 化学视界 {version} 独立复验',
        '',
        f"**原定 11,224 个项目均已在 {version} 直接复验。其中 {project.get('通过',0):,} 项通过，{status} 项失败。{description}** 另有 {tim.get('失败',0)} 项模拟计时未达到建议值。Windows 希沃现场 8 项待实机验证，暂不能签署课堂可交付结论。",'',
        '[打开本地检索](index.html) · [原项目逐项对照](coverage.csv) · [课件和出处](assets.csv) · [课堂指引和按钮](GUIDE.md) · [测量提示](focus.csv) · [模拟计时](PERFORMANCE.md) · [真机操作单](SEEWOCHECK.md) · [检测边界](LIMITS.md) · [重放说明](REPLAY.md)','',
        '## 课堂上应留意什么','']
    if n==50:
        assert nerr==29 and failed==29 and not proof['unverified']
        lines+=['1. 14 个双原子分子完成核间距测量后仍显示“再选一点测角”。晶体筛选成只有一个粒子的 12 个状态和只有两个粒子的 3 个状态也会继续要求选点。相关问题记为 P2。已确认双原子只显示距离，单一粒子未产生距离，少于三粒子未生成角度。','2. 初轮两个 Mg 状态的探针没有点中球心。使用实际绘制程序的矩阵再测，两个状态都选中了 Mg 原子。初测记录保留，判定采用复查。未观察到把这三个晶体片段称为“双原子分子”的文字。']
    else:
        lines+=['1. 14 种双原子各点两个原子，检查初始、读距和清除后的提示。另用四种双模型组合检查同时展示不同原子数时的操作，先左再右、再回左侧，核对当前点序、读数与测角资格。','2. 晶体按实际可见粒子数分别验证。单一粒子时按提示选择“全部”，双粒子时核验仅给距离，随后切回“内部”并复位。对应晶体未被称作“双原子分子”。']
    lines+=['3. 金刚石、晶体硅和 3C-SiC 同时开启“内部”和“剖切”后，以各自晶胞长度标定两个显示点的核间距。读数为 '+text+'。这些点之间的距离不能直接当作键长。','',
      f"附加视角和提示检查采用 {proof['primaryRecords']} 条观测，{good} 通过，{failed} 失败，另有 {aux} 条初测或重复观察作旁证，{len(proof['unverified'])} 条暂未确认。以上不计入原定 11,224 项。见[视角、原图与结论](camera.html)、[两次检测的采用范围](observations.csv)、[逐项测量数据](camera.json)。",'']
    if n==50:
        lines+=['4K 和 Firefox 初测用行框高度差发出四次裁切警告。复查同位置的文字范围、背景和各级裁切约束，实显读数完整。另有一次高层 tap 未捕获转动窗口，随后四次过渡测试的触点制式不符，未选到规定的三个点。保留全部原记录，并以改正触点换算的同版本试验复核。','']
    lines+=['## 逐组范围','',
      '|原定项目组|本版直接测试|通过|失败|','|---|---:|---:|---:|']
    for k,label in [(sc,'科学、教材和资源'),('local','启动、本机检索和导出'),('classroom','课堂功能'),('slides','互动课件和批注'),('links','出处、文本和按钮'),('source','单文件分步出处'),('playback','课件状态与回放'),('layouts','显示与布局'),('export','导出与嵌入'),('media','素材和媒体'),('stability','触摸、复位和往返')]:
        group=r['batches'][k]['项目']
        lines.append(f"|{label}|{sum(group.values()):,}|{group.get('通过',0):,}|{group.get('失败',0)}|")
    lines+=['',
      f"[科学数据分册](../{sc}/index.html)与主表共享其中 4,113 项。按给定材料独立重建的 38 个输入中有 17 个应接受、21 个应拒绝，{acts['基准'].get('通过',0)} 个符合预期。另有 {acts['附加反例'].get('通过',0)} 个附加反例达到预期。各类数字分列，均未把 Siri 的先前结果当成本项目成绩。原 181 条历史问题另设检索标签，本轮通过 {r['historyResults'].get('通过',0)} 条，已包含在主表内。",'',
      f"[对照 R49 的验收范围](r49.csv)列出当时实际复验的 945 条、按相同原件保留的 6,292 条、仅有上轮结果的 3,987 条。本轮逐个匹配旧编号、判据及严重度。R{n-1} 与当前发行清单相比有 {len(prior['changed'])} 个文件发生变化，另有 {prior['unchanged']:,} 个摘要一致。没有按字节相同替代本次主表复验。",'',
      '## 课件、出处与三维交互','',
      f"- [分步原页](steps.csv)覆盖 {st['courses']} 个专题、{st['steps']} 个步骤。其中 {st['crossCourses']} 个专题含 {st['cross']} 个跨页状态，另有 {st['home']} 个主页状态。实点图旁及页顶按钮合计 {st['bothButtons']} 次，并核实离线 HTML、选步导出、教材原页图及题页定位。讲评 {st['workedCourses']} 项、{st['workedSteps']} 步。",
      f"- [页码框](pages.html)在 Chromium 和 Firefox 下检查 1024、1366、1920、3840 四种宽度，共 {controls['checks']} 个数字读数。将正常页码框和加宽后的相同读数进行对照。",
      f"- [点测复算](measured.csv)保留 {r['measurements']['measurements']} 组读数及坐标。[三维证据](depth.html)涵盖实际球体、圆柱及深度变化。水、氨、甲烷、二氧化碳和苯在切换观察方向后使用同一世界坐标。转动中捕获 {len(proof['timelines'])} 次浏览器指针按下，同时检查接手拖动、抬手释放和恢复视角。",
      f"- [双指转单指](pinch.csv)复算主模型和嵌入页共 {links['原触控项目']} 份原事件记录。另有 {links['补测']} 次在两个方向保留一指拖动，以及 {links['诊断反例']} 个故意复用刚抬起手指编号的反例。以实际 PointerEvent 的 ID 为准，检查先抬起的指与继续移动的指不同，且中间无新指按下。CDP 发送的触点 ID 和浏览器分配的 ID 分开记录。",
      '- 课堂样例在 Linux 浏览器内断网检查了模型选点、按钮和批注。PPTX 解包和软件渲染仅用于核对文稿内容，原生放映与真机测试仍需学校实际设备。所有未测范围详见[检测边界](LIMITS.md)。','',
      '## 模拟性能和真机边界','',
      '新进程经脚本读盘的三种模式、自动模式的三次重复冷启动、本机服务的两条授课入口和已经进入课件后的回放分开列在[模拟计时](PERFORMANCE.md)。内存为回收后脚本堆的五次读数，不足以证明真机长时间运行无增长。课堂现场还要独立核对整机内存、外部触控响应和稳定性。','',
      '## 素材完整性','',
      f"[逐件解码](media.html)覆盖 {media['galleryAssets']:,} 项素材，共 {media['galleryFiles']:,} 个素材库文件。独立核验 {media['extraFiles']:,} 份附加载荷、图像或包内副本，包含 778 张课本原页。对 {media['videoFiles']} 段主库视频重新做全流解码，元数据共 {media['metadataFrames']:,} 帧，时长 {media['durationS']:,} 秒。亮度和变化检测使用每秒两次、共 {media['samples']:,} 帧的定时抽样。另复验 {media['sidecarRechecks']} 个压缩包中的视频副本。见[解码清单](streams.csv)与[全部素材记录](media.csv)。",'',
      '第 4 册的 PDF 序号 142亮度没有变化。已单独从教材源文件渲染第 141 至 143 页，确认 142 是原页留白，前后页有内容。判定及对应文件摘要见原始记录中的 `control/flat-page.json`。','',
      '## 版本、环境和原始记录','',
      '|输入|本轮识别结果|','|---|---|',
      f'|版本与场景|{build} / {stage}|',f'|发行清单|{manifest}|',
      f"|app.js|{get('control/local.json')['distApp']}|",f"|Linux 本机程序|{fixture['runtime']['linux-amd64']}|",f"|Windows 程序摘要|{fixture['runtime']['windows-amd64']}|",
      *[f"|{name}|{a[name]}|"for name in ('ChemistryVision-3D.html','ChemistryVision-Classroom.zip','Polarity-Live.html','Polarity-3D.pptx')],
      f"|模拟环境|Linux x86_64，Chromium {trial['browser']}，{firefox}，Python {trial['python']}|",'',
      f"对 {fixture['payload']} 份发行载荷逐个解包，核对 {fixture['packedMatches']:,} 个文件和 {len(fixture['checkedBinaries'])} 个程序摘要。所有产品目录保持只读。教材页图按实际发行内容逐字节核实，另保存启动入口和测试环境的输入校验值。测试结束后再按清单核对。",'',
      f"[原始记录](raw.zip)按本地相对路径归档。共索引 {r['screenshots']['indexed']:,} 个截图位置，按摘要保存了 {r['screenshots']['unique']:,} 份独立图像。对应表在压缩包内 `images.json`。附加视角复查含所有原始警告，采用范围见[初测和复查对照](observations.csv)。[校验清单](SHA256SUMS.txt)覆盖本目录文件，运行命令见[复跑说明](REPLAY.md)。",'']
    return '\n'.join(lines)
