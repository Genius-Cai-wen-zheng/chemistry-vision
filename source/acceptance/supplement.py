"""Keep the interim ice, citation and GLB investigations separate from the main build."""
from collections import Counter
import json,zipfile
from evidence import THIS,read,sha
from checks import require

NOTES="""# 冰 Ih、教材跨页与 GLB 补验

三个目录对应三个构建，各自只覆盖列出的新增或修复内容。主报告冻结时没有冰 Ih。每项的预期、实测、复现命令、证据和判定见各自目录内的 JSON 和屏幕图。希沃真机仍待验证。

|构建|项目与结果|
|---|---|
|d12d2b08a6770eeb|ice-ih.json 中 7 项通过，lab/solid/ice-Ih/source 失败。来源窗口误写 a=b=c=4.497479 Å，P0。|
|83bd79e8404a1433|ice-ih.json 8 项通过。lattice.json 中 12 个晶体来源、晶格一致性及一项网络检查通过。更严格的 units.json 显示旧 GLB 缺完整尺度或出处说明，7 个旧教学模型的网页也缺尺度或适用范围。P2 共影响 403 份 GLB，属于批量元数据问题。|
|83bd79e8404a1433|step-references.json 核对 456 个课例、2,724 个步骤的实际查询结果。39 个课例有 98 个步骤跳到主页之外，另取各课一个同页步骤。实际指定步骤导出 137 项并核对 SVG 和 PNG。step-pages.json 相同 137 次页面操作均指向预期教材图像和 PDF 页。|
|ba2263edbfad6069|ice-ih.json 8 项、lattice.json 13 项、units.json 403 项复验均通过。石墨按层状片段说明 1.42 Å 与 3.35 Å，去掉晶胞剖切提示。其余六种理想晶胞以晶胞边长 a=1 统一缩放。|

## 六方冰的核验方法

对照 COD 9015208 的 100 K 平均结构及实际导出的 GLB。P6₃/mmc，第 194 号。a=b=4.497479 Å，c=7.322382 Å，α=β=90°，γ=120°。显示选取一种符合冰规则的氢配置。平均氢位点占据率为一半，不能推出宏观氢有序。晶体中水分子的键角与气相参考各有测量条件。观察起伏的六元环，再点击「加近邻」。是否遮挡取决于观察方向。

六元环有 6 个水，12 条共价键及 6 条氢键。加近邻后有 18 个水，36 条共价键和 18 条氢键。中心 6 个水各提供和接受 2 条氢键。默认 GLB 中的虚线由每条氢键 4 段表示。重建数据、坐标误差和实际文件哈希见各自的 ice-ih.json。

## 复现

按主目录 README.md 准备相应构建和隔离测试环境。在不同目录分别运行 ice_ih.py、lattice.py、units.py、step_references.py、step_pages.py，参数为 --out 加上对应结果目录。units.py 读取同版本的 lattice.json。运行后对照输入的 SHA-256 和程序、场景指纹，确认版本和适用范围。
"""
SEQUENCE=[
 ('d12d2b08a6770eeb',{'ice-ih':(7,1)}),
 ('83bd79e8404a1433',{'ice-ih':(8,0),'lattice':(13,0),'units':(0,403),'step-references':(496,0),'step-pages':(40,0)}),
 ('ba2263edbfad6069',{'ice-ih':(8,0),'lattice':(13,0),'units':(403,0)})
]
def supplement(target,dirs):
    name='supplement-ice-and-references.zip';out=target/name
    inventory=[]
    with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=7)as z:
        z.writestr('README.md',NOTES)
        for folder,(build,groups)in zip(dirs,SEQUENCE,strict=True):
            folder=folder.resolve();inputs={};stamp=None;figures=set()
            for group,expected in groups.items():
                f=folder/(group+'.json');d=read(f)
                if stamp is None:stamp=d['versionAtStart']
                require(stamp['build']==build and stamp==d['versionAtStart']==d['versionAtFinish'],'补验版本交叉 '+group)
                counts=Counter(c['conclusion']for c in d['cases'])
                require(d['counts']==dict(counts) and (counts['通过'],counts['失败'])==expected and sum(expected)==len(d['cases']),'补验统计不符 '+group)
                for k,v in d['input'].items():require(inputs.setdefault(k,v)==v,'补验输入不一致 '+k)
                for k,v in d['probeSha256'].items():require(sha(THIS/k)==v,'补验脚本与当时不同 '+k)
                for c in d['cases']:
                    require(c['id']!='build-changed','补验过程中发生版本切换')
                    if str(c['evidence']).endswith('.png'):figures.add(c['evidence'])
                if group=='step-pages':require(d['inventory']==dict(other=98,home=39),'原页跳转数不同')
                if group=='step-references':
                    require(all(d['inventory'][k]==v for k,v in dict(assets=456,pagesChecked=2724,states=2724,otherPage=98,exported=137).items()),'跨页出处数据不一致')
                z.write(f,build+'/'+f.name)
                inventory.append(dict(version=stamp,file=f.name,sha256=sha(f),counts=d['counts']))
            for img in ('ice-ih/shell.png','ice-ih/ring.png'):
                if (folder/img).is_file():figures.add(img)
            for path in sorted(figures):
                f=(folder/path).resolve()
                require(f.is_relative_to(folder) and f.is_file(),'补验图片缺失 '+path)
                z.write(f,build+'/'+path)
        z.writestr('inventory.json',json.dumps(inventory,ensure_ascii=False,indent=1))
    return dict(file=name,label='冰与跨页补验',sha256=sha(out),builds=[v[0]for v in SEQUENCE])
