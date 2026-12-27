"""Measure printed crystallographic constants and units across the whole solid-model shelf."""
import json,re,struct
from evidence import DIST,SRC,Evidence,cmdline,read,sha
from checks import require
from screen import Screen

def compact(v):return re.sub(r'\s+','',v)
def lattice(v):
    a,b,c=v['lengths'];x,y,z=v['angles']
    def printed(q):return '%g'%q if q==int(q)else str(q)
    if a==b==c:axis='a=b=c='+printed(a)+'Å'
    elif a==b:axis='a=b='+printed(a)+'Å，c='+printed(c)+'Å'
    else:axis='a='+printed(a)+'Å，b='+printed(b)+'Å，c='+printed(c)+'Å'
    if x==y==z:angle='α=β=γ='+printed(x)+'°'
    elif x==y:angle='α=β='+printed(x)+'°，γ='+printed(z)+'°'
    else:angle='α='+printed(x)+'°，β='+printed(y)+'°，γ='+printed(z)+'°'
    return axis,angle

def run(o):
    base=DIST/'data'
    e=Evidence('lattice',o.out,[DIST/'app.js',DIST/'app.css',base/'library.json',base/'models.json'])
    entries={v['id']:v for v in read(base/'library.json')['assets']}
    e.data['scope']='读取全部晶体档案和“模型来源”弹窗、GLB 元数据及导出 JSON。实验晶胞按 cell 核实轴长和夹角。未标晶格常数的旧教学模型不补写实验值。'
    with Screen(e,size=(1024,600))as s:
        for k,v in read(base/'models.json').items():
            if not k.startswith('lab/solid/'):continue
            a=entries[k];s.route(k);s.settle()
            info=s.p.locator('.detail').inner_text();s.tap('sources')
            popup=s.p.locator('#modal[open]').inner_text();text=compact(popup)
            filename=base/'media'/(a['key']+'.glb')
            d=dict(id=k,file=filename.name,profile=info,sourceText=popup,reference=a['source'],origin=a['origin'],unit=v['unit'])
            try:
                raw=filename.read_bytes()
                metadata=json.loads(raw[20:20+struct.unpack_from('<I',raw,12)[0]])['asset']['extras']
                d.update(glb=metadata,glbSha256=sha(filename))
                require(compact(v['name'])in compact(info) and compact(v['name'])in text and '第'+a['source'].split('-P')[1]+'页'in text,'模型名或教材引用错误')
                if v.get('cell'):
                    cell=v['cell'];d['cell']=cell
                    axis,angle=lattice(cell);d.update(expectedAxes=axis,expectedAngles=angle)
                    require(axis in text and angle in text and '第'+str(cell['number'])+'号'in text,'晶格常数、角度或空间群与 JSON 不符')
                    require(cell==metadata['cell'],'GLB 晶格参数不符')
                    if k.endswith('graphite'):
                        require(metadata['unit']==v['unit']=='Å' and 'AB'in text and '1.423Å'in text and '3.3555Å'in text and all(q not in text for q in ('均摊','剖切')),'石墨片段的单位或来源范围不符')
                    elif k.endswith('/blackP'):
                        require(metadata['unit']==v['unit']=='Å' and all(t in text for t in ('293K','295K','跨层','b/2','直角坐标直接以Å为单位')),'黑磷层片单位、两类距离或测温来源不符')
                    elif v.get('model')in ('晶体内多原子离子','晶体局部'):
                        require(metadata['unit']==v['unit']=='Å' and all(q in text for q in ('晶体结构截取','空间群','1Å=100pm','直角坐标直接以Å为单位')),'晶体局部来源或单位不符')
                    else:require('a'==metadata['unit'] and 'a=1'in compact(v['unit']),'归一化标尺不符')
                    if k.rsplit('/',1)[1] in ('NaCl','CsCl','CaF2','MgO'):
                        require('离子晶体'in info and '独立分子'in text,'未区分晶胞和分子')
                    require(compact(cell['condition'])in text and 'Å'in text,'测量条件或单位错误')
                else:
                    d.update(isIdeal=True,glbUnit=metadata.get('unit'),jsonMeaning=v.get('meaning'),explicitUnitOnScreen='Å'in text or '边长'in text and '1'in text)
                    require('理想'in a['origin']and '理想'in v['meaning']and ('Ideal'in metadata['source']or '理想'in metadata['source']),'旧晶体被赋予未经核实的实验来源')
                    require('空间群'not in text and 'COD'not in text and 'NIST'not in text,'旧模型出现未经核实的外部实测说明')
                    if k.endswith('graphite'):
                        require(v['unit']=='Å'and '142pm'in text and '335pm'in text and 'AB'in text,'石墨标尺说明与模型不符')
                    else:require(compact(v['unit'])=='晶胞边长=1','理想晶胞边长应为一')
                    if k.rsplit('/',1)[1] in ('NaCl','CsCl','CaF2'):
                        require('离子晶体'in info and '独立分子'in text,'未区分晶胞和分子')
                ok=True
            except Exception as err:ok=False;d['error']=str(err)
            e.record(k,'与其晶体类别对应的来源和单位无矛盾，实验晶格的轴长、角度、温度和导出值一致。',d,ok,'P0',
                '1024×600 打开 #'+k+'，点右侧来源，对照 data/models.json 与 GLB 的 asset.extras。',s.snapshot(k.split('/')[-1]))
            s.tap('close')
        e.record('lattice/network','无外网、加载和脚本错误。',dict(external=s.external,errors=s.errors,failed=s.failed),not(s.external or s.errors or s.failed))
    e.save()
if __name__=='__main__':run(cmdline().parse_args())
