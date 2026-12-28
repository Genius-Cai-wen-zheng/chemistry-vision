"""Write a Chinese report from the captured timing data, keeping each run visible."""
import json
from pathlib import Path
def generate(get):
    document=get('control/frame-observations.json')
    count=document['counts'];t=document['touch'];cold=document['cold'];m=document['measurements']
    rc=get('raw/touch-auto.json');p=get('low/raw/portable.json');edition=rc['versionAtStart']['build']
    zh={'touch-auto':'自动选择','touch-canvas':'禁用 WebGL','touch-webgl':'优先 WebGL 2'}
    lines=[f'# {edition} 在 Linux 共享主机的模拟计时','',
        f'本次 24 项 P2 观测中有 {count.get("通过",0)} 项达到建议值，{count.get("失败",0)} 项未达到。这里的结果来自浏览器模拟，希沃现场性能、系统级触摸响应和整机内存均待实机验证。',
        '','[主报告](README.md) · [逐项记录](index.html) · [原始证据](raw.zip) · [现场操作单](SEEWOCHECK.md)','',
        '## 运行条件','',f'Chromium {rc["browser"]}。{p.get("browser","Firefox 版本见 portable.json")}。各组独立新建浏览器进程。浏览器以无头模式运行，Playwright 启动开销、监测脚本和虚拟屏幕绘制都会影响时间。系统文件缓存可能已预热。调度时暂停了可协调的其他重负载任务，仍为共享环境。','',
        '|采样时机|UTC|CPU 亲和性|最近一分钟平均负载|可用内存 MiB|可见的相关进程数|','|---|---|---|---:|---:|---|']
    for k,title in [('start','开始前'),('pre-touch','连续切换前'),('finish','结束时')]:
        q=get('low/control/'+k+'.json')
        lines.append(f"|{title}|{q['utc']}|{', '.join(map(str,q['affinity']))}|{q['load'][0]:.2f}|{q['memKiB'].get('MemAvailable',0)/1024:.0f}|{q['processCounts'] or '无'}|")
    lines+=['','进程数包含停在测试批次之间的进程，未把它们全部视为活跃任务。此处未宣称系统独占。']
    driver=cold['repeat-1']['capability'];devices=cold['repeat-1']['devices']
    lines.extend(['',f"三次补测中的第一次可见的 GPU 设备文件为 {devices or '无'}。浏览器报告驱动为 {driver.get('driver','未知')}。强制 WebGL 2 的测量仅代表这条实际渲染路径，不能据此推测教室电脑的显卡表现。",
      '','## 20 次往返与单指旋转','',
      '每组从新建浏览器进程开始，打开水分子页面。分别记录能读取画布像素和触摸拖动后画面切实变化的累计耗时。每组在实验室与演示间往返 20 次，循环选择 5 种入射条件，检查播放、暂停、继续与复位。旋转 p95 取首次 17 次移动那段拖旋，反应 p95 合并同组 20 轮实际回放的帧间隔。单位均为毫秒。','',
      '|模式|绘制管线|画布可读|首次可旋转|旋转帧 p95|反应帧 p95|事件至下一回调 p95|完成往返|','|---|---|---:|---:|---:|---:|---:|---:|'])
    for name,v in t.items():
        lines.append(f"|{zh[name]}|{v['pipeline']}|{v['startToModelMs']}|{v['startToRotationMs']}|{v['drag']['valueMs']}|{v['motion']['valueMs']}|{v['eventToCallback']['valueMs']:.2f}|{v['turns']}|")
    lines.extend(['','下表给出强制垃圾回收后的 JavaScript 堆大小，单位 MiB。取样只反映当前浏览器进程可见的脚本堆，无法排除图形驱动、播放器和系统其他组件的泄漏。','',
     '|模式|0 次|5 次|10 次|15 次|20 次|前后差|','|---|---:|---:|---:|---:|---:|---:|'])
    for name,v in t.items():lines.append('|'+zh[name]+'|'+'|'.join(str(v['heapAfterGCMiB'][str(q)])for q in (0,5,10,15,20))+'|'+str(v['delta'])+'|')
    climbing=[]
    for k,r in t.items():
        steps=[r['heapAfterGCMiB'][str(i)]for i in (0,5,10,15,20)]
        if all(b>a for a,b in zip(steps,steps[1:])):climbing.append(zh[k])
    deltaText=('、'.join('“'+c+'”'for c in climbing)+'组在五个检查点连续小幅上升。' if climbing else '五个采样点中没有一直升高的组。')
    lines.extend(['',deltaText+'每组只观测 20 轮，缓存、临时对象和潜在滞留在这些读数中难以区分。功能项的通过只确认切换与复位动作，持续内存增长仍须在实际设备上核实。'])
    lines.extend(['','## cold-recheck 三次新进程补测','',
       '采用应用的自动模式，每轮新建浏览器，打开 `lab/mol/H2O`，向右下移动 35 和 25 CSS 像素后检查实旋。复位后，单指每次右移 5、下移 2 CSS 像素，共移动 17 次。再切换到 `demos/motion`，在第一种入射条件下记录播放回调与轨迹序号，约 1.4 秒或至播放终点。每次的读数均保留。单位均为毫秒。','',
       '|批次|浏览器环境就绪|画布可读|首次确认旋转|旋转帧 p95|反应帧 p95|事件到回调 p95|轨迹首末序号|',
       '|---|---:|---:|---:|---:|---:|---:|---|'])
    src=get('raw/cold-recheck.json')
    for q in src['cases']:
        a=q['actual']
        if 'timeline'not in a:continue
        k=q['id'].split('/')[0];v=cold[k]
        assert a['environment']['online']==False and a['launchToFirstRotationMs']==v['firstMs']
        lines.append(f"|{k}|{a['launchToContextMs']}|{a['launchToSampleMs']}|{v['firstMs']}|{v['drag']['valueMs']}|{v['motion']['valueMs']}|{v['eventToRafP95Ms']:.2f}|{a['timeline'][0][1]} 至 {a['timeline'][-1][1]}|")
    lines.extend(['','## 每次观察的 p95 落点','',
      '对每次操作的原始帧间隔按时长升序排列，取序号 ⌈0.95 × 样本数⌉。旋转和反应使用浏览器连续帧回调的间隔。指针事件列仅记录浏览器收到事件至下一帧回调，不能代表外部高速拍摄的屏幕触控反馈。事件回调的 100 ms 项目建议值仅作现场参考。','',
      '|批次|动作|样本数|p95 序号|p95 ms|落在哪次操作|超过 33.3 ms 的帧间隔|','|---|---|---:|---:|---:|---|---:|'])
    for g,v in [*t.items(),*((k,x)for k,x in cold.items() if k!='Firefox')]:
        for name,label in [('drag','旋转'),('motion','反应'),('eventToCallback','事件到回调')]:
            q=v.get(name)
            if not q:continue
            w=q['witness'];p=w['position']
            if 'turn'in w:mark=(f"第 {w['turn']} 轮，"if w['turn']else '首次拖旋，')+f'第 {p} 个间隔'
            else:mark=f"{w['action']}，{w['event']}，事件 {p}"
            if name=='motion':
                scenario=(w['turn']-1)%5+1 if g in zh else 1
                mark+=f'，入射条件 {scenario}'
            lines.append(f"|{zh.get(g,g)}|{label}|{q['N']}|{q['rank']}|{q['valueMs']:.2f}|{mark}|{q['beyond33_3']if name!='eventToCallback'else '不适用'}|")
    lines.extend(['', '## 本地授课服务和直接打开文件','',
       '下表从启动本机授课程序之前计时，包含它输出地址、浏览器启动、新建触控环境、打开网页、读取三维像素、触摸旋转的全过程。仅允许访问回环地址，无外网。所有时间从同一起点累计，单位毫秒。','',
       '|入口|首个模型|请求数|输出地址|浏览器环境|画布节点|像素可读|首次可旋转|','|---|---|---:|---:|---:|---:|---:|---:|'])
    services=get('raw/service-speed.json')
    items={q['id']:q['actual']for q in services['cases']if 'toRotationMs'in q['actual']}
    online=[]
    for k,v in document['service'].items():
        q=items[k]
        assert q['environment']['local']=='chemview' and not q['issues']
        opening={'lab/mol/CH3CH2OH':'乙醇','lab/mol/H2O':'水'}[q['environment']['id']]
        online.append(q['environment']['online'])
        lines.append('|'+k+'|'+opening+'|'+str(len(q['requests']))+'|'+'|'.join(str(v[f])for f in ('printedAddressMs','toContextMs','toSelectorMs','toModelMs','toRotationMs'))+'|')
    lines.extend(['','两次均通过实际 Linux 程序的 `serve --no-open --lab` 发布，使用活动的浏览器网络栈，仅放行正式的 127.0.0.1 服务地址。浏览器的 navigator.onLine 两次分别为 '+ '、'.join(str(q).lower() for q in online)+'。通过规则阻断外网与在学校拔网线或禁用网络适配器是两种不同的测试条件。'])
    ff=cold['Firefox']
    lines.extend(['',f"Firefox 断网直接打开本地水分子文件，读到模型为 {ff['modelMs']} ms，点放大并确认画面变化为 {ff['zoomMs']} ms。portable/OFFLINE 另一次打开水分子文件，结束点是首个模型可见。",
       '','## 24 项原始判定','',
       '目标按项目建议，首课件离线可交互 5,000 ms、活动帧间隔 p95 为 33.3 ms。各行按记录中的动作定义。用回环文件拦截构造的断网环境还包括测试脚本读取文件、计算摘要和逐个响应请求的开销。与本机直接启动服务或直接打开文件的结果应分别解读。',
       '','|记录 ID|实测 ms|建议上限 ms|模拟判定|','|---|---:|---:|---|'])
    for k,q in m.items():
        lines.append(f"|{k}|{q['value']}|{q['goal']}|{q['observed']}|")
    lines.extend(['','完整原始记录在 `raw.zip` 中。见 `control/frame-observations.json`、`low/control/`、`raw/touch-*.json`、`raw/cold-recheck.json`、`raw/service-speed.json` 及 `low/raw/`。复核脚本按每组原始间隔、最近秩次和操作标签复算。各方法的首次观测均保留。',''])
    return '\n'.join(lines)
