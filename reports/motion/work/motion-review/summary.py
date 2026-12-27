"""Combine independent QA outputs and pin all reviewed files by SHA-256."""
import hashlib, json
from decode import data,folder
from pathlib import Path
def read(p):return json.loads((folder/p).read_text())
def write(p,d):(folder/p).write_text(json.dumps(d,ensure_ascii=False,indent=2))
summary={};verify={};digests={};D=Path('dist/data/media')
stage=read('stage-results.json');stock=read('stock-results.json');png=read('png-results.json')
assert len(stage)==len(stock)==len(png)==58 and len(read('still-atoms.json'))==28
assert len(read('g3.json'))==5 and len(read('chemistry.json'))==5
log=[]
for slug,a,k,m,f in data():
 q=read(slug+'.adj.json');r=summary[slug]=q['summary']
 n=len(m['frames']);t=m['fps'];seconds=r['probe']['duration']
 assert r['start']==m['preroll'] and r['end']==m['preroll']+n-1
 assert r['frames']==n+m['preroll']+round(1.35*t) and len(q['adjacent'])==r['frames']-1
 assert r['probe']['codec_name']=='h264' and r['probe']['pix_fmt']=='yuv420p' and r['probe']['profile']=='High'
 assert r['maxPTSError']<1e-6 and not r['unchanged'] and not r['nearUnchanged']
 assert r['minDarkPixels']>500 and r['minWhitePixels']>100000 and r['minContrast']>20
 assert f.stat().st_size==m['size']
 log.append(f"{slug} {seconds} s {r['frames']} frames ({n} dynamic) minContrast {r['minContrast']:.4f} duplicates {len(r['unchanged'])} near {len(r['nearUnchanged'])} change {r['typicalChange']}")
 key=a['id'];is_g3=slug.startswith('motion');vectors=0 if is_g3 else a['stepCount']
 check=read(slug+('.direct.json' if is_g3 else '.pixels.json'))
 assert not check['warnings'] and len(check['metrics'])==n
 if is_g3:
  assert m['frames'][0][0].startswith('模拟时间') and read('g3.json')[slug]['n']==n
 else:assert len(check['states'])==n and slug in read('chemistry.json')
 stills=json.loads((D/(k+'.steps.json')).read_text())
 assert 'steps'in a['formats'] and len(stills)==a['stepCount']==sum(p['id']==key for p in stage)==sum(p[0]==key for p in stock)
 files=[f,D/(k+'.steps.json')]
 for i,entry in enumerate(stills,1):
  base=k+f'.s{i:02d}'
  files.append(D/(base+'.webp'))
  if vectors:files.append(D/(base+'.svg'))
  else:assert not (D/(base+'.svg')).exists()
  assert key+'@'+str(i)in png
  if slug not in ('balance','ph'):assert '微观示意' in entry['caption']
  assert entry['input']==next(p['input']for p in stage if p['id']==key and p['step']==i)
 for p in files:digests[p.name]=hashlib.sha256(p.read_bytes()).hexdigest()
 verify[slug]=dict(id=key,key=k,steps=len(stills),vectors=vectors,inputs=[p['input'][0][1]for p in stills],fps=t,duration=float(seconds),frames=r['frames'],samples=n,bytes=sum(p.stat().st_size for p in files),movieBytes=f.stat().st_size,limits=check['limits'])
assert len(verify)==10 and len(digests)==108
for k in ['steps','vectors','frames','samples','bytes','movieBytes']:print(k,sum(v[k]for v in verify.values()))
for k in ['minDarkPixels','minWhitePixels','minContrast','maxPTSError']:print(k,min(s[k]for s in summary.values()),max(s[k]for s in summary.values()))
for key in ['highErr','maxErr','absMean','cursorErr','H(A)IDgap','H(B)IDgap','mae','diff50']:
 print(key,min(s['limits'][key][0]for s in verify.values()if key in s['limits']),max(s['limits'][key][1]for s in verify.values()if key in s['limits']))
write('decode.json',summary);write('final-review.json',verify)
(folder/'decode.log').write_text('\n'.join(log)+'\n')
(folder/'media.sha256').write_text(''.join(digests[p]+'  '+p+'\n' for p in sorted(digests)))
print('\n'.join(log))
