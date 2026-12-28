"""Offline verifier. No browser or project required. The optional --project argument verifies probe versions."""
from pathlib import Path
from collections import Counter
from release_check import sha,STAMP,RELEASE,read
import re,csv,hashlib,json,lzma,sys,argparse
def need(ok,t):
 if not ok:raise ValueError(t)
def verify(root,project=None):
 files={v[66:]:v[:64]for v in (root/'SHA256SUMS.txt').read_text().splitlines()}
 need(set(files)=={f.relative_to(root).as_posix()for f in root.rglob('*')if f.is_file()and f.name!='SHA256SUMS.txt'and'__pycache__'not in f.parts},'成员不符')
 for name,h in files.items():
  f=root/name
  need(sha(f)==h,'文件指纹不符 '+name)
  if f.suffix in ('.log','.json','.md','.html','.csv'):
   text=f.read_text()
   need(not re.search('/'+'workspace/|/'+'opt/codex/|/'+'tmp/',text),'有绝对路径 '+name)
   if f.suffix in ('.md','.html'):
    for key in re.findall(r'\]\(([^)]+)\)',text)if f.suffix=='.md'else re.findall(r' href="([^"]+)"',text):
     if key.startswith('https://'):continue
     path=(f.parent/key).resolve();need(path.is_relative_to(root.resolve())and path.is_file(),'链接错误 '+key)
 summary=read(root/'summary.json');run=read(root/'run-baseline-science.json')
 need(run['start']==run['end']==STAMP==summary['stamp']and not run['failed']and summary['reportScript']==sha(root/'report.py'),'运行版本不符')
 if project:
  for k,h in summary['programs'].items():need(sha(project/k)==h,'检查程序变化 '+k)
 pre,post=[read(root/('release-'+k+'.json'))for k in ['before','after']]
 raw=lzma.open(root/'dist.sha256.xz','rb').read()
 need(pre['manifest']==post['manifest']==RELEASE and pre['matched']==post['matched']==17215 and pre['inventorySHA']==post['inventorySHA']==hashlib.sha256(raw).hexdigest(),'原件核验不符')
 inv={r[66:]:r[:64]for r in raw.decode().splitlines()};need(len(inv)==17215,'发行文件数不符')
 pages=read(root/'page-bytes.json')
 need(pages['script']==sha(root/'page_bytes.py')and len(pages['pages'])==778 and not pages['failures']and all(v['matches']and v['js']==inv['pages/'+k+'.js']for k,v in pages['pages'].items()),'页图与交付版本不符')
 docs={}
 for b in run['results']:
  path=root/(b['name']+'.json');need(sha(path)==b['sha256']and not b['exitCode'],'原始结果变化 '+b['name'])
  q=read(path);docs[b['name']]=q
  if b['name']=='baseline':
   need(len(q)==38 and sum(c['expected']=='接受'for c in q)==17 and all(c['ok']for c in q),'合成样例复核失败')
  else:
   need(q['versionAtStart']==q['versionAtFinish']==STAMP and len(q['cases'])==b['counts'].get('通过')and all(c['conclusion']=='通过' for c in q['cases']),'项目结论变化 '+b['name'])
 m=docs['models']['cases'];inventory=docs['books']['inventory']
 need(len(m)==647 and inventory==summary['assets'],'模型和资产清单不一致')
 for k,a in summary['world'].items():
  v=next(c['actual']for c in m if c['id']=='lab/mol/'+k)
  need(a['world']==v['measuredWorld']and a['glb']==v['glb']and inv['data/media/'+a['glb']['file']]==a['glb']['sha256'],'世界坐标与原件不符 '+k)
 with (root/'assets.csv').open(encoding='utf-8-sig',newline='')as stream:assets=list(csv.reader(stream))[1:]
 ids={c['id'] for c in docs['books']['cases']if type(c['actual'])is dict and 'asset_key'in c['actual']}
 need({r[0]for r in assets}==ids and len(assets)==1369 and all(len(r)==15 and r[3] and r[4] and r[5] and r[11] and r[-1]==STAMP['build']for r in assets),'素材出处不完整')
 with (root/'results.csv').open(encoding='utf-8-sig',newline='')as stream:csvrows=list(csv.reader(stream))[1:]
 payload=json.loads((root/'index.html').read_text().split('<script id="payload" type="application/json">',1)[1].split('</script>',1)[0])
 seen=set()
 for i,(key,n,v)in enumerate(payload['rows']):
  raw=docs[key]if key=='baseline'else docs[key]['cases']
  c=raw[n-1];need(c['id']==v['id'] and (key,n)not in seen,'行号错位')
  seen.add((key,n))
  if key=='baseline':need(c['data']==v['actual']['measurements']and c['actual'].strip()==v['actual']['decision'],'样例数据变化')
  else:need(all(v[k]==z for k,z in c.items()),'原始测量与展示不一致 '+v['id'])
  t=csvrows[i];need(t[3]==c['id'] and t[6]==v['conclusion'] and json.loads(t[8])==v['actual'] and t[9]==v['evidence']and (root/t[9]).is_file(),'CSV 不一致 '+c['id'])
 need(len(seen)==len(csvrows)==4151 and sum(k!='baseline'for k,i in seen)==4113,'汇总混计')
 print('核对归档',len(files),'发行清单',len(inv),'页图',len(pages['pages']),'来源',len(assets),'独立样例 38。真实检查 4113，逐行与原数据一致。')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--project',type=Path);v=p.parse_args();verify(Path(__file__).resolve().parent,v.project)
