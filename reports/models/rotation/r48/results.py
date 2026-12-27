"""Make a compact, cross-referenced report from the per-model audit and independent replay."""
from replay import *
from collections import Counter
import statistics
import re
import html

MODES=('software','gpu')
def identifier(path):return path.split('/')[-1]
def record_count(group):
    return len(group),sum(len(r['frames']) for r in group)
def metrics(group,diagnostic=None):
    out=Counter()
    out['objects']=len(group);out['molecules']=sum('/mol/' in row['id'] for row in group)
    out['crystals']=len(group)-out['molecules'];out['frames']=2*len(group)
    worst_rate=(-1,None);lowest_change=(10**9,None);max_overlap=(-1,None)
    for row in group:
        out['issues']+=len(row['issues'])
        out[row['frames'][0]['projection']]+=1
        if row['delta']['gridMovedVerified']<lowest_change[0]:lowest_change=(row['delta']['gridMovedVerified'],row['id'])
        out.update(row['delta'])
        for t,fr in enumerate(row['frames']):
            for k in ('fg','sphere','rod','guides','n','raw','far'):out[k]+=fr[k]
            pick=fr['pick']
            out['picked']+=1
            out['wrongPicks']+=pick['actual']!=pick['expected']
            out['throughTwoOrMore']+=pick['spheres']>1
            out['throughFourOrMore']+=pick['spheres']>=4
            out['differentFromCentre']+=pick['centre']!=pick['expected']
            out['rodVisibleFrames']+=fr['rod']>0
            out['edgeFrames']+=fr['raw']>0
            if pick['spheres']>max_overlap[0]:max_overlap=(pick['spheres'],[row['id'],t])
            rate=fr['raw']/fr['n']
            if rate>worst_rate[0]:worst_rate=(round(rate,10),[row['id'],t])
            if diagnostic:
                entry=diagnostic[row['id']]['frames'][t]
                out['additional128Check']+=entry['farStrict128']
                out['archivedFrames']+=int(entry['hasPng'])
                c=entry.get('control',{})
                if c:
                    out['withMultiBond']+=1
                    out['controlDivergent']+=c['divergent']
                    out['controlStrict']+=c['strict']
                    out['controlMatches']+=c['rigidMatches']
                    out['controlObjects']+=c['strict']>0
    if not group:return dict(out)
    return dict(out,highestRawRate=worst_rate,lowestMoved=lowest_change,deepestOverlap=max_overlap,
               minDegrees=min(r['degrees']for r in group),maxDegrees=max(r['degrees']for r in group),
               medianSeconds=round(statistics.median(r['seconds']for r in group),3),
               sumCaseSeconds=round(sum(r['seconds']for r in group),1))

def progress(root):
    for m in MODES:
        group=rows(root,m)
        if not group:continue
        vals=metrics(group)
        print(m,len(group),group[-1]['id'],'rays',vals['n'],'raw',vals['raw'],'far',vals['far'],
              'wrong',vals['wrongPicks'],'overlap',vals['throughTwoOrMore'],'different',vals['differentFromCentre'],
              'least changed',vals['lowestMoved'],'seconds',vals['sumCaseSeconds'],'issues',[(r['id'],r['issues']) for r in group if r['issues']])

