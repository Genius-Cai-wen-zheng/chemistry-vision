"""A local comparison sheet. Every thumbnail is an unmodified browser capture."""
from pathlib import Path
import argparse,collections,csv,gzip,html,io,json
from page_assess import compare
from pack_capture import sha,sha_bytes,read,dumps,NEW,OLD
from comparisons import write
htmlhead="""<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>原书读数 · 114 页前后对照</title><style>
body{font:17px/1.6 "Microsoft YaHei",sans-serif;color:#183445;background:#edf4f7;max-width:1120px;margin:auto;padding:1.6rem}
nav,article{background:white;padding:1.2rem;margin-bottom:1.4rem;border:1px solid #d6e2e7;border-radius:8px}h1,h2{line-height:1.35}h1{font-size:1.9rem;margin:.6rem 0}h2{font-size:1.35rem;margin-top:0}
p{max-width:55em}a{color:#005879}div{overflow-x:auto}table{border-collapse:collapse;min-width:100%;text-align:center;white-space:nowrap;font-size:16px}
th,td{border-bottom:1px solid #d3dfe5;padding:.7rem .45rem}th:first-child,td:first-child{text-align:left}img{display:block;margin:auto;max-width:360px}
small{font-size:15px;color:#345c69}strong{color:#003f57}img:hover{outline:2px solid #17818c}a:focus-visible{outline:3px solid #0b6870}
@media (max-width:640px){body{padding:.5rem}nav,article{padding:.75rem}}@media print{article{break-inside:avoid}img{max-width:100px}}
</style><body><nav><a href="README.md">复核说明</a> · <a href="controls.csv">数值表</a> · <a href="../suite48/pages.html">R48 首次记录</a>
<h1>原书读数 · PDF 114 页</h1><p>从“讲评 · 白色沉淀能否证明氧化”打开必修一纸书第 108 页。点前一页，再点后一页，随后键入 14、99、100、152 并按回车。编号 114b 是返回 114 后的第二次读取。每一项都核对页码、链接、图像加载与按钮中心命中状态。点击原始截屏可单独查看。</p>
<p>比较同一输入框中 114 和 14 的“4”。“墨迹宽高”是按亮度阈值识别的末位宽与高，单位为截图像素。排除不同数字中始终相同的原生控件标记，识别异常时请直接看图。CSS 溢出列显示可滚动内容宽减去可见区宽。所有读数限于 Linux 浏览器模拟，页面缩放为 100%，设备像素比为 1，未验证希沃真机。</p></nav>"""
def compare_all(root,prior):
    def path_ver(where,label):
        ref=gzip.decompress((root/'assembly'/(label+'.json.gz')).read_bytes());assert sha_bytes(ref)==(NEW if label=='after'else OLD)
        return json.loads(ref)['files']
    manifests=[path_ver(prior,'before'),path_ver(root,'after')]
    scripts=root/'page_number.py'
    rows=[];stats=[];body=[htmlhead];count=collections.Counter()
    groups=[('page-control','pages-summary.json','常规浏览器'),('page-gpuoff','pages-gpuoff.json','另行禁用 GPU')]
    for folder,file,kind in groups:
        raw=[read(where/folder/'pages.json')for where in [prior,root]]
        checked=[compare(where/folder,scripts,False)for where in [prior,root]]
        assert checked[1]==read(root/file)
        assert checked[1]['stamp']==read(root/'assembly/result.json')['stamp']
        for check,manifest in zip(checked,manifests):
            assert all(manifest[k]==val for k,val in check['input'].items())
        for j,s in enumerate(raw[1]['sessions']):
            w,h=s['size'];tag=s['engine']+'-'+str(w)
            assert raw[0]['sessions'][j]['size']==s['size'] and raw[0]['sessions'][j]['engine']==s['engine']
            body.append(f'<article><h2>{s["engine"].title()} · {w} × {h} · {kind}</h2><div><table><thead><tr><th>记录</th>')
            sequence=['114','113','114b','14','99','100','152']
            body.extend('<th>'+n+'</th>'for n in sequence);body.append('</tr></thead><tbody>')
            for ix,version in enumerate(['R48','R49']):
                entry=raw[ix]['sessions'][j];proof=checked[ix]['cases'][j]
                assert entry['version']==s['version']and proof['id']==tag
                verdict=proof['conclusion'];count[version+' '+verdict]+=1
                folderRef=('../suite48/' if ix==0 else '')+folder+'/'
                screens=entry['screens']
                links=' '.join('<a href="'+folderRef+a['file']+'">'+n+'</a>'for n,a in screens.items())
                if verdict=='未完成':
                    body.append(f'<tr><td>{version}</td><td colspan="7">取图未完成 · {links}</td></tr>')
                    stats.append(dict(version=version,group=folder,engine=tag,outcome=verdict,problem=proof.get('cause')))
                    continue
                target=min(min(dim[1:3])for value in entry['numbers'].values()for dim in value['targets'])
                stats.append(dict(version=version,group=folder,engine=tag,outcome=verdict,minTarget=target,
                                  widths=[proof['client'],proof['scroll']],ratio=proof['inkRatios114vs14'],overflow=proof['overflow']))
                body.append(f'<tr><td><strong>{version}</strong><br>{verdict} · {links}</td>')
                for n in sequence:
                    val=entry['numbers'][n];state=proof['numbers'][n];mark=state['glyph'];p=folderRef+state['file']
                    assert state['file']==val['file']
                    ink=f'{mark["width"]} × {mark["height"]}'if mark else '未分离'
                    rows.append({'版本':version,'浏览器':entry['engine'],'版本号':entry['version'],'视口宽':w,'视口高':h,'组别':kind,
                                   '序列':n,'PDF 页':val['value'],'CSS 可见宽':val['client'],'CSS 内容宽':val['scroll'],
                                   'CSS 溢出':state['overflow'],'末位墨迹宽高':ink,'最小按钮或输入框边长':target,
                                   '控件居中命中':'是','PDF 链接':val['href'],'旁证':p,'SHA-256':val['sha256']})
                    body.append(f'<td><a href="{p}"><img alt="{version} {n}" src="{p}"></a><small>{ink}<br>溢出 {state["overflow"]}</small></td>')
                body.append('</tr>')
            body.append('</tbody></table></div><p><small>浏览器 '+s['version']+'。同版次在同尺寸下复验。</small></p></article>')
    body.append('</body></html>')
    return rows,dict(summary=dict(count),evidence=stats),''.join(body)
if __name__=='__main__':
    a=argparse.ArgumentParser()
    for k in ('root','prior','out'):a.add_argument('--'+k,type=Path,required=True)
    o=a.parse_args();rows,stats,body=compare_all(o.root,o.prior)
    write(rows,o.out/'controls.csv');dumps(o.out/'controls.json',stats)
    with (o.out/'controls.html').open('x')as f:f.write(body)
    print('Number states',len(rows),stats['summary'])
