"""Small, static supplemental evidence sheet. Source controls remain unmodified."""
from pathlib import Path
from page_assess import compare,sha,load
import html,shutil,json
head='''<!doctype html><html lang="zh-CN">
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; img-src 'self' file:; base-uri 'none'">
<title>教材页码可读性 · R48 独立补验</title>
<style>
*{box-sizing:border-box}body{font:17px/1.65 "Microsoft YaHei",sans-serif;margin:0;color:#172f42;background:#f5f8fb}
main{max-width:1240px;margin:0 auto;padding:24px}h1,h2{line-height:1.3}a{color:#056364;text-underline-offset:4px}
nav{display:flex;gap:12px;flex-wrap:wrap}nav a,.shots a,summary{display:inline-flex;align-items:center;min-height:44px;min-width:44px;cursor:pointer}
section{background:#fff;padding:16px 20px;border:1px solid #c9d5df;margin:14px 0;border-radius:14px;break-inside:avoid}
strong,.fail{color:#9e3c06}.pass{color:#00655a}.muted{font-size:.93rem;color:#43586b}
.shots{display:grid;grid-template-columns:repeat(auto-fit,minmax(184px,1fr));gap:8px}.shots a{border:1px solid #d2dfe5;border-radius:10px;flex-direction:column;justify-content:center;gap:8px;padding:6px}
img{max-width:100%}summary{font-weight:bold}.small{max-width:56em}
@media print {main{padding:0}section{margin:0 0 14px}nav{display:none}body{font-size:13px}}
</style>
<main><nav><a href="index.html">返回逐项核查</a><a href="README.md">复验结论</a><a href="REPLAY.md">复跑说明</a></nav>
<h1>PDF 页码框会裁去三位数的末位</h1>
<p class="small"><strong>R48 原版 · P2 显示问题</strong>　纸书第 108 页与 PDF 第 114 页的对应关系正确。部分视口下，“114”看起来像“11”。在两个浏览器的 1024 和 1366 宽视口中均能复现。该项是逐步点击教材时发现的新增问题，独立于原有 11,224 项。</p>
<h2>如何复现</h2>
<p>在“讲评”中打开 <code>#explore/x1-walk132</code>，点顶栏“必修一 · 第 108 页”。看纸书页、标题、PDF 链接及页码框。上一页到 113 后点下一页回到 114，再依次输入 14、99、100、152 并按回车，最后关掉原页回到讲评。预期三位数完整可见，左右翻页、输入及关闭正确。</p>
<h2>怎样读图</h2>
<p>每组先看“114”和“14”的末位 4。截图由浏览器直接保存，无框线标记。点图可打开原图。脚本对比输入框可滚动宽度和可用宽度，并统计深色数字笔画的宽高。不同数字下保持完全相同的右侧原生箭头不计作笔画。终判另核对原图，不能只凭宽度差。</p>
<p class="muted">Linux 无头浏览器，设备像素比 1，浏览器离线。Chromium 由测试路由直接返回本机发行文件，Firefox 从 file 协议打开。没有在 Windows 或希沃设备上实测。</p>
'''
def build(src,dest,trial=False):
    summary={}
    out=[head]
    for folder,name,condition in [('page-control','pages-summary','首次检查'),('page-gpuoff','pages-gpuoff','Chromium 关闭加速后补测')]:
        source=src/folder
        if trial and not (src/'control'/(name+'.json')).exists():continue
        result=compare(source,src/'page_number.py')
        assert result==load(src/'control'/(name+'.json')),name
        assert result['stamp']['build']=='228b2e9e54286732'
        path=dest/folder
        path.mkdir()
        for f in ['pages.json',*result['files']]:
            shutil.copyfile(source/f,path/f)
        groups={};checks=0
        out.append(f'<h2>{condition}</h2><nav><a href="{folder}/pages.json">原始数据及文件校验值</a></nav>')
        d=load(source/'pages.json')
        for s,x in sorted(zip(d['sessions'],result['cases']),key=lambda z:(z[0]['engine'],z[0]['size'][0])):
            engine='Firefox' if s['engine']=='firefox'else'Chromium'
            ident=x['id'];size='×'.join(str(n)for n in s['size'])
            verdict=x['conclusion'];comment=''
            if verdict=='需查原图' and ident=='firefox-1920' and folder=='page-control':
                verdict='失败'
                comment='人工核图可辨 114，100 末位 0 和 152 末位 2 右缘有轻微裁切。'
            elif verdict=='未完成':
                comment='已打开纸书 108，整屏图显示 114 完整。首次保存单控件截图时等待稳定超时，余下动作未测。此次不计通过。'
            elif verdict=='失败':
                comment='三位数末位裁切，14 和 99 可辨。'
            elif verdict=='通过':
                comment='数字完整可辨。'
            assert verdict in ('通过','失败','未完成')
            ok='pass' if verdict=='通过' else 'fail'
            groups[ident]=dict(verdict=verdict,reason=comment)
            out.append(f'<section><h2>{engine} {s["version"]}　{size}　<span class="{ok}">{verdict}</span></h2><p>{comment}</p>')
            if verdict!='未完成':
                checks+=len(s['numbers'])
                def glyph(n):
                    g=x['numbers'][n]['glyph']
                    return f"{g['width']}×{g['height']}" if g else '无'
                out.append(f'<p class="muted">显示 114 时，输入框外宽 {x["cssWidth"]:.1f} CSS px，可用宽 {x["client"]}，可滚动宽 {x["scroll"]}。末位 4 的深色笔画占 {glyph("114")} 像素，显示 14 时为 {glyph("14")} 像素。页号、原图加载、跳页链接和返回均正确。</p>')
                out.append('<div class="shots">')
                for k in ('114','14','100','152'):
                    f=folder+'/'+x['numbers'][k]['file']
                    out.append(f'<a href="{f}"><img src="{f}" alt="输入框截图，预期为 {k}"><span>应显示 {k}</span></a>')
                out.append('</div><nav>')
                for k,label in [('113','上一页 113'),('114b','返回 114'),('99','两位数 99')]:
                    f=folder+'/'+x['numbers'][k]['file']
                    out.append(f'<a href="{f}">{label}</a>')
                out.append('</nav>')
            out.append('<nav>')
            for k,pic in s['screens'].items():
                text='整屏图' if k!='rail' else '右侧控制区'
                out.append(f'<a href="{folder}/{pic["file"]}">{text}</a>')
            out.append('</nav></section>')
        summary[folder]=dict(cases=groups,checks=checks,index=name+'.json',shots=len(result['files']),source=result['source'])
    out.append('<footer>版本 228b2e9e54286732 · 真实设备及教室后排可读性均待核实。</footer></main></html>')
    (dest/'pages.html').write_text('\n'.join(out))
    return summary