def validate(folder):
    inputs=read(OUT/'inputs.json');glb=inputs['geometry']
    assert len(glb)==438
    assert {k:rhash(glb_path(k).read_bytes())for k in glb}==glb
    for k,digest in inputs['files'].items():assert rhash((ROOT/'dist'/k).read_bytes())==digest
    for k,digest in inputs['catalog'].items():assert rhash((DATA/k).read_bytes())==digest
    log={};compared={};sessionlogs={};issues=[]
    for mode in MODES:
        group=rows(folder,mode)
        assert len(group)==len(glb) and {row['id']for row in group}==set(glb)
        diagnostic=read(folder/f'replayed-{mode}.json')
        assert len(diagnostic['checks'])==len(glb)
        byid={r['id']:r for r in diagnostic['checks']}
        assert set(byid)==set(glb)
        batches=Counter(row['batch']for row in group)
        sessionlogs[mode]=[]
        for name,count in batches.items():
            b=read(folder/(name+'.json'))
            assert b['mode']==mode and b['n']==count and b['app_sha256']==inputs['files']['app.js']
            assert b['nice']>=7 and b['cpu_limit']<=2 and b['offlineAfterLoad']
            assert b['external']==0 and not b['pageErrors'] and 'exception' not in b
            assert sorted(b['requests'])==['app.css','app.js','index.html']
            assert ('SwiftShader'in b['renderer'] if mode=='gpu' else b['renderer']=='CPU ray')
            sessionlogs[mode].append(name)
        for row in group:
            if row['issues']:issues.append([mode,row['id'],row['issues']])
        summary=metrics(group,byid)
        for metric in ('boundary','subtle','layered'):
            c=read(folder/f'{mode}-{metric}.json')
            row=next(r for r in group if r['id']==c['id'])
            for step in range(2):
                file=folder/'selected'/f'{mode}-{metric}-{step}.png'
                assert rhash(file.read_bytes())==row['frames'][step]['png_sha256']
        log[mode]=summary
        compared[mode]={r['id']:r for r in group}
    agree=Counter()
    for path in glb:
        a,b=[compared[m][path]for m in MODES]
        assert a['drag']==b['drag'] and a['degrees']==b['degrees']
        agree['matchingDrags']+=1
        for x,y in zip(a['frames'],b['frames']):
            assert x['projection']==y['projection'] and x['css']==y['css']
            agree['matchingCameras']+=1
            agree['matchingPicks']+=x['pick']['actual']==y['pick']['actual']
            agree['matchingPickPoints']+=x['pick']['point']==y['pick']['point']
    assert agree['matchingPicks']==agree['matchingPickPoints']==2*len(glb)
    common=['frames','n','fg','sphere','rod','guides','raw','far','wrongPicks','picked','throughTwoOrMore','throughFourOrMore',
            'differentFromCentre','gridMovedExpected','gridMovedActual','gridMovedVerified','controlStrict','controlMatches','archivedFrames']
    total={k:sum(log[m].get(k,0) for m in MODES)for k in common}
    result=dict(scene=inputs['scene'],app_sha256=inputs['files']['app.js'],models=len(glb),
                countByMode=log,total=total,crossMode=dict(agree),batches=sessionlogs,issues=issues,
                acceptance='pass' if not issues else 'review')
    supporting={}
    for fn,field,skip in [('colour-depth','colourDepth',{'evidence'}),('rod-taps','pairedOcclusion',{'records','excluded'}),
                          ('symbol-visibility','symbols',{'evidence'}),('axis-results','parallelRodCases',{'cases'})]:
        records=read(OUT/(fn+'.json'))
        supporting[field]={mode:{k:v for k,v in records[mode].items()if k not in skip}for mode in MODES}
    supporting['lineDepth']=read(OUT/'line-depth.json')['summary']
    supporting['surface']=read(OUT/'surface-results.json')['summary']
    supporting['contacts']={k:v for k,v in read(OUT/'shape-results.json').items()if k!='models'}
    supporting['edgeDiagnostics']={k:v for k,v in read(OUT/'raster.json').items()if k!='details'}
    supporting['subpixel']={k:v for k,v in read(OUT/'subpixel.json').items()if k!='details'}
    supporting['glSamples']={b:read(folder/(b+'.json'))['glSamples'] for b in sessionlogs['gpu']}
    if (OUT/'capture-compare.json').exists():
        related=read(OUT/'capture-compare.json')
        supporting['crossReleaseFrames']={m:related[m]['counts'] for m in MODES}
    result['supporting']=supporting
    write(OUT/'results.json',result)
    return result,compared

