from pathlib import Path
import json, concurrent.futures,re,subprocess
from lxml import html
raw='''CH4 74828 甲烷
NH3 7664417 氨
H2O 7732185 水
BF3 7637072 三氟化硼
CO2 124389 二氧化碳
PCl5 10026138 五氯化磷
SF6 2551624 六氟化硫
CCl4 56235 四氯化碳
HgCl2 7487947 氯化汞
C2H4 74851 乙烯
C2H2 74862 乙炔
C2H6 74840 乙烷
C6H6 71432 苯
CH3CH2OH 64175 乙醇
CH3COOH 64197 乙酸
HCHO 50000 甲醛
CH3CHO 75070 乙醛
CH3OH 67561 甲醇
CH3OCH3 115106 二甲醚
C3H8 74986 丙烷
CH3Cl 74873 氯甲烷
H2 1333740 氢气
N2 7727379 氮气
O2 7782447 氧气
Cl2 7782505 氯气
HCl 7647010 氯化氢
HF 7664393 氟化氢
H2S 7783064 硫化氢
H2O2 7722841 过氧化氢
SO2 7446095 二氧化硫
O3 10028156 臭氧
CH3COCH3 67641 丙酮
C6H5OH 108952 苯酚
HCOOH 64186 甲酸
CH3COOCH2CH3 141786 乙酸乙酯
C2H5Cl 75003 氯乙烷
C6H12 110827 环己烷'''
def fetch(line):
 s,c,n=line.split()
 path=Path('work/research/'+s+'.html')
 url=f'https://cccbdb.nist.gov/exp2x.asp?casno={c}&charge=0'
 if not path.exists():__import__('time').sleep(3);subprocess.run(['curl','--max-time','25','-sSfL',url,'-o',str(path)])
 if not path.exists():return
 doc=html.parse(str(path))
 tbl=doc.xpath('//span[text()="Cartesians"]/following::table[1]//tr[td]')
 coords=[]
 for tr in tbl:
  a,*cs=[td.text_content().strip() for td in tr.xpath('td')]
  try:coords.append([re.sub(r'\d','',a),*map(float,cs)])
  except:pass
 return dict(f=s,n=n,url=url,atoms=coords)
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(1) as pool:
  m=list(pool.map(fetch,raw.splitlines()))
 for x in m:
  if x: print(x['f'],''.join(a[0] for a in x['atoms']))
 json.dump(m,open('work/geoms.json','w'),ensure_ascii=False)
