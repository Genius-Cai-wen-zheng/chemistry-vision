import json,re
books=json.load(open('work/books.json'))
schema="""认识化学科学|1|2走进化学科学|10研究物质性质的方法和程序|23化学中常用的物理量——物质的量|34探秘膨松剂|38|42
元素与物质世界|43|44元素与物质分类|53电解质的电离　离子反应|66氧化还原反应|76科学使用含氯消毒剂|80|84
物质的性质与转化|85|86铁的多样性|97硫的转化|110氮的循环|126论证重污染天气“汽车限行”的合理性|133|137
原子结构　元素周期律|1|2原子结构与元素性质|11元素周期律和元素周期表|21元素周期表的应用|33海带提碘与海水提溴|37|42
化学键　化学反应规律|43|44化学键与物质构成|50化学反应与能量转化|60化学反应的快慢和限度|69研究车用燃料及安全气囊|73|78
简单的有机化合物|79|80认识有机化合物|93从化石燃料中获取有机化合物|108饮食中的有机化合物|122自制米酒|127|130
化学反应与能量转化|1|2化学反应的热效应|13化学能转化为电能——电池|23电能转化为化学能——电解|34金属的腐蚀与防护|41设计载人航天器用化学电池与氧气再生方案|47|50
化学反应的方向、限度与速率|51|52化学反应的方向|58化学反应的限度|71化学反应的速率|84化学反应条件的优化——工业合成氨|90探讨如何利用工业废气中的二氧化碳合成甲醇|95|98
物质在水溶液中的行为|99|100水与水溶液|107弱电解质的电离　盐类的水解|119沉淀溶解平衡|127离子反应|140揭秘索尔维制碱法和侯氏制碱法|146|149
原子结构与元素性质|1|2原子结构模型|11原子结构与元素周期表|21元素性质及其变化规律|31甲醛的危害与去除|35|37
微粒间相互作用与物质性质|38|39共价键模型|48共价键与分子的空间结构|61离子键、配位键与金属键|72分子间作用力|80补铁剂中铁元素的检验|85|89
不同聚集状态的物质与性质|90|91认识晶体|98几种简单的晶体结构模型|113液晶、纳米材料与超分子|122青蒿素分子的结构测定|127|130
有机化合物的结构与性质　烃|1|2认识有机化学|13有机化合物的结构与性质|25烃|39模拟和表征有机化合物分子结构|44|46
官能团与有机化学反应　烃的衍生物|47|48有机化学反应类型|59醇和酚|72醛和酮　糖类和核酸|88羧酸　氨基酸和蛋白质|104探秘神奇的医用胶|109|112
有机合成及其应用　合成高分子化合物|113|114有机化合物的合成|126有机化合物结构的测定|139合成高分子化合物|151改进手机电池中的离子导体材料|156|160"""
lessons=[]
chapters=[]
for i,book in enumerate(books):
 book.update(offset=[6,7,6,6,7][i],short=['必修一','必修二','选择性必修 1','选择性必修 2','选择性必修 3'][i],name2=['化学 · 必修第一册','化学 · 必修第二册','化学反应原理','物质结构与性质','有机化学基础'][i])
for i,line in enumerate(schema.splitlines()):
 bi=i//3
 name,start,*parts,review,end=line.split('|')
 ch=i%3+1
 chapters.append(dict(book=bi,ch=ch,title=name,start=int(start),review=int(review),end=int(end)))
 for j,part in enumerate(parts):
  page,title=re.match('(\\d+)(.+)',part).groups()
  last=int(re.match('\\d+',(parts+[review])[j+1])[0])-1
  project=j==len(parts)-1
  lessons.append(dict(id=str(bi+1)+str(ch)+('P' if project else str(j+1)),book=bi,cid=i,ch=ch,sec='微项目' if project else f'第{j+1}节',title=title,start=int(page),end=last))
texts=[json.load(open(f'work/{i}.json')) for i in range(1,6)]
def get(b,p):return re.sub(r'\s+','',texts[b][books[b]['offset']+p-1])
if __name__=='__main__':
 for l in lessons:
  b,p=l['book'],l['start']
  print(l['id'],l['title'],p, get(b,p)[:68] if l['sec']!='微项目' else get(b,p)[:205])
 for i,c in enumerate(chapters):
  print(i,get(c['book'],c['review'])[:18],get(c['book'],c['end'])[:23])
