"""Compare every PNG exported by Go to its corresponding WebP and source notes."""
from decode import data,folder
from PIL import Image,ImageStat,ImageChops
from pathlib import Path
import json,hashlib
out=folder/'export';record=json.loads((out/'export.json').read_text())
base=Path(record['folder']);assert (base/record['manifest']).is_file()
D=Path('dist/data/media')
index={a['id']:(slug,a,k)for slug,a,k,meta,file in data()}
results={}
for group in record['materials']:
 slug,a,k=index[group['id']]
 stages=json.loads((folder/(slug+'.seeks.json')).read_text())
 metadata=json.loads((D/(k+'.steps.json')).read_text())
 assert len(group['steps'])==len(metadata)==len(stages)==a['stepCount']
 for i,(p,m,s)in enumerate(zip(group['steps'],metadata,stages),1):
  assert p['id']==a['id']+'@'+str(i) and p['name']==m['name']
  web=D/(k+'.s%02d.webp'%i)
  assert s['sha256']==hashlib.sha256(web.read_bytes()).hexdigest()
  png=base/p['files']['png']
  before=Image.open(web).convert('RGB');after=Image.open(png).convert('RGB')
  assert before.size==after.size==(p['width'],p['height'])==tuple(s['size'])
  diff=ImageChops.difference(before,after);mae=ImageStat.Stat(diff).mean;peak=max(b for _,b in diff.getextrema())
  lum=ImageStat.Stat(ImageChops.difference(before.convert('L'),after.convert('L'))).mean[0]
  assert max(mae)<1.5 and lum<.65,(slug,i,mae,lum,peak)
  if slug.startswith('motion'):assert peak==0
  if 'svg'in p['files']:
   assert (D/(k+'.s%02d.svg'%i)).read_bytes()==(base/p['files']['svg']).read_bytes()
  results[p['id']]={'dimensions':after.size,'meanAbsRGB':mae,'peakRGB':peak,'meanAbsLuma':lum}
 print(slug,len(metadata),'PNG checked',flush=True)
assert len(results)==58
print('Max RGB avg',max(max(r['meanAbsRGB'])for r in results.values()),'Max luminance avg',max(r['meanAbsLuma']for r in results.values()))
(folder/'png-results.json').write_text(json.dumps(results,indent=1))
