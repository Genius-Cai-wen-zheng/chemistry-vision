"""Rebuild the media evidence inventory entirely from serialized R50 observations."""
from pathlib import Path
from collections import defaultdict,Counter
import csv,json,gzip,io,hashlib,html,argparse
def digest(b):return hashlib.sha256(b).hexdigest()
def csvfile(header,rows):
    t=io.StringIO();w=csv.writer(t);w.writerow(header);w.writerows(rows);return t.getvalue().encode('utf-8-sig')
def build(get,fetch):
    doc=get('raw/media.json');extra=get('control/media-extra.json');run=get('control/fixture.json')
    d=gzip.decompress(fetch('control/distribution.json.gz'))
    assert digest(d)==run['distribution']==extra['manifest']
    assert doc['versionAtStart']==doc['versionAtFinish']==extra['version']==run['version']
    assert 'videoReuse'not in doc and 'reuse-decoded'not in doc['command'] and 'no-decode'not in doc['command']
    assert doc['scope'].endswith('完整解码 MP4，亮度及动态性按每秒两帧抽样。')
    manifest=json.loads(d)['files']
    asserts=Counter();files=defaultdict(list);values={};seq=0
    def include(owner,n,x):
        assert 'decodedIn'not in x and 'fromReport'not in x
        assert n in manifest and x['sha256']==manifest[n]
        assert values.setdefault(n,x)==x
        files[n].append(owner)
    for r in doc['cases']:
        data=r['actual'];cid=r['id'].removeprefix('media/')
        assert r['severity']=='P0' and r['conclusion']=='通过' and 'error'not in data
        for n,x in data['media'].items():include(cid,'data/media/'+n,x)
        for step in data['frames']:
            seq+=1;path=step['preview'];k=cid+' @'+str(step['seq'])
            include(k,path,step['thumbnail'])
            if 'svg'in step:include(k,path.removesuffix('.webp')+'.svg',step['svg'])
    raw={k for k in manifest if k.startswith('data/media/')}
    assert set(files)==raw and not doc['inventory']['unreferenced']
    assert len(files)==doc['inventory']['referenced'] and seq==doc['inventory']['frames']
    assert Counter(Path(k).suffix for k in raw)==doc['inventory']['byType']
    assert len(doc['cases'])==1369 and doc['counts']=={'通过':1369}
    table=[];streams=[]
    def video(n,x,owner,source):
        assert x['codec_name']=='h264'and x['pix_fmt']=='yuv420p'and x['codec_type']=='video'
        assert int(x['nb_frames'])>5 and x['samples']>=x['distinct']>=2 and x['minLight']>9 and x['minRange']>12
        assert x['width']>=600 and x['height']>=360 and float(x['duration'])>0
        streams.append([n,owner,x['width'],x['height'],x['r_frame_rate'],x['duration'],x['nb_frames'],x['samples'],x['distinct'],x['minLight'],x['minRange'],x['sha256'],source])
    for k in sorted(files):
        kind=Path(k).suffix;x=values[k];owners=' | '.join(files[k])
        if kind=='.mp4':video(k,x,owners,'raw/media.json')
        elif kind=='.svg':assert x['viewBox']
        elif kind=='.webp':assert min(x['size'])>=12
        elif kind in ('.json','.glb'):assert x['size']>50
        what={'.mp4':'完整解码，2 帧/秒取样','.webp':'像素解码与空白检查','.svg':'XML 结构与外部载入检查','.json':'解析步骤和 SQL 对照','.glb':'文件存在性与摘要'}[kind]
        table.append(['清单',k,owners,kind,what,'通过',x['sha256'],'raw/media.json'])
    allvideos=streams.copy();supp=extra['files']
    assert not extra['errors'] and Counter(x['role']for x in supp)==extra['counts']
    assert len(supp)==len(set(x['id']for x in supp))
    outside={k for k in manifest if k.endswith('.webp')and k not in raw}
    observed=set();sid=set();near=set(extra['flat'])
    original=get('control/flat-page.json')
    assert near=={'pages/4/142.js'} and original['manifest']==run['distribution'] and original['sha256']==manifest[original['file']]
    assert original['conclusion']=='通过'and original['pages'][1]['pdfRGB']==[255,255]and original['pages'][1]['webPRGB']==[[255,255]]*3
    assert all(original['pages'][i]['pdfRGB'][1]-original['pages'][i]['pdfRGB'][0]>180 for i in (0,2))
    for x in supp:
        k=x['id'];tag=x['role'];typ=Path(k).suffix;ref=x.get('references',[])
        assert x['ok']
        if tag in ('cover','preview'):
            assert k in outside and x['sha256']==manifest[k]
            observed.add(k)
        if tag=='page-payload':
            assert k in manifest and manifest[k]==x['wrapper']
            sid.add(k);typ='.webp'
        if tag in ('ppt-glb','bundle-glb'):
            assert ref and x['meshes']>0 and x['nodes']>0 and all(manifest[p]==x['sha256']for p in ref)
        if tag=='bundle-mp4':video(k,x,'lab/mol/CH4','control/media-extra.json')
        if tag in ('cover','preview','page-payload','ppt-png'):
            assert min(x['size'])>0
        what={'cover':'封面像素解码','preview':'预览像素解码','page-payload':'页图脚本拆出后逐件解码','bundle-mp4':'完整解码并比对甲烷原件',
                'ppt-glb':'GLB 头、块、场景与原件比对','bundle-glb':'GLB 头、块、场景与原件比对','ppt-png':'PPTX 图片像素解码','ppt-svg':'PPTX 矢量图 XML 解析'}[tag]
        if k in near:assert x['sha256']==original['pages'][1]['webP']
        table.append([tag,k,' | '.join(ref),typ,what,'通过，源 PDF 同为留白'if k in near else'通过',x['sha256'],'control/media-extra.json'])
    assert outside==observed and len(sid)==778
    assert {k for k in manifest if k.endswith('.mp4')}=={x[0]for x in allvideos}
    assert all(extra['packages'][k]['sha256']==h for k,h in run['standalone'].items() if k in extra['packages'])
    assert extra['packages']['examples/powerpoint.zip']['sha256']==manifest['examples/powerpoint.zip']==run['standalone']['Polarity-PowerPoint.zip']
    lesson=next(q['actual']for q in get('raw/lesson-files.json')['cases']if q['id']=='examples/甲烷旋转.mp4')
    assert all(x[11]==lesson['sha256']==lesson['reference']for x in streams[len(allvideos):])
    known=next(x for x in allvideos if x[1]=='lab/mol/CH4')
    assert known[11]==lesson['sha256']and known[7]==lesson['samples']
    result=dict(version=run['version'],distribution=run['distribution'],gallery=doc['inventory'],galleryFiles=len(raw),galleryAssets=len(doc['cases']),
        sources={k:digest(fetch(k))for k in ('raw/media.json','raw/lesson-files.json','control/media-extra.json','control/distribution.json.gz')},
        videoFiles=len(allvideos),metadataFrames=sum(int(x[6])for x in allvideos),durationS=round(sum(float(x[5])for x in allvideos),3),
        samples=sum(x[7]for x in allvideos),fewestDistinct=min(x[8]for x in allvideos),minLight=min(x[9]for x in allvideos),
        minRange=min(x[10]for x in allvideos),resolution=dict(Counter(str(x[2])+'×'+str(x[3])for x in allvideos)),
        sidecarRechecks=len(streams)-len(allvideos),extra=extra['counts'],extraFiles=len(supp),flat=sorted(near),flatPageSource=digest(fetch('control/flat-page.json')),
        uniqueUnpackedWebP=len(outside)+doc['inventory']['byType']['.webp'],
        pageImages=len(sid),reuse=False)
    tb=csvfile(['范围','真实路径或包内路径','素材或关联文件','类型','实际检查','结论','SHA-256','raw.zip 中的原始记录'],table)
    mv=csvfile(['路径','素材','宽','高','帧率','时长(秒)','封装声明帧数','2fps 样本数','不同样本数','最低平均亮度','最小灰度极差','SHA-256','raw.zip 原始文件'],streams)
    result.update(mediaRows=len(table),streamRows=len(streams),mediaSHA=digest(tb),streamsSHA=digest(mv))
    return result,tb,mv
