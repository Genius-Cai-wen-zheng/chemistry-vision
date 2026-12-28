"""Independent, standard-library recomputation of the recorded model-view geometry.
This module never operates the application. angle.py is responsible for touch capture.
"""
import hashlib,io,json,csv,html,math,itertools,collections,re
from pathlib import Path
from camera_assess import build as disposition, export as disposition_csv, note as disposition_note
def digest(b):return hashlib.sha256(b).hexdigest()
def angle(w,idx):
    a,b,c=[w[i]for i in idx]
    x=[i-j for i,j in zip(a,b)];y=[i-j for i,j in zip(c,b)]
    cross=[x[i]*y[j]-x[j]*y[i]for i,j in ((1,2),(2,0),(0,1))]
    return math.degrees(math.atan2(math.hypot(*cross),sum(i*j for i,j in zip(x,y))))
def letters(f):
    return f.removeprefix('supplement/').removesuffix('.json')
def inspect(c):
    d=c['actual']
    if 'indices'not in d or 'worldAngleDeg'not in d:return None
    t=d['indices'];w=d['worldA']
    calc=angle(w,t)
    assert abs(d['worldAngleDeg']-calc)<1e-5
    info=dict(degrees=round(calc,6),distancePm=round(100*math.dist(w[t[0]],w[t[1]]),6))
    assert abs(d['distancePm']-info['distancePm'])<1e-5
    if c['conclusion']!='通过':return info
    for key in ('selected','front','side','back'):
        v=d[key]
        assert f'空间角 {calc:.1f}°'in v['text']
        if 'objects'not in v:continue
        f=v['objects'][d['actor']]
        raw=f['modelViewF32'];centers=[[m[k][3]for k in range(3)]for m in raw]
        assert centers==f['xyz']and len(centers)==len(w)
        errors=[abs(math.dist(w[i],w[j])-math.dist(centers[i],centers[j]))for i,j in itertools.combinations(range(len(w)),2)]
        assert max(errors)<2e-5 and abs(angle(centers,t)-calc)<.001
        info['largestPairwiseErrorA']=max(info.get('largestPairwiseErrorA',0),max(errors))
        if key in ('front','side'):assert f['orthographic']and f['P'][3][3]==1
        if key=='front':
            zs=[centers[j][2]for j in t]
            info['depthSpreadA']=max(zs)-min(zs);assert info['depthSpreadA']<2e-5
        if key=='side':
            a,b,j=[centers[u][:2]for u in t]
            info['endpointTransverseGapA']=math.dist(a,j);assert math.dist(a,j)<2e-5
            if calc>179.99:assert math.dist(a,b)<2e-5
        if key=='back':
            p=d['selected']['objects'][d['actor']]
            assert max(abs(a-b)for ma,mb in zip(p['modelViewF32'],raw)for ra,rb in zip(ma,mb)for a,b in zip(ra,rb))<2e-5
            assert max(abs(a-b)for ra,rb in zip(p['P'],f['P'])for a,b in zip(ra,rb))<2e-5
    return info
def generate(get,fetch,images,paths,stamp,script_ids):
    specs=[];levels=collections.defaultdict(collections.Counter);caseIds=set()
    stats={};fail=[];screens={};steps=0;two=0;angles=[];sources={};raw={}
    for source in paths:
        doc=get(source);ref=letters(source)
        assert doc['versionAtStart']==doc['versionAtFinish']==stamp and doc['scriptSHA']in script_ids
        assert doc['counts']==collections.Counter(r['conclusion']for r in doc['cases'])
        if 'seedFile'in doc:assert doc['seedFile']==digest(fetch('supplement/'+doc['seed']+'.json'))
        if 'network'in doc:assert all(not doc['network'].get(k)for k in ('external','failed','pageErrors'))
        if 'external'in doc:assert not doc['external']and not doc['errors']
        stats[ref]=doc['counts'];sources[ref]=digest(fetch(source));raw[ref]=doc
        for n,c in enumerate(doc['cases'],1):
            d=c['actual'];k=c['id'];lv=c['severity'];out=c['conclusion']
            assert (ref,k)not in caseIds;caseIds.add((ref,k))
            levels[lv][out]+=1
            shots={}
            for op in ('','selected','front','side','back'):
                a=d.get(op,{})if op else d
                if m:=a.get('screenshot'):
                    key='supplement/'+m;shots[op or 'capture']=images[key]
                    screens[key]=images[key]
            if k.startswith('two-') and '/'not in k and out=='通过':
                assert len(d['worldA'])==2 and abs(d['distancePm']-math.dist(*d['worldA'])*100)<1e-5;two+=1
            geom=inspect(c)
            if geom:
                angles.append(dict(group=ref,id=k,**geom))
                if out=='通过':steps+=1
            if out!='通过':fail.append([ref,k,lv,d.get('failure','')])
            descr=d.get('failure','')or d.get('selected',{}).get('text','')or d.get('text','')or d.get('afterDrag','')or d.get('visual','')or d.get('file','')
            if not descr and 'buttons'in d:
                descr='、'.join(str(round(v['w'],1))+'×'+str(round(v['h'],1))for v in d['buttons'])
            specs.append([ref,k,lv,out,c['steps'],c['expected'],descr,geom['degrees']if geom else'',source,n,' | '.join(p['file']for p in shots.values())])
    s=io.StringIO();w=csv.writer(s);w.writerow(['观测批次','实测编号','级别','结论','复现步骤','预期','实际摘要','世界坐标复算角°','raw.zip 记录','序号','截图']);w.writerows(specs)
    sheet=s.getvalue().encode('utf-8-sig')
    report=dict(version=stamp,reports=paths,sourceSHA=sources,levels=levels,counts=stats,failures=fail,rows=len(specs),
            completeViewSequences=steps,completeDiatomicTouches=two,measurements=angles,shots=screens,csvSHA=digest(sheet),classification=disposition(raw))
    return report,sheet
