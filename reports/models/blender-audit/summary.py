"""Build a concise Chinese report and two contact sheets from untouched Cycles PNGs."""
from collections import defaultdict
from html import escape
from math import sin, cos, radians, dist
from pathlib import Path
from zipfile import ZipFile
import json
import os
import shutil
import struct
import subprocess
from audit_common import arguments, inventory, digest, require, write_json


def verify(data, deck, out):
    tasks, _, models, meta = inventory(data,deck)
    a = json.loads((out/'audit.json').read_text(encoding='utf-8'))
    r = json.loads((out/'renders.json').read_text(encoding='utf-8'))
    require(a['passed'] and a['inventory']==meta and r['input_sha256']==meta['manifests'],
            'The source set changed, or there were failed checks. Rerun the audit.')
    require(len(a['records'])==len(tasks) and a['threads']==r['threads']==1, 'unexpected run')
    results = {}
    for row,tested in zip(tasks,a['records']):
        require(tested['status']=='pass' and all(tested[k]==v for k,v in row.items()), 'record mismatch')
        results[(row['origin'],row['file'])] = tested
    originals = {t['id']:data/t['file'] for t in tasks if t['origin']=='library'}
    with ZipFile(deck) as z:
        for t in (x for x in tasks if x['origin']=='pptx'):
            require(z.read(t['file'])==originals[t['id']].read_bytes(), 'byte comparison failed')
    require(len(r['views'])==len({v['png_sha256'] for v in r['views']})==16,'incomplete rendering')
    groups = defaultdict(list)
    for v in r['views']:
        tested = results[v['origin'],v['file']]
        require(all(v[k]==tested[k] for k in ('sha256','id','name','formula')), 'source differs from audit')
        require(tested['mesh_objects']==v['mesh_count'], 'render scene object count changed')
        az,el = radians(v['azimuth']),radians(v['elevation'])
        expected = (sin(az)*cos(el), -cos(az)*cos(el), sin(el))
        observed = [axis[2] for axis in v['camera_world'][:3]]
        require(dist(expected,observed)<1e-5 and 0<v['relative_coverage']<.9,
                'camera angle or framing differs from its label')
        p = out / v['png']
        b = p.read_bytes()
        require(digest(b)==v['png_sha256'] and b[:8]==b'\x89PNG\r\n\x1a\n'
                and list(struct.unpack('>II',b[16:24]))==r['pixels'] and len(b)>10000,
                f'changed or empty render {p.name}')
        groups[v['id']].append(v)
    require(len(groups)==8, 'unexpected number of subjects')
    for front,side in groups.values():
        require(front['angle']=='A' and side['angle']=='B' and
                front['sha256']==side['sha256'] and front['imported_state_sha256']==side['imported_state_sha256']
                and front['ortho_width']==side['ortho_width'] and front['camera_world']!=side['camera_world'],
                'the two views are not comparable')
    return a,r,results,models,list(groups.values())


def formula(text):
    return text.translate(str.maketrans('0123456789','₀₁₂₃₄₅₆₇₈₉'))


def signed(value):
    return ('+' if value>0 else '')+str(value).replace('-','−')+'°'