def web(q):
    by=q['gallery']['byType'];extra=q['extra']
    rows=[
        ('课程短片',q['videoFiles'],'H.264、yuv420p、单视频轨。完整输入解码，FFmpeg 遇错退出。'),
        ('图片',by['.webp'],'WebP 逐个加载像素，检查透明度、尺寸和颜色范围。'),
        ('矢量图',by['.svg'],'XML、viewBox 和外部载入约束。'),
        ('步骤数据',by['.json'],f"解析 {q['gallery']['frames']:,} 个状态并与 SQLite 对照。"),
        ('三维文件',by['.glb'],'登记 GLB 及摘要。在下方两个打包副本中读取 glTF 头、缓冲区及场景。'),
        ('课程预览和封面',extra['preview']+extra['cover'],'解码 4,874 张预览和 5 张封面。'),
        ('教材页脚本',extra['page-payload'],'拆出内嵌 WebP，核对 SHA-256，逐页加载像素。'),
        ('甲烷视频副本',extra['bundle-mp4'],'各自从 ZIP 取出并完整解码，与课程库甲烷原件比对。'),
        ('随堂包及三维库内 GLB',extra['bundle-glb'],'两个包各 438 份，核对原件集合、块长度和缓冲区边界。'),
        ('课件中的媒体',extra['ppt-png']+extra['ppt-svg']+extra['ppt-glb'],'独立 PPTX 与三个 ZIP 内 PPTX 逐件核对。每份解码 12 张 PNG，解析 3 张 SVG，复核 7 个 GLB。')]
    tr=''.join(f'<tr><th>{k}</th><td>{n:,}</td><td>{note}</td></tr>'for k,n,note in rows)
    warning='<p>第 4 册 PDF 第 142 页为全白图。已将原件第 141–143 页按 100 dpi 单独渲染，确认原第 142 页也全部为白色，相邻两页均有图文。见 <code>control/flat-page.json</code>。</p>' 
    return f"""<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>媒体逐件复核</title>
<style>body{{max-width:56em;margin:2em auto;padding:0 1em;color:#173444;background:#f7fbfc;font:17px/1.65 system-ui}}a{{color:#006a69;padding:.45em 0;margin-right:1.2em;display:inline-block}}table{{width:100%;text-align:left;border-collapse:collapse;background:white}}th,td{{padding:.65em;vertical-align:top;border-bottom:1px solid #d8e6e6}}th{{min-width:6em}}code{{overflow-wrap:anywhere}}h1{{font-size:1.7em}}nav{{border-bottom:1px solid #b6cfce}}</style>
<nav><a href="index.html">全部核查</a><a href="media.csv">逐件记录</a><a href="streams.csv">视频数据</a><a href="media.json">汇总 JSON</a><a href="raw.zip">原始证据</a></nav>
<h1>媒体逐件复核</h1><p>构建 <code>{q['version']['build']}</code>。本轮独立读取 {q['galleryAssets']:,} 个课程条目引用的 {q['galleryFiles']:,} 个文件。视频和图片全部重新解码。附加解包检查按实际读取副本计数，含相同内容，单独列出。</p>
<table><thead><tr><th>范围</th><th>件数</th><th>实际检查</th></tr></thead><tbody>{tr}</tbody></table>
<h2>视频观察范围</h2><p>课堂库视频总长 {q['durationS']:,} 秒，封装元数据合计 {q['metadataFrames']:,} 帧。每秒取 2 帧并缩至 96 × 54 灰度，共取得 {q['samples']:,} 个样本。单片不同样本数最少 {q['fewestDistinct']} 个。全体样本最低平均亮度 {q['minLight']}，最小灰度极差 {q['minRange']}。原始记录见 <code>raw/media.json</code> 和 <code>control/media-extra.json</code>。</p>{warning}
<h2>未覆盖范围</h2><p>解码结果只说明这些字节在 Linux 的上列解码器中可读。抽样可能漏掉短暂黑帧。未逐帧人工核对教学含义，未逐张检查印刷清晰度。SVG 结构核验无法证明所有软件的实际排版。此处未穷举 HTML、PDF 或文档中的全部内嵌媒体。真实希沃播放、触控、显卡、PowerPoint、WPS 及教室后排辨识度均待验证。</p>
<p>清单 <code>{q['distribution']}</code></p></html>""".encode()
def publish(root,folder):
    fetch=lambda n:(root/n).read_bytes()
    get=lambda n:json.loads(fetch(n))
    q,tb,mv=build(get,fetch)
    for n,b in [('media.csv',tb),('streams.csv',mv),('media.json',json.dumps(q,ensure_ascii=False,indent=1).encode()+b'\n'),('media.html',web(q))]:
        with (folder/n).open('xb')as f:f.write(b)
    return q
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--root',required=True,type=Path);a.add_argument('--out',required=True,type=Path);o=a.parse_args();o.out.mkdir(exist_ok=True)
    print(json.dumps(publish(o.root,o.out),ensure_ascii=False))
