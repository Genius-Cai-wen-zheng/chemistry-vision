"""Produce an editable teacher's outline. No machine IDs or tool hints in the teacher input."""
from pathlib import Path
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH as Align
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT as Cell
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

def tag(parent,name,**args):
 t=OxmlElement('w:'+name)
 for k,v in args.items():t.set(qn('w:'+k),str(v))
 parent.append(t)
 return t
doc=Document()
title='分子的空间结构与极性'
doc.core_properties.title=title+'教学设计'
doc.core_properties.subject='高中化学，选择性必修 2'
doc.core_properties.author='化学视界'
sec=doc.sections[0]
sec.page_width=Inches(8.5);sec.page_height=Inches(11)
sec.left_margin=sec.right_margin=sec.top_margin=sec.bottom_margin=Inches(1)
for name,size,bold in [('Normal',12,False),('Title',18,True),('Heading 1',15,True)]:
 style=doc.styles[name];style.font.name='Times New Roman';style.font.size=Pt(size);style.font.bold=bold;style.font.color.rgb=RGBColor(0,0,0)
 f=style.element.get_or_add_rPr().rFonts
 for key in list(f.attrib):del f.attrib[key]
 for k in ['ascii','hAnsi','cs','eastAsia']:f.set(qn('w:'+k),'Times New Roman' if k!='eastAsia' else '宋体')
 for elt in style.element.xpath('./w:pPr/w:pBdr'):elt.getparent().remove(elt)
 pf=style.paragraph_format;pf.line_spacing=1.1;pf.space_after=Pt(6);pf.space_before=Pt(12 if name=='Heading 1' else 0);pf.keep_with_next=bold
doc.add_paragraph(title+'教学设计','Title')
doc.add_paragraph('高二化学，35 分钟。学生已学过极性键，容易混淆键的极性与分子的极性。')
doc.add_heading('本节课要解决的问题',1)
doc.add_paragraph('H₂O 和 CO₂ 都含有两条极性键，为什么只有一种分子有极性？要求学生能借助三维模型，用成键方向和正、负电荷重心解释差异，再用同一思路判断 CCl₄。')
doc.add_heading('教学安排',1)
rows=[
('用时','环节','课堂活动与追问','教材页'),
('2 分','画图猜想','先画水与二氧化碳的结构式。仅凭平面上的写法，能判断两个键的方向吗？','58'),
('4 分','观察液流','投影图 2-2-17，比较带电橡胶棒靠近两股液流时的现象。先记录差别，暂缓解释。','57'),
('4 分','旋转甲烷','从不同视角观察正四面体，测量两组 H—C—H 键角。区分投影角和实际键角。','49'),
('5 分','数电子对','把甲烷和氨并排，找出氮原子上的孤电子对。为什么同样有四个方向，分子形状却不同？','51–52'),
('5 分','比较键角','比较氨和水，标出成键电子对和孤电子对。用教材给出的键角讨论排斥作用。','53–54'),
('4 分','确定形状','切换孤电子对示意。请按原子的位置描述甲烷、氨和水的分子形状。','52–54'),
('5 分','解释猜想','回到 H₂O 与 CO₂。在模型旁画箭头表示成键电子云偏移的方向，分析各键极性是否抵消。','58'),
('4 分','迁移应用','把模型换成 CCl₄。四个氯原子怎样分布？转动后分子极性会变吗？再解释液流现象。','53、57'),
('2 分','归纳板书','先数取向，再定形状，最后结合各键极性和空间排布，判断正、负电荷重心是否重合。','52、58')]
widths=[.61,.90,4.26,.73]
tab=doc.add_table(rows=len(rows),cols=4);tab.autofit=False
for col,w in zip(tab.columns,widths):col.width=Inches(w)
bd=tag(tab._tbl.tblPr,'tblBorders')
for side in 'top left bottom right insideH insideV'.split():tag(bd,side,val='single',sz=5,color='D9D9D9')
mar=tag(tab._tbl.tblPr,'tblCellMar')
for side in 'top bottom left right'.split():tag(mar,side,w=62 if side in ['top','bottom'] else 90,type='dxa')
for i,(row,data) in enumerate(zip(tab.rows,rows)):
 prop=row._tr.get_or_add_trPr()
 if not i:tag(prop,'tblHeader')
 tag(prop,'cantSplit')
 for j,(c,text,w) in enumerate(zip(row.cells,data,widths)):
  c.width=Inches(w);c.vertical_alignment=Cell.TOP if j==2 else Cell.CENTER
  tag(c._tc.get_or_add_tcPr(),'shd',fill='E1EAF1' if i==0 else 'F5F8FA' if not i%2 else 'FFFFFF')
  p=c.paragraphs[0];pf=p.paragraph_format;pf.space_after=Pt(0);pf.line_spacing=1.1;pf.keep_with_next=i==0
  if j in [0,3]:p.alignment=Align.RIGHT
  r=p.add_run(text);r.bold=i==0;r.font.size=Pt(12 if j==2 else 11)

safety=doc.add_paragraph('安全提示　四氯化碳有毒，只观察教材图。液流偏转受多种因素影响，判断时要结合结构。')
safety.paragraph_format.space_before=Pt(8);safety.runs[0].font.size=Pt(11)
p=doc.add_paragraph('页码依据鲁科版《化学》选择性必修 2《物质结构与性质》第 2 章第 2 节的印刷页。')
p.runs[0].font.size=Pt(10)
out=Path('pack')/'教案';out.mkdir(exist_ok=True)
doc.save(out/'空间结构与极性.docx')

