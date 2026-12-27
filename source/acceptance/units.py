"""Independently parse GLB units and provenance. Reuse the frozen raw UI observations from lattice."""
import json,struct
from evidence import DIST,Evidence,cmdline,read,sha
from checks import require
from lattice import compact

def run(o):
    base=DIST/'data';lib=base/'library.json';source=base/'models.json'
    ui=o.out/'lattice.json';report=read(ui)
    e=Evidence('units',o.out,[lib,source])
    require(report['versionAtStart']==report['versionAtFinish']==e.data['versionAtStart'],'必须先在同一版本运行 lattice.py')
    for f in ('app.js','app.css','data/models.json','data/library.json'):
        require(report['input']['dist/'+f]==sha(DIST/f),'界面观测文件与本次输入不同 '+f)
    e.data.update(scope='GLB 的模型名称、化学式、尺度、教材页、坐标来源及固体说明。理想晶体还核对实际网页的单位与方法。旧版没有明示来源和比例的扩展字段时，按非关键提示缺失判断。',latticeSha256=sha(ui))
    assets={a['id']:a for a in read(lib)['assets']}
    observed={c['id']:c for c in report['cases']}
    for k,m in read(source).items():
        a=assets[k]
        if a['kind']not in ('mol','solid'):continue
        is_solid=a['kind']=='solid'
        teaching=is_solid and not m.get('cell')
        graphite=k.endswith('/graphite')
        related=observed.get(k);evidence=None
        f=base/'media'/(a['key']+'.glb')
        fragment=m.get('model')in ('晶体内多原子离子','晶体局部')
        desiredUnit='a' if m.get('cell')and not (graphite or fragment or k.endswith('/blackP')) else 'cell edge = 1' if teaching and not graphite else 'Å'
        expected=dict(unit=desiredUnit,label=m['name'],formula=m['formula'],textbook=a['source'],url=m.get('url'),
                      source='Ideal crystal' if teaching else m['source'])
        value=dict(file='data/media/'+f.name,expected=expected)
        level='P2'
        try:
            raw=f.read_bytes();value['sha256']=sha(f)
            n=struct.unpack_from('<I',raw,12)[0]
            meta=json.loads(raw[20:20+n])['asset']['extras']
            value['metadata']={key:meta.get(key) for key in (*expected,'notes','unitScope')}
            missing=[key for key,val in expected.items() if val and not meta.get(key)]
            wrong=[key for key,val in expected.items() if meta.get(key)!=val and key not in missing]
            if wrong:level='P0'
            if is_solid:
                require(related and related['actual']['glbSha256']==value['sha256'],'缺少同一 GLB 对应的来源面板记录')
                text=compact(related['actual']['sourceText'])
                if teaching:
                    value['panel']=related['actual']['sourceText']
                    evidence=related['evidence']
                    if graphite:
                        require(all(x in text for x in ('AB','片段','1.42Å','3.35Å')) and all(x not in text for x in ('均摊','剖切','晶胞')),'石墨局部片段单位或操作说明不合适')
                    else:
                        require('晶胞边长a=1'in text and '统一缩放'in text and '不能据此读出实测键长'in text,'需说明无量纲统一尺度和使用范围')
                if m.get('cell') and m.get('citation'):
                    require(meta.get('citation')==m['citation']and meta.get('article')==m['article'],'GLB 文献与网页数据不同')
                    if graphite:require('层内'in text and '1.423Å'in text and '3.3555Å'in text and '剖切'not in text,'石墨片段仍有错误操作说明或尺度错误')
                if not meta.get('notes'):missing.append('notes')
            require(not wrong,'模型标注矛盾 '+str(wrong))
            require(not missing,'缺少模型标注 '+str(missing))
            require(all(x in meta.get('unitScope','').lower()for x in ('particle centres','teaching','symbolic')),'未区分坐标与球棍显示尺寸')
            ok=True
        except Exception as ex:ok=False;value['error']=str(ex)
        e.record(k,'GLB 明示单位、教材页、公式和坐标来源，球棍比例为教学示意。理想晶体的界面须列明尺度和适用范围。',value,ok,level,
               '核对 '+value['file']+' 的 GLB JSON 块 asset.extras 与 data/models.json 和 data/library.json。晶体界面先按 lattice.py 取证。',evidence)
    e.save()
if __name__=='__main__':run(cmdline().parse_args())
