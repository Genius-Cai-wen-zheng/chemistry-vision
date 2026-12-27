from pathlib import Path
import hashlib,json
from PIL import Image
from zipfile import ZipFile,ZIP_STORED,ZIP_DEFLATED
W=Path('work/motion-review');D=Path('dist/data/media')
def read(n):return json.loads((W/n).read_text())
s=read('final-review.json')
paths=[]
def add(*ps):
 for p in ps:
  assert p.is_file(),p
  if p not in paths:paths.append(p)
def local(*ps):add(*(W/p for p in ps))
lines=['# 动态演示证据索引','', '[验收与复跑说明](REPORT.md)　[完整技术清单](DELIVERY.md)　[逐片统计](final-review.json)　[发布资源校验](media.sha256)','',
 '下表含原片及 70 张原尺寸截图。影片截帧为 1440×810 的无损 PNG，链接文字给出从零开始的编码帧号与播放秒数。页面截图为 1440×900。每片下方另列各分步原图、静态矢量和实际滑条参数。','']
for slug in ['motion','motion_1','motion_2','motion_3','motion_4','ph','cell','cell_electrolysis','ions','balance']:
 v=s[slug];k=v['key'];name=v['id'];base='../../dist/data/media/'+k
 seq=json.loads((D/(k+'.steps.json')).read_text());title=seq[0]['title'].split('　·')[0]
 add(Path('work/films')/(k+'.json'))
 for x in ['.adj.json','.seeks.json','.direct.json' if slug.startswith('motion') else '.pixels.json']:local(slug+x)
 q=read(slug+'.adj.json')['summary'];n=v['samples'];pick=[0,n//4,n//2,3*n//4,n-1]
 if slug.startswith('motion'):pick[2]=json.loads(Path('src/paths.json').read_text())['modes'][int(slug[-1])if slug[-1].isdigit()else 0]['pivot']
 if slug=='ph':pick[2]=259
 lines.extend(['## '+title,'',f'[{name} 原片]({base}.mp4)　[逐样本读数](../films/{k}.json)　[帧差与时间戳]({slug}.adj.json)　[滑条复现值]({slug}.seeks.json)　[讲解及参数]({base}.steps.json)',''])
 shots=[]
 for suf,label in [(str(i),f'{q["start"]+p} 帧 · {(q["start"]+p)/v["fps"]:.3f} s')for i,p in enumerate(pick)]+[('library','素材馆'),('interactive','独立互动页')]:
  p=slug+'-'+suf+'.png';local(p)
  assert Image.open(W/p).size==(1440,810 if suf.isnumeric()else 900)
  shots.append(f'[{label}]({p})')
 lines+=['　'.join(shots),'','| 分步 | 控件值 | 原图 |','|---|---:|---|']
 for j,f in enumerate(seq,1):
  b=base+f'.s{j:02d}'
  lines.append(f'| {j}. {f["name"]} | {f["input"][0][1]} | [WebP]({b}.webp)'+(f' · [SVG]({b}.svg)'if v['vectors']else '')+' |')
 lines+=['']
(W/'EVIDENCE.md').write_text('\n'.join(lines)+'\n')
for line in (W/'media.sha256').read_text().splitlines():add(D/line.split('  ')[1])
local(*'EVIDENCE.md REPORT.md DELIVERY.md media.sha256 summary.log final-review.json decode.json g3.json chemistry.json ion-path-results.json ion-browser.json still-atoms.json png-results.json stage-results.json stock-results.json go-export.log stage.log stock.log ions-test.log rebuild-reference.log steps-final.log g3.log g3-render-final.log original/apparatus.js original/films.py original/decode.json before-annotation/c9173fb83788a532a4.mp4'.split())
add(*sorted((W/'original').glob('??????????????????.*')))
local(*'decode.py direct.py check_g3.py check_other.py check_exports.py check_png.py check_ratios.py check_still_atoms.py qa_previews.py replay.py rebuild_reference.py summary.py evidence.py test_ions.cjs ideal.cjs paths.cjs qa-server/motion_export_test.go'.split())
add(*map(Path,'tools/films.py tools/motion_steps.py tools/screens.py tools/illustrate.js tools/motion.py src/paths.json src/apparatus.js src/motion.js src/render3d.js src/study.js'.split()))
(W/'review-files.txt').write_text(''.join(str(p)+'\n'for p in paths))
(W/'review.sha256').write_text(''.join(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+str(p)+'\n'for p in paths))
local('review-files.txt','review.sha256')
z=W/'motion-evidence.zip'
with ZipFile(z,'w')as out:
 out.writestr('README.md','# 化学动态演示核验\n\n[查看原片与截图](work/motion-review/EVIDENCE.md)　[核验报告](work/motion-review/REPORT.md)　[复跑与发布清单](work/motion-review/DELIVERY.md)\n')
 for p in paths:out.write(p,compress_type=ZIP_STORED if p.suffix in ['.mp4','.png','.webp']else ZIP_DEFLATED)
with ZipFile(z)as archive:assert archive.testzip() is None
print(len(paths),z.stat().st_size,hashlib.sha256(z.read_bytes()).hexdigest())
