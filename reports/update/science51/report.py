"""Summarize unmodified acceptance JSON, keeping synthetic tests and project rows separate."""
from pathlib import Path
from collections import Counter
from release_check import read,sha,STAMP
import csv,json,sys,html,lzma,platform,shutil
TITLE={'baseline':'独立样例','models':'分子、晶体与对比','crystals':'四种晶体与物相','secondary':'立方晶体与石墨','crystal-pairs':'四种晶体对照','material-values':'教材数值','textbook-examples':'教材结构实例','reactions':'反应与预设板书','books':'教材、目录和元素','explore':'探究图解'}
def require(ok,text):
 if not ok:raise ValueError(text)
def serialize(d):return json.dumps(d,ensure_ascii=False,separators=(',',':'),allow_nan=False)
def save(f,d):f.write_text(json.dumps(d,ensure_ascii=False,indent=1,allow_nan=False)+'\n',encoding='utf8')
def cell(v):
 text=str(v).strip().replace('\r',' ').replace('\n',' ')
 return "'"+text if text.startswith(('=','+','-','@'))else text
def mdrow(*items):return '|'+'|'.join(str(i).replace('|','／').replace('\n',' ')for i in items)+'|'
def summarize(out,repo):
 run=read(out/'run-baseline-science.json');require(run['groups']==['baseline','science'] and run['start']==run['end']==STAMP and not run['failed'],'运行不完整')
 release=read(out/'release-before.json');after=read(out/'release-after.json')
 require(release['inventorySHA']==after['inventorySHA']and release['matched']==after['matched']==17215,'发行文件前后不符')
 inventory={s[66:]:s[:64]for s in lzma.open(out/'dist.sha256.xz','rt').read().splitlines()}
 sys.path.insert(0,str(Path('acceptance').resolve()))
 from ledger import applicability
 import checks
 lib=read(repo/'dist/data/library.json');models=read(repo/'dist/data/models.json')
 for p in ['data/library.json','data/models.json']:
  require(inventory[p]==sha(repo/'dist'/p),'索引内容变化')
 refs={v['id']:v for v in lib['pages']};lessons={v['id']:v for v in lib['lessons']};asset={a['id']:a for a in lib['assets']}
 doc={};rows=[];counts={};calculations={};groups={};programs={'acceptance/'+n:sha(Path('acceptance').resolve()/n)for n in ['run.py','baseline.py','checks.py','ledger.py','evidence.py','requirements.txt']}
 for batch in run['results']:
  n=batch['name'];file=n+'.json';p=out/file;require(sha(p)==batch['sha256'] and batch['exitCode']==0,'原始文件变化 '+n)
  r=read(p);doc[n]=r
  if n=='baseline':
   for i,c in enumerate(r):
    exp='接受'if c['expected']=='接受'else'应拒绝，'+c['expected'].strip()
    item=dict(id=c['id'],name=c['case'],severity='P0',expected=exp,actual=dict(decision=c['actual'].strip(),measurements=c['data']),evidence=file,steps='按 acceptance/baseline.py 中的 fixtures 顺序重建输入。运行独立检测器后核对判定及错误类型。',conclusion='通过'if c['ok']else'失败')
    rows.append([n,i+1,item])
   require(len(r)==38 and sum(x['expected']=='接受'for x in r)==17 and all(x['ok']for x in r),'独立基准变化')
   counts[n]=dict(accepted=17,rejected=21,matched=38)
   continue
  require(r['versionAtStart']==r['versionAtFinish']==STAMP and r['counts']==dict(Counter(x['conclusion']for x in r['cases'])),'项目统计或版本不一致')
  for f,h in r['probeSha256'].items():
   require(sha(Path('acceptance').resolve()/f)==h,'脚本变化 '+f);programs['acceptance/'+f]=h
  for key,h in r['input'].items():
   if key.startswith('dist/') and key[5:] in inventory:require(h==inventory[key[5:]],'清单与载入文件不同 '+key)
  counts[n]=r['counts'];groups[n]=r.get('scope')
  for i,c in enumerate(r['cases']):
   v=c.copy();a=v['actual']if isinstance(v['actual'],dict)else{};info=asset.get(v['id'],{})
   v['name']=info.get('name')or a.get('name')or a.get('title')or a.get('formula')or a.get('equation')or a.get('description')or a.get('n')or TITLE[n]
   if not isinstance(v['name'],str):v['name']=TITLE[n]
   rows.append([n,i+1,v])
 science=[c for n,i,c in rows if n!='baseline']
 require(dict(Counter(c['conclusion']for c in science))==run['countsWithoutBaseline'],'项目统计变化')
 table={x['id']:x for x in doc['models']['cases']};details={};article=['# 五种气相基准和 38 个独立样例','','[逐项检索](index.html) · [检测器原始数据](baseline.json) · [模型原始数据](models.json) · [版本指纹](release-before.json)','',
 '## 实际模型的世界坐标','',
 '取交付模型中世界坐标的三维向量，不借助截图估角。下表的实测是模型测量，NIST CCCBDB 列为气相参考。两者均不表示重新开展了气相实验。长度单位为 Å。角度容差为 ±2°，绝对键长容差为 ±0.03 Å，同类键长相对均值偏差上限为 2%。这些数值是教学核查约定。','',
 mdrow('模型及构型','教材与外部参考','参考角','实测角范围','键型','参考长度','实测均值','最大同类偏差','结论'),mdrow(*['---']*9)]
 for key,shape in [('H2O','折线形'),('NH3','三角锥形'),('CH4','正四面体'),('CO2','直线形'),('C6H6','平面六元环')]:
  uid='lab/mol/'+key;c=table[uid];a=c['actual'];w=a['measuredWorld'];angles=w['angles_deg']
  link=a['page']+' · [NIST]('+a['url']+')'
  require(inventory['data/media/'+a['glb']['file']]==a['glb']['sha256'],'模型对应错误')
  span='%.5f°'%min(angles)
  if round(max(angles),5)!=round(min(angles),5):span+='–%.5f°'%max(angles)
  for k,v in w.items():
   if not isinstance(v,dict)or'reference_A'not in v:continue
   article.append(mdrow(uid+' '+shape,link,str(w['referenceAngle'])+'°',span,('C=O'if key=='CO2'else 'C–C（离域）'if key=='C6H6'and k=='C-C'else k.replace('-','–')),'%.3f'%v['reference_A'],'%.6f'%v['mean'],'%.5f%%'%(100*v['maxRelativeDeviation']),'P0 '+c['conclusion']))
  details[key]=dict(shape=shape,source=a['url'],page=a['page'],glb=a['glb'],world=w)
 w=details['C6H6']['world']
 article+=['','苯共有六碳六氢。碳和氢距拟合平面的最大距离分别为平均边长的 %.3g 和 %.3g，均小于 2%%。六个 C–H 径向朝外，最大方向偏差 %.5f°。C–H/C–C 为 %.5f 至 %.5f。'% (w['maxCarbonPlaneRatio'],w['maxHydrogenPlaneRatio'],max(w['outwardDeviation_deg']),min(w['CH_over_CC']),max(w['CH_over_CC'])),
 '课上按离域结构讲解。两种 Kekulé 式是表示方法，不表示实际单双键轮换。相关术语见 [IUPAC Gold Book](https://goldbook.iupac.org/terms/view/R05326)。氨的教材读数 107.3° 与气相模型约 106.7° 应注明来源。','',
 '## 检测器独立基准','',
 '按提供的规则重新构建 38 个输入，没有取得前一位检索者的原始脚本。理想四面体、正六边形和归一化坐标仅作夹具。同一检测器先运行这些样例，再对真实资产运行。判定与期望一致才记通过。P0 表示误判会影响基础科学核查。','',
 '分子几何先检查数值有限及向量非零，再用点积除以模长乘积，限制反余弦输入在 [−1,1]，最后将结果转为度。归一化只允许所有坐标轴共享一个比例。反应按给定系数分别核对元素和电荷。通过守恒不能证明实际可行。','',
 mdrow('编号','输入','期望','实际判定','数值或差额','级别和结论'),mdrow(*['---']*6)]
 for n,i,c in rows[:38]:
  v=c['actual']['measurements'];a=v.get('angles_deg',[]);sample='输入校验时拒绝'
  if a:sample=('%.5f° 至 %.5f°'%(min(a),max(a)))if round(min(a),5)!=round(max(a),5)else('%.5f°'%min(a))
  elif 'atomDelta'in v:sample='原子 '+serialize(v['atomDelta'])+'，净电荷 '+str(v['chargeDelta'])
  elif v:sample='见 '+c['id']+' 原始记录'
  article.append(mdrow(c['id'],c['name'],c['expected'],c['actual']['decision'],sample,c['severity']+' '+c['conclusion']))
 (out/'NUMBERS.md').write_text('\n'.join(article)+'\n',encoding='utf8')
 with (out/'assets.csv').open('w',encoding='utf-8-sig',newline='')as stream:
  w=csv.writer(stream);w.writerow(['资源 ID','课堂名称','类别','主参考页','原书','章节或主题','纸书页','PDF 页','其他教材页','来源或方法','参考链接','适用条件与范围','教学提示','资源键','本轮版本'])
  for k,a in asset.items():
   z=refs[a['source']];b=lib['books'][z['book']-1];ls=lessons.get(z.get('lesson'))
   chapter=('第'+str(ls['ch'])+'章 '+ls['sec']+' '+ls['title'])if ls else z['title']
   urls=' | '.join(models[x]['url'] for x in a.get('parts',[k])if models.get(x,{}).get('url'))
   scope=applicability(a,models);require(scope.strip()and b['asset']and chapter,'来源条件不全 '+k)
   w.writerow(map(cell,[k,a['name'],a['category'],a['source'],b['asset'],chapter,z['paper']or'无印刷页码',z['pdf'],' '.join(a['additional']),a['origin']or'教材与课堂示意',urls,scope,a['tip'],a['key'],STAMP['build']]))
 with (out/'results.csv').open('w',encoding='utf-8-sig',newline='')as stream:
  w=csv.writer(stream);w.writerow(['范围','分组','原始记录序号','资源 ID','条目','级别','结论','预期','实际','证据文件','复现步骤'])
  for n,i,c in rows:
   w.writerow(map(cell,['独立输入'if n=='baseline'else'真实资产',TITLE[n],i,c['id'],c['name'],c['severity'],c['conclusion'],c['expected'],serialize(c['actual']),c['evidence'],c['steps']]))
 summary=dict(release=release['manifest'],stamp=STAMP,counts=counts,scope=groups,projectCount=len(science),grades=dict(Counter(c['severity']for c in science)),projectConclusions=run['countsWithoutBaseline'],
  world=details,assets=doc['books']['inventory'],explore=doc['explore']['inventory'],methods=dict(Counter(c['actual']['method']for c in doc['models']['cases']if c['id'].count('/')==2 and c['id'].startswith('lab/mol/'))),programs=programs,reportScript=sha(Path(__file__)))
 save(out/'summary.json',summary)
 payload=serialize(dict(labels=TITLE,rows=rows,stamp=STAMP)).replace('<',chr(92)+'u003c')
 template=Path(__file__).with_name('viewer.template').read_text()
 (out/'index.html').write_text(template.replace('%%DATA%%',payload),encoding='utf8')
 print('项目数',len(science),'独立输入',len(rows)-len(science),'资产来源',len(asset))
if __name__=='__main__':summarize(Path(sys.argv[1]),Path(sys.argv[2]))
