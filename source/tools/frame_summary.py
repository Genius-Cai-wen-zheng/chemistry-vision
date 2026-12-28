"""Recompute classroom browser timing from archived requestAnimationFrame callbacks."""
import argparse
from pathlib import Path
import csv
import hashlib
import json
import statistics


def summary(base, destination):
    labels=['model-spin','collision-active','collision-resumed']
    names={'auto':'Chromium 自动','software':'Chromium 软件三维','webgl':'Chromium 强制 WebGL','firefox':'Firefox'}
    head=['批次','视口','配置','试次','缓冲就绪 ms','水分子旋转 p95 ms','碰撞示意 p95 ms','继续播放 p95 ms','超过 33.3 ms 的段数','记录文件']
    lines=['# R51 浏览器帧间隔复算','',
           '从原始时间戳重算每段的帧间隔第 95 百分位。测试在 Linux x86-64 上运行，使用本地服务和无头浏览器。首轮每种组合各测 1 次，第二批选 3 种配置各重新启动 3 次。两个批次分别统计，未筛掉慢帧。','',
           '每段约 2.2 秒，相邻浏览器回调时间戳之差先保留两位小数，再取排序后第 ⌈0.95n⌉ 项。表中单位均为毫秒。缓冲就绪为启动新浏览器至水模型画布分配缓冲区，不能证明屏幕已经显示或手指触摸已生效。','',
           '本次使用的都是浏览器模拟触控。强制 WebGL 运行于软件模拟器。33.3 ms 是本项目供参考的建议值。系统触控延迟、Windows 图形驱动、教室最后一排可读性和希沃真机表现另行记录。','',
           '[各次采样 CSV](trials.csv) · [汇总数据](summary.json) · [测试代码](../../../source/tools/frameqa.py) · [复算脚本](../../../source/tools/frame_summary.py)']
    records=[]
    digest={}
    stats={}
    for name,n in [('normal',1),('repeats',3)]:
        folder=base/name
        meta=(folder/'files.txt').read_text().splitlines()
        sources={name:val for val,name in (s.split('  ',1)for s in meta)}
        lines+=['','## '+('第一批' if n==1 else '重复采样'),'',
                f'[输入文件摘要]({name}/files.txt) · [运行记录]({name}/status.txt)','',
                '| 视口及配置 | 缓冲就绪 | 转动水 | 反应播放 | 暂停后继续 |',
                '|---|---:|---:|---:|---:|']
        slow=within=0
        times=[]
        for size in ['1366x768','1920x1080']:
            for mode, label in names.items():
                if mode=='webgl' and n>1:
                    continue
                f=folder/f'{size}-{mode}.json'
                filename=f.relative_to(base).as_posix()
                blob=f.read_bytes()
                digest[filename]=hashlib.sha256(blob).hexdigest()
                data=json.loads(blob)
                assert len(data['trials'])==n
                assert data['app']==sources['dist/app.js'] and data['style']==sources['dist/app.css']
                sequence=[]
                for trial in data['trials']:
                    assert trial['requested']==mode and 'x'.join(map(str,trial['viewport']))==size
                    assert not trial['external'] and not trial['errors']
                    if mode=='webgl':
                        assert trial['pipeline']=='webgl-mesh' and trial['softwareWebGL']
                    else:
                        assert trial['pipeline']=='raycast-zbuffer'
                    values=[]
                    for step in labels:
                        metric=trial['metrics'][step]
                        samples=metric['samples']
                        dt=sorted(round(b[0]-a[0],2)for a,b in zip(samples,samples[1:]))
                        assert min(dt)>0 and len(dt)==metric['intervals']['count']
                        p95=dt[(95*len(dt)-1)//100]
                        assert p95==metric['intervals']['p95']
                        assert (p95<=33.3)==trial['performanceTarget33_3'][step]
                        values.append(p95)
                    millis=trial['bufferMs']
                    runs=sum(t>33.3 for t in values)
                    slow+=runs
                    within+=len(values)-runs
                    records.append([name, size, label, trial['run'],millis,*values,runs,filename])
                    times.extend(values)
                    sequence.append([millis]+values)
                def show(vals):
                    return ' / '.join(str(k) for k in vals)
                lines.append('| ['+size+' '+label+']('+filename+') | '+' | '.join(map(show,zip(*sequence)))+' |')
        lines+=['',f'按单段 p95 ≤ 33.3 ms 比较，{len(times)} 段中 {within} 段达到建议值，{slow} 段超过。最长的单段 p95 为 {max(times)} ms。']
        stats[name]=dict(samples=len(times),underOrEqual=within,above=slow,median=statistics.median(times),max=max(times))
    destination.mkdir(exist_ok=True,parents=True)
    with (destination/'trials.csv').open('w',encoding='utf-8-sig',newline='')as f:
        out=csv.writer(f,lineterminator='\n')
        out.writerow(head)
        out.writerows(records)
    (destination/'README.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    (destination/'summary.json').write_text(json.dumps(dict(results=stats,sha256=digest),indent=1)+'\n')
    print(stats)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('folder',type=Path)
    cli.add_argument('--out',type=Path,required=True)
    args=cli.parse_args()
    summary(args.folder,args.out)
