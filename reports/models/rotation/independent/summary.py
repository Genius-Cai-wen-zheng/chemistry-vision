from pathlib import Path
import json,hashlib,sys,collections
root=Path('work/rot-independent')
sha=sys.argv[1] if len(sys.argv)>1 else hashlib.sha256(Path('output/Rotation-check.html').read_bytes()).hexdigest()[:8]
header=json.loads((root/f'header-{sha}.json').read_bytes())
def get(k):return json.loads((root/k).read_bytes())
summary=dict(header=header['summary'],trials={},total=collections.Counter())
for name,file in [('chromium',f'seeks-{sha}.json'),('firefox',f'seeks-firefox-{sha}.json')]:
 d=get(file)
 assert d['sha256']==header['summary']['html']
 tests={}
 for k,rows in d['trials'].items():
  visible=[q for q in rows if not q['covered']]
  covered=[q for q in rows if q['covered']]
  wrong=[q for q in visible if q['frame']!=q['actual']or q['actual']!=q['number']]
  textWrong=[q for q in covered if q['status']=='按记录帧对齐']
  assert all(q['background']=='rgb(243, 248, 250)'for q in covered)
  stat=dict(probes=len(rows),visible=len(visible),veiled=len(covered),visibleMismatch=len(wrong),falseAlignedWhileVeiled=len(textWrong))
  summary['total'].update(stat)
  stat['distinctFramesVisible']=len({q['actual']for q in visible})
  stat['observedSources']=dict(collections.Counter(q['mode']for q in visible))
  tests[k]=stat
 summary['trials'][name]=dict(url=d['url'],version=d['version'],rows=tests)
fg=root/f'foreground-{sha}.json'
if fg.exists():
 g=json.loads(fg.read_bytes());assert g['html']==summary['header']['html']
 probes=[q for q in g['measurements']if 'meshCorrect'in q]
 summary['foreground']=dict(completed=g['complete'],geometries=len(g['geometry']),samples=len(probes),rays=sum(q['insidePairs']for q in probes),meshRight=sum(q['meshCorrect']for q in probes),filmRight=sum(q['filmCorrect']for q in probes),errors=g['errors'])
rim=root/f'rim-{sha}.json'
if rim.exists():
 d=json.loads(rim.read_bytes());assert d['html']==summary['header']['html']
 summary['rim']=d['summary']
summary['scope']='Static geometry comparison, timestamp table reconstruction, 96 by 96 nearest reference luminance in seek tests. Counts are sampled callbacks, including repetitions, not unique source frames. Chromium offline interception and Firefox local file on Linux. No claim for physical Seewo hardware.'
print(json.dumps(summary,ensure_ascii=False,indent=1))
(root/f'summary-{sha}.json').write_text(json.dumps(summary,ensure_ascii=False,indent=1))