def commas(i):return format(i,',')
def gallery(result,data,example=False):
    # Display original framebuffer PNGs directly; no re-rendering or compositing.
    root=OUT/'full'
    ids={identifier(k):k for k in data['software']}
    named=[name for name in ('C60','C2H2','C2H4','C6H6','acrylonitrile','CH3CH2OH','H2O','dichloroetheneE','dichloroetheneZ',
             'halogenR','lacticS','lacticR','NaCl','CO2-dry','blackP','graphite','ice-Ih','quartz')
              if name in ids and all((root/'selected'/f'{m}-{name}-1.png').exists() for m in MODES)]
    def panel(mode,key,filename=None,note=None):
        row=data[mode][key];imgs=[]
        for step,fr in enumerate(row['frames']):
            i=fr['pick'];src=f'full/selected/{mode}-{filename or identifier(key)}-{step}.png'
            title='起始视角' if step==0 else '旋转后'
            caption=f"{title}　点取 #{i['actual']}　轮廓采样 {fr['n']:,} 点"
            if i['centre']!=i['expected']:
                caption+=f"　后方中心 #{i['centre']}"
            u=(i['point'][0]-fr['screen'][0])*100/fr['css'][0]
            v=(i['point'][1]-fr['screen'][1])*100/fr['css'][1]
            marker=f'<span class="tap" style="left:{u:.3f}%;top:{v:.3f}%" aria-hidden="true"></span>'
            imgs.append(f'<figure><a href="{src}"><img loading="lazy" src="{src}" alt="{html.escape(key)} {title}">{marker}</a><figcaption>{caption}</figcaption></figure>')
        projection='透视' if row['frames'][0]['projection']=='perspective' else '正交'
        name=html.escape(MODELS[key]['name'])
        label=f'<small>{html.escape(note)}</small>' if note else ''
        return f'<article><h3>{name} <code>{html.escape(identifier(key))}</code> {label}</h3><p>{projection} · 拖动 ({row["drag"][0]}, {row["drag"][1]}) px · 转角 {row["degrees"]:.2f}°</p><div class="pair">{"".join(imgs)}</div></article>'
    sections=[]
    for mode,title in [('software','软件射线'),('gpu','WebGL 2 · SwiftShader')]:
        content=[]
        if not example:
            for tag,text in [('boundary','原始边界差异比例最高'),('subtle','抽样轮廓变化最少'),('layered','点取射线穿过的球最多')]:
                if mode=='software' and tag=='boundary':continue
                c=read(root/f'{mode}-{tag}.json')
                content.append(panel(mode,c['id'],tag,text))
        content.extend(panel(mode,ids[name]) for name in named)
        if (OUT/'axis'/f'{mode}.json').exists():
            axis=read(OUT/'axis'/f'{mode}.json')
            content.append('<h2>多重键侧视检查</h2><p>根据三维分杆的间距方向，转到平行杆在屏幕上趋于重合的角度。列出的间距是两根最外侧杆的轴线在屏幕上的距离。</p>')
            for record in axis['cases']:
                cfg=record['config'];control=record['control'];frames=record['frames']
                name=html.escape(MODELS[cfg['path']]['name'])
                tag='双键' if cfg['n']==2 else '叁键'
                imgs=[]
                for index,fr in enumerate(frames):
                    role='起始视角' if index==0 else '沿分杆间距方向'
                    src='axis/'+fr['file']
                    gap=cfg['projectedGapAfter'] if index else cfg['projectedGapBefore']
                    imgs.append(f'<figure><a href="{src}"><img loading="lazy" src="{src}" alt="{name} {role}"></a><figcaption>{role}　间距 {gap:.3f} CSS px</figcaption></figure>')
                content.append(f'<article><h3>{name} · {tag}</h3><p>连接 #{cfg["bond"][0]} 和 #{cfg["bond"][1]}　符合刚体旋转的判别点 {control["rigidMatch"]} / {control["robust"]}</p><div class="pair">{"".join(imgs)}</div></article>')
            if axis.get('occlusion'):
                content.append('<h2>前景杆与后方原子</h2><p>每行都在同一张主画布上先后点击两处。开启「标出检查位置」可以对比点在前景杆和点在露出球面上的结果。</p>')
                shown=set()
                for test in axis['occlusion']:
                    key=test['id']
                    if key in shown:continue
                    shown.add(key)
                    name=html.escape(MODELS[key]['name']);images=[]
                    tar=test['geometry'];src='axis/'+test['file']
                    for side in ('covered','exposed'):
                        px,py=tar[side]
                        u=px*100/test['css'][0];v=py*100/test['css'][1]
                        marker=f'<span class="tap" style="left:{u:.3f}%;top:{v:.3f}%" aria-hidden="true"></span>'
                        cap=f'前景杆 #{tar["rod"]}　未选择原子' if side=='covered' else f'露出的球面　正确选择 #{tar["atom"]}'
                        images.append(f'<figure><a href="{src}"><img loading="lazy" src="{src}" alt="{name} {cap}">{marker}</a><figcaption>{cap}</figcaption></figure>')
                    content.append(f'<article><h3>{name} · 原子 #{tar["atom"]}</h3><div class="pair">{"".join(images)}</div></article>')
            pairings=[]
            for trial in axis['cases']+axis['occlusion']:
                test=trial.get('symbols')
                if not test:continue
                base=trial['frames'][1]['file'] if 'frames'in trial else trial['file']
                name=html.escape(MODELS[test['id']]['name'])
                label='旋转后' if test['step'] else '起始视角'
                layer='axis/'+test['file']
                tally=test['stats']
                caption=f"{name} · {label}　显示 {tally['visibleLabels']}　杆遮挡 {tally['byRod']}　球遮挡 {tally['bySphere']}"
                pairings.append(f'<figure><a href="{layer}"><img src="axis/{base}" loading="lazy" alt="{name} {label} 主画布"><img class="symbols" src="{layer}" loading="lazy" alt="{name} 符号层"></a><figcaption>{caption}</figcaption></figure>')
            if pairings:
                content.append('<h2>原子符号与遮挡</h2><p>下列画面按原位置重叠显示同一姿态的主画布与实际符号层。点击可单独打开透明的符号层。</p><div class="pair">'+''.join(pairings)+'</div>')
            if mode=='gpu' and axis.get('recaptured'):
                supplemental=read(OUT/'subpixel.json')
                crossings=[i for i in read(OUT/'line-depth.json')['details'] if i['overlap']]
                content.append('<h2>边缘复拍</h2><p>这些画面中有些采样点的中心射线与透明度二值判断不同，周围 3 × 3 像素也未跨过二值阈值。开启「标出检查位置」后，紫圈标出有关像素，蓝圈标出晶胞辅助线在同一子样本重叠的位置。可打开图片查看原始画布。</p>')
                for key,selection in axis['recaptured'].items():
                    name=html.escape(MODELS[key]['name'])
                    imgs=[]
                    for turn,fn in enumerate(selection['files']):
                        frame=data[mode][key]['frames'][turn]
                        w,h=frame['size'];src='axis/'+fn
                        label='旋转后' if turn else '起始视角'
                        notes=[];marks=[]
                        for e in supplemental['details']:
                            if (e['id'],e['step'])!=(key,turn):continue
                            x,y=e['pixel'];left=(x+.5)*100/w;top=(y+.5)*100/h
                            marks.append(f'<span class="tap edge" style="left:{left:.3f}%;top:{top:.3f}%" aria-hidden="true"></span>')
                            notes.append(f'({x}, {y}) α {e["alpha"]}')
                        for line in crossings:
                            if (line['id'],line['turn'])!=(key,turn):continue
                            x,y=line['pixel'];left=(x+.5)*100/w;top=(y+.5)*100/h
                            marks.append(f'<span class="tap crossing" style="left:{left:.3f}%;top:{top:.3f}%" aria-hidden="true"></span>')
                            notes.append(f'辅助线 ({x}, {y}) α {line["observed"]}，深度复算 {line["orderedAlpha"]:.2f}')
                        info='　'.join([label]+notes)
                        imgs.append(f'<figure><a href="{src}"><img loading="lazy" src="{src}" alt="{name} {label}">{"".join(marks)}</a><figcaption>{info}</figcaption></figure>')
                    note='两帧的透明度摘要均与主测试一致' if all(selection['sameAlpha']) else '透明度摘要有差异，详见记录'
                    content.append(f'<article><h3>{name} <code>{html.escape(identifier(key))}</code></h3><p>{note}</p><div class="pair">{"".join(imgs)}</div></article>')
        sections.append(f'<section id="{mode}"><h2>{title}</h2>{"".join(content)}</section>')
    htmltext="""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>三维旋转复核留样</title><style>
:root{color-scheme:light;--ink:#142d42;--muted:#52667a;--teal:#006558}
*{box-sizing:border-box}body{margin:0 auto;padding:32px 4vw 64px;max-width:1230px;background:#f8fafc;color:var(--ink);overflow-wrap:anywhere;font:16px/1.65 system-ui,sans-serif}
h1{font-size:clamp(26px,4vw,42px);line-height:1.28;margin:12px 0 16px}h2{margin:30px 0 4px}
h3{font-size:20px;line-height:1.4;margin:0 0 6px}code{font-size:14px;font-weight:500;color:var(--muted)}
p{margin:5px 0 12px;color:var(--muted)}article{padding:20px 0;border-top:1px solid #d3dfe8}
a{color:var(--teal)}.pair{display:grid;grid-template-columns:1fr 1fr;gap:12px}figure{margin:0}figure a{position:relative;display:block;border:1px solid #e0e9ee;background:white}
img{display:block;width:100%;height:auto}.symbols{position:absolute;inset:0;height:100%;pointer-events:none}.tap{display:none;position:absolute;transform:translate(-50%,-50%);width:14px;height:14px;border:3px solid #ef5b17;border-radius:50%;box-shadow:0 0 0 2px #fff,0 0 0 3px #16304299;pointer-events:none}
.tap.crossing{border-color:#005bd4}.tap.edge{border-color:#7b36a7;border-style:dashed}#clicks:checked~section .tap{display:block}
figcaption{color:var(--muted);font-size:14px;margin-top:5px}
input{position:absolute;opacity:0}label{display:inline-block;margin:4px 8px 0 0;padding:7px 15px;color:var(--teal);cursor:pointer;border-radius:4px;border:1px solid #86aba6}
input:focus-visible+label{outline:3px solid orange}input:checked+label{background:var(--teal);color:white}
#cpu:checked~#gpu,#webgl:checked~#software{display:none}small{font-size:14px;color:var(--teal);font-weight:500}
@media(max-width:640px){.pair{grid-template-columns:1fr} body{padding:18px}label{font-size:14px}}
</style></head><body>
<small>构建 228b2e9e54286732　·　本地离线抽检</small><h1>拖动前后的三维模型</h1>
<p>下列画面直接取自运行中的主画布。点击图片可打开原始 PNG。原子编号来自同一画面完成后实际点击所得的测量栏。WebGL 由软件模拟，样图只用于检查几何与遮挡。</p>
<p>选择「标出检查位置」可显示橙色点击位置、紫色边缘诊断点和蓝色辅助线交叠点。原始 PNG 不含这些标记。</p>
<p><a href="REPORT.md">阅读复核报告</a>　<a href="results.json">查看统计</a></p>
<input id="cpu" type="radio" name="renderer" checked><label for="cpu">软件射线</label>
<input id="webgl" type="radio" name="renderer"><label for="webgl">WebGL 2</label>
<input id="clicks" type="checkbox"><label for="clicks">标出检查位置</label>
"""+''.join(sections)+'</body></html>'
    (OUT/'gallery.html').write_text(htmltext)
    for src in re.findall('src="([^"]+)"',htmltext):assert (OUT/src).exists()
if __name__=='__main__':
    root=OUT/'full'
    if '--progress' in sys.argv:progress(root)
    else:
        result,paired=validate(root)
        gallery(result,paired)
        print(json.dumps(result['total'],ensure_ascii=False))
        assert not result['issues'],result['issues']
