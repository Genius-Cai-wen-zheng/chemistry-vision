"""Check predicted atom positions and identity in all published 2x WebGL stills."""
from decode import ref,folder,data
from tools.screens import launch,sync_playwright
from pathlib import Path
import json,numpy as np
from PIL import Image
from direct import create
js=create.replace('64','128').replace('42','84').replace('32','64').replace('21','42')
js=js.replace('a[k]>425','a[k]>215').replace('b[k]>425','b[k]>215')
js=js.replace('Math.min(25,Math.max(12,.59*r))','2*Math.min(25,Math.max(12,.59*r))')
js=js[:js.index('   const node=scenes')]+js[js.index('   return proj[i]'):]
out={}
with sync_playwright()as p:
 b=launch(p,False);t=b.new_page()
 for slug,a,k,meta,movie in data():
  if not slug.startswith('motion'):continue
  i=int(slug[-1])if slug[-1].isdigit()else 0
  seq=json.loads(Path(f'dist/data/media/{k}.steps.json').read_text())
  frames=[r['input'][0][1]for r in seq]
  q=np.asarray(ref['modes'][i]['frames'])[frames,:6].reshape((-1,3,2))
  yref=[0,-.28,0,0,1.69][i];s=min(.464*1332/3.29,401*.46/max(1.08,[.42,.91,.42,.42,1.96][i]+.52))
  xy=(q-[-2.34,yref])*[s*2,-s*2]+[1332,401]
  rad=np.asarray([.49,.26,.26])*s
  proj=np.dstack((xy,np.broadcast_to(rad,(len(q),3))))
  masks=t.evaluate(js,{'rows':frames,'proj':proj.tolist()})
  for j,row in enumerate(masks):
   im=np.asarray(Image.open(f'dist/data/media/{k}.s{j+1:02d}.webp').convert('L'))
   reports=[]
   for u,(x,y,glyph,other)in enumerate(row):
    pix=im[y+191:y+275,x+108:x+236].ravel()
    ink=float(pix[glyph].mean());difference=float(pix[other].mean()-ink)if other else None
    reports.append({'ink':ink,'separation':difference})
    assert ink<95 and (difference is None or difference>40),(slug,j,u,ink,difference)
   out[slug+'@'+str(j+1)]=reports
  print(slug,len(q),'stills with correct label ink at all 3 predicted atom positions')
 b.close()
assert len(out)==28
(folder/'still-atoms.json').write_text(json.dumps(out,indent=1))