def render(report,sheet):
    def esc(s):return html.escape(str(s),quote=True)
    table=[];roles={(r['group'],r['id']):r for r in report['classification']['rows']}
    for seq,x in enumerate(list(csv.reader(io.StringIO(sheet.decode('utf-8-sig'))))[1:],1):
        group,k,lv,out,steps,want,desc,deg,source,n,shots=x
        links=[]
        for i,p in enumerate(shots.split(' | ')if shots else [],1):
            links.append(f'<a href="{esc(p)}">图 {i}</a>')
        kind=roles[group,k]['role'];remark=roles[group,k]['explanation']
        cls='auxiliary' if kind!='本轮实测' else 'ok'if out=='通过'else'issue'
        table.append(f'<tr class="{cls}"><td>{esc(group)}<br><strong>{esc(k)}</strong></td><td>{lv}<br>{out}<br><small>{kind}</small></td><td>{esc(desc)}<details><summary>复现与预期</summary>{esc(steps)}<p>{esc(want)}</p><p>{esc(remark)}</p><small>{esc(source)} 第 {n} 项</small></details></td><td>{" ".join(links)}</td></tr>')
    count=report['completeDiatomicTouches'];bad=len(report['failures'])
    return f"""<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>选点与观察方向</title>
<style>body{{max-width:65em;margin:2em auto;padding:0 1.1em;color:#173444;background:#f7fbfc;font:16px/1.65 system-ui}}a{{color:#006a69;display:inline-block;padding:.55em 1em .55em 0}}table{{width:100%;text-align:left;border-collapse:collapse;background:white}}th,td{{padding:.6em;vertical-align:top;border-bottom:1px solid #d8e6e6;overflow-wrap:anywhere}}td:first-child{{width:19%}}td:nth-child(2){{width:4em}}td:last-child{{width:14%}}details{{font-size:.92em}}.issue{{background:#fff2df}}.auxiliary{{color:#52677a;background:#edf1f5}}summary{{color:#006a69;padding:.5em 0;cursor:pointer}}h1{{font-size:1.7em}}nav{{border-bottom:1px solid #b6cfce}}</style>
<nav><a href="index.html">主报告</a><a href="camera.csv">逐项记录</a><a href="focus.csv">少量粒子的读数及提示</a><a href="observations.csv">初测和复测对照</a><a href="camera.json">坐标复算</a><a href="README.md">判读与边界</a></nav>
<h1>点测和观察方向</h1>
<p>构建 {report['version']['build']}。{esc(disposition_note(report['classification']))} 附加项目与原 11,224 项分列。</p>
<p>角度由世界坐标复算。WebGL 序列还直接记录绘制提交的模型视图与投影矩阵，检验球心间距和视角切换。软件三维和 Firefox 用触点、可见读数、绘制像素和浏览器事件核验操作，未实测希沃面板。完整步骤见每行的复现说明。照片和录屏需由现场教师另行补交。</p>
<table><thead><tr><th>批次和编号</th><th>原判定</th><th>观测</th><th>原图</th></tr></thead><tbody>{''.join(table)}</tbody></table></html>""".encode()
def publish(root,dest,images,stamp):
    fetch=lambda k:(root/k).read_bytes();get=lambda k:json.loads(fetch(k))
    paths=sorted(f.relative_to(root).as_posix()for f in (root/'supplement').glob('angles-*.json')if not f.name.endswith('-progress.json'))
    ids=[digest(p.read_bytes())for p in root.glob('angle*.py')]
    result,csvdata=generate(get,fetch,images,paths,stamp,ids)
    (dest/'camera.csv').write_bytes(csvdata)
    from focus_index import export as focus_csv
    (dest/'focus.csv').write_bytes(focus_csv(result['classification']))
    (dest/'observations.csv').write_bytes(disposition_csv(result['classification']))
    (dest/'camera.json').write_text(json.dumps(result,ensure_ascii=False,indent=1)+'\n')
    (dest/'camera.html').write_bytes(render(result,csvdata))
    return {k:v for k,v in result.items()if k not in ('shots','measurements')}
