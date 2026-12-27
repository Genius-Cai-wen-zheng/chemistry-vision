import csv,json,re
cn='氢氦锂铍硼碳氮氧氟氖钠镁铝硅磷硫氯氩钾钙钪钛钒铬锰铁钴镍铜锌镓锗砷硒溴氪铷锶钇锆铌钼锝钌铑钯银镉铟锡锑碲碘氙铯钡镧铈镨钕钷钐铕钆铽镝钬铒铥镱镥铪钽钨铼锇铱铂金汞铊铅铋钋砹氡钫镭锕钍镤铀镎钚镅锔锫锎锿镄钔锘铹𬬻𬭊𬭳𬭛𬭶鿏𫟼𬬭鿔鿭𫓧镆𫟷鿬鿫'
assert len(cn)==118
data=[];sym={}
for i,x in enumerate(csv.DictReader(open('work/period.csv')),1):
 s=x['Symbol'];assert int(x['AtomicNumber'])==i
 p=1+sum(i>k for k in [2,10,18,36,54,86])
 g=i-[0,2,10,18,36,54,86][p-1]
 if g>2 and p<4:g+=10
 if i==2:g=18
 if p>5 and g>=3:g=(g-14 if g>=18 else 0)
 cfg=x['ElectronConfiguration'].split('(')[0].strip()
 if i==103:cfg='[Rn]5f14 7s2 7p1'
 entries=re.findall(r'(\d)([spdf])(\d+)',cfg)
 core=re.findall(r'\[(\w+)\]',cfg)
 shells=list(sym[core[0]]) if core else []
 shells+=[0]*(p-len(shells))
 for n,f,m in entries:shells[int(n)-1]+=int(m)
 assert sum(shells)==i,(i,cfg,shells)
 sym[s]=shells
 e=dict(z=i,n=cn[i-1],s=s,p=p,g=g,c=cfg,en=x['Electronegativity'],r=x['AtomicRadius'],ie=round(96.48533*float(x['IonizationEnergy']),1) if x['IonizationEnergy'] else '',shells=shells,cat=x['GroupBlock'])
 data.append(e)
print([(x['s'],x['n']) for x in data[100:]])
json.dump(data,open('src/elements.json','w'),ensure_ascii=False)