def contact_sheet(out, a, results, models, groups, source):
    """Inkscape only places the original Blender files on a labeled page."""
    is_deck = source=='pptx'
    title = '样课中的四种分子' if is_deck else '苯环、碳笼与晶体结构'
    sub = ('从 PPTX 中取出原生 GLB。下图选取四种不同的嵌入模型，每种展示两个方向。'
           if is_deck else '直接读取模型库中的 GLB。每组保持相同的正交投影比例和光照，只移动相机。')
    accent = '#6CE2CF' if is_deck else '#A1CAFF'
    rows = [f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            'width="1760" height="1360" viewBox="0 0 1760 1360">',
            '<rect width="1760" height="1360" fill="#071622"/>']
    def label(x,y,s,size=22,color='#ECF6FE',weight='normal',anchor='start',face='Noto Sans CJK SC'):
        rows.append(f'<text x="{x}" y="{y}" font-family="{face},sans-serif" font-size="{size}" '
                    f'font-weight="{weight}" fill="{color}" text-anchor="{anchor}">{escape(str(s))}</text>')
    def rule(x,y,x2,y2):
        rows.append(f'<path d="M{x} {y} L{x2} {y2}" stroke="#264354" fill="none" stroke-width="1"/>')
    label(64,53,'三维模型独立复核      /      '+('样课' if is_deck else '模型库'),21,accent,'bold')
    label(1696,53,f'BLENDER   {a["blender"]}      /      CYCLES   CPU      /      '+('01' if is_deck else '02'),
          20,'#B6CBD7','normal','end','DejaVu Sans')
    label(63,116,title,49,weight='bold')
    label(65,159,sub,23,'#C0D3DE')
    subset = [pair for pair in groups if pair[0]['origin']==source]
    require(len(subset)==4, 'contact sheet subject count')
    for idx,(v,w) in enumerate(subset):
        x,y = 64+(idx%2)*832,194+(idx//2)*532
        rec = results[source,v['file']]
        model = models[v['id']]
        rows.append(f'<rect x="{x}" y="{y}" width="800" height="506" rx="19" fill="#0B2031"/>')
        label(x+27,y+47,v['name']+'   '+formula(v['formula']),32,'#F1F9FD','bold')
        n = rec['atoms']
        detail = model.get('shape',model.get('structure'))
        if is_deck:
            detail += '    /    '+format(model['angles'][0][-1],'.2f')+'°'
        else:
            detail += f'    /    {n} 个位点'
        label(x+772,y+46,detail,21,accent,'normal','end')
        for shift,shot in [(24,v),(424,w)]:
            rows.append(f'<image x="{x+shift}" y="{y+62}" width="352" height="352" '
                        f'xlink:href="{escape(shot["png"])}"/>')
        rule(x+400,y+87,x+400,y+392)
        label(x+200,y+437,'原朝向',21,'#CEDEE9','normal','middle')
        label(x+600,y+437,f'方位 {signed(w["azimuth"])}     仰角 {signed(w["elevation"])}',
              21,'#CEDEE9','normal','middle')
        rule(x+28,y+455,x+772,y+455)
        where = f'第 {v["slide"]} 页    /    ' if is_deck else '模型库    /    '
        label(x+28,y+488,where+Path(v['file']).name,18,'#A3BBCB')
        label(x+772,y+488,'SHA-256   '+v['sha256'][:16]+'…',17,'#A3BBCB','normal','end','DejaVu Sans Mono')
    rule(64,1268,1696,1268)
    foot = ('角度取自模型坐标表，分别为 H—O—H、H—C—H、H—N—H 与 Cl—C—Cl。'
            if is_deck else '氯化钠的连杆表示近邻位置关系。石英只显示一段共价网络。球径与杆径均为示意。')
    label(64,1306,foot,20,'#D1E5F1')
    label(64,1340,'图像由 Blender 独立渲染。第一视角从 GLB 的 +Z 一侧看向模型，画面不代表 PowerPoint 的实际放映效果。',
          19,'#A3BBCB')
    rows.append('</svg>')
    dest = out/f'{source}.png'
    svg = out/f'.{source}-sheet.svg'
    svg.write_text('\n'.join(rows),encoding='utf-8')
    try:
        env = dict(os.environ, OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1')
        subprocess.run(['inkscape',svg.name,'--export-filename='+dest.name],cwd=out,check=True,env=env)
        payload = dest.read_bytes()
        require(struct.unpack('>II',payload[16:24])==(1760,1360) and len(payload)>140000,'empty sheet')
        return digest(payload)
    finally:
        svg.unlink(missing_ok=True)



def report(a):
    l, p, m = a['library'],a['pptx'],a['inventory']
    sphere, = [x for x in a['shapes'].values() if x['shape']=='sphere']
    rod, = [x for x in a['shapes'].values() if x['shape']=='rod']
    normal = max(x['max_import_normal_degrees'] for x in a['shapes'].values())
    seam = max(x['seam_max_component'] for x in a['shapes'].values())
    def vef(x):
        return f"{x['geometric_vertices']}/{x['geometric_edges']['edges']}/{x['triangles']}"
    pages = '、'.join(str(i) for i in sorted({v['slide'] for v in a['records'] if v['origin']=='pptx'}))
    embedded = defaultdict(list)
    for v in (x for x in a['records'] if x['origin']=='pptx'):
        embedded[v['sha256']].append(v)
    table = []
    for sha,items in embedded.items():
        rec = items[0]
        slides = '、'.join(str(t['slide']) for t in items)
        table.append(f"| {rec['name']} {formula(rec['formula'])} | {slides} | {rec['mesh_objects']} | "
                     f"{rec['triangles_instanced']:,} | {sha[:16]} |")
    table = '\n'.join(table)
    return f"""# 高中化学课件三维模型独立复核

**{l['passed']}/{l['files']} 个库文件及 {p['passed']}/{p['files']} 个样课嵌入项均通过 Blender 实际导入。** 每项含具备体积的球体和圆柱三角网格。GLB 内无图片、纹理或贴图平面。PPTX 另存有预览图片。

本次使用 Blender {a['blender']} 的内置 glTF 导入器 {a['importer_version']}。逐件清空场景、导入、读取实际网格与材质。全程未调用课件播放器或项目渲染器。

## 范围与结果

- 库内有 {m['kinds']['mol']} 个分子模型和 {m['kinds']['solid']} 个晶体及相关结构，SHA-256 各不相同。{m['comparisons']} 组对照的 {m['comparison_references']} 次模型引用均可解析。另有 {len(m['non_glb_models'])} 项轨道概率抽样未提供 GLB，未计入。
- 样课第 {pages} 页共 {p['files']} 个原生三维引用。按实际放映顺序解析嵌入关系并逐件导入，文件分别与库中水、甲烷、氨、四氯化碳逐字节一致，去重后为 {m['unique_embedded_hashes']} 种。
- 库内 {l['atoms']:,} 个球心仅经平移和旋转与坐标表对齐，最大残差 {l['max_rigid_fit']:.3g} 个模型单位。共比对 {l['all_pair_distances']:,} 对距离、{l['connections']:,} 条连接和 {l['angles_deg']:,} 个键角。与分子表中键长和键角的最大偏差分别为 {l['max_length_table_error_pm']:.6f} pm 和 {l['max_angle_table_error_deg']:.6f}°。按杆端恢复的连接及多重键杆数吻合。环内圆、晶胞边和冰的氢键虚线单独核对。
- 所有实例变换行列式为正。{len(a['colors'])} 种材质的颜色与金属度、粗糙度均与文件一致，球色匹配图例。回读法线与源法线夹角最大 {normal:.4f}°，各三角形面积均大于零且朝外。

| 样课模型 | 所在页 | 每份网格实例 | 每份三角面 | SHA-256 前 16 位 |
|---|---|---:|---:|---|
{table}

## 拓扑和适用边界

以水和苯为例，原子中心可以共面，球体和连杆仍各有三维体积。

球面接缝、极点与圆柱端帽保留重复顶点，球体另有 {sphere['source_unused_vertices']} 个未引用的顶点。按原始索引统计，球体有 {sphere['source_index_edges']['boundary']} 条边界边，圆柱有 {rod['source_index_edges']['boundary']} 条。仅在计算副本中将局部坐标归并到小数点后 7 位，组内最大分量差 {seam:.3g}。归并后球体的顶点数、边数、面数依次为 {vef(sphere)}，圆柱为 {vef(rod)}。每条边恰由两个方向相反的面共享。这一结论限于单个几何体，未认证原始索引或整套相交网格可直接用于 3D 打印。

本次复核验证文件可读性与课件数据的一致性。未在真实 PowerPoint 中测试放映、旋转和兼容性，也未重新测定或溯源验证每个化学结构。

[样课双视角图](pptx.png) · [模型库双视角图](library.png) · [逐件结果与原始 SHA-256](audit.json) · [相机参数与渲染 SHA-256](renders.json) · [16 张原始渲染](renders/)
"""


def main():
    data,deck,out = arguments()
    a,r,results,models,groups = verify(data,deck,out)
    require(shutil.which('inkscape'), 'Inkscape is needed to label the two comparison sheets')
    sheets = {f'{source}.png':contact_sheet(out,a,results,models,groups,source)
              for source in ('pptx','library')}
    (out/'report.md').write_text(report(a),encoding='utf-8')
    integrity = {p.name:digest(p.read_bytes()) for p in (out/'audit.json',out/'renders.json',out/'report.md')}
    write_json(out/'summary.json',dict(blender=a['blender'], importer_version=a['importer_version'],
                                      inventory=a['inventory'], library=a['library'], pptx=a['pptx'],
                                      rendered_views=len(r['views']), evidence_sha256={**sheets,**integrity}))
    integrity.update(sheets)
    integrity['summary.json'] = digest((out/'summary.json').read_bytes())
    integrity.update({v['png']:v['png_sha256'] for v in r['views']})
    (out/'SHA256SUMS').write_text(''.join(f'{integrity[k]}  {k}\n' for k in sorted(integrity)),encoding='utf-8')
    print('已核对输入、审计结果与 16 张图像。报告位于 report.md。')


if __name__=='__main__':
    main()

