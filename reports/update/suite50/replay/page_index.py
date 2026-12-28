"""Copy verified page-number evidence, retaining failed and repeated observations."""
from pathlib import Path
import shutil,os,html,json
from page_assess import compare,load,sha
def build(src,dest,trial=False):
    observations={};cards=[]
    for t in sorted(src.glob('page-*')):
        if not t.is_dir() or not (t/'pages.json').exists():continue
        role=t.name
        if role not in ('page-control','page-gpuoff','page-retest'):continue
        name={'page-control':'r50-page.json','page-gpuoff':'r50-page-noaccel.json','page-retest':'r50-page-retry.json'}[role]
        if not (src/'control'/name).is_file():
            if trial:continue
            raise AssertionError('待补充页码核对结果 '+name)
        q=load(src/'control'/name)
        assert q==compare(t,src/'page_number.py')
        assert q['stamp']==load(src/'control/fixture.json')['version']
        f=dest/role;f.mkdir()
        for k in ['pages.json',*q['files']]:
            try:os.link(t/k,f/k)
            except OSError:shutil.copy2(t/k,f/k)
        obs=dict(index=name,shots=len(q['files']),source=q['source'],cases={},checks=0)
        for c in q['cases']:
            k=c['id'];row=c.get('numbers',{});status=c['conclusion'];obs['checks']+=len(row)
            obs['cases'][k]={'verdict':status}
            pics=''.join('<a href="'+role+'/'+v['file']+'"><img src="'+role+'/'+v['file']+'" alt="页码 '+x+'"></a>'for x,v in row.items())
            cards.append('<article><h2>'+role+' / '+k+' · '+status+'</h2><p>宽度 '+str(c.get('cssWidth','待核对'))+' CSS px，末位字形与 14 的末位宽、高、墨迹比值 '+html.escape(str(c.get('inkRatios114vs14','无')))+'。</p><div>'+pics+'</div></article>')
        observations[role]=obs
    if not trial:assert observations
    if observations:
        (dest/'pages.html').write_text("""<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>教材页码框</title>
<style>body{max-width:56em;margin:auto;padding:1em;color:#173444;background:#f7fbfc;font:17px/1.65 system-ui}article{padding:.65em;margin-bottom:1em;background:white;border-bottom:1px solid #c2d7d5}a{color:#006a69;margin-right:1em}h2{font-size:1em}img{max-width:100%;vertical-align:middle}h1{font-size:1.6em}</style><nav><a href="index.html">主报告</a><a href="README.md">结论和范围</a></nav><h1>教材三位页码的触控与显示</h1>
<p>P2。打开 explore/x1-walk132 的原题，进入纸书第 108 页，对应 PDF 第 114 页。检查前后翻页、输入、原图、PDF 链接及退出。依次对照 114、113、114、14、99、100、152。逐次检查是否出现输入框溢出和末位缺失。此处为 Linux 浏览器模拟。</p>""" +''.join(cards)+'</html>')
    return observations
