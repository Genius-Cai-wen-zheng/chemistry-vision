"""Compare the native offline renderer to Three.js/WebGL videos. Run before
replacing the reference clips, or point GLREF to the saved WebGL samples.
Only motion, silhouette, camera, and depth/colour are checked here.
"""
import json,subprocess,sys,os
from pathlib import Path
import numpy as np
from PIL import Image
root=Path('work/spins')
reference=Path(os.getenv('GLREF','dist/data/media'))
data=json.loads((root/'stream.json').read_text())
library=json.load(open('dist/data/library.json'))['assets']
samples=['CH4','H2O','NH3','CO2','C6H6','C2H2','CH3CH2OH','C60','NaCl']
measured=[]
for name in sys.argv[1:] or samples:
 asset=next(z for z in library if z['id']in ['lab/mol/'+name,'lab/solid/'+name])
 f=reference/(asset['key']+'.mp4')
 n=int(os.getenv('VIEWS','8'));size=int(os.getenv('DIM','400'))
 assert 192%n==0
 def frames(arr):return np.frombuffer(arr,np.uint8).reshape((n,size,size,3))
 vid=frames(subprocess.check_output(['ffmpeg','-loglevel','error','-threads','1','-i',str(f),'-filter_threads','1','-vf',f"select=not(mod(n\\,{192//n})),scale={size}:{size}:in_color_matrix=bt709",'-fps_mode','vfr','-f','rawvideo','-pix_fmt','rgb24','-']))
 ray=frames(subprocess.check_output([str(root/'rayspin'),str(size),str(n)],input=data[name].encode()))
 # Measure silhouettes with a colour distance from white. Slightly lower
 # coverage is expected for white H atoms reflecting a white light.
 maskA=np.min(vid,axis=-1)<222;maskB=np.min(ray,axis=-1)<222
 iou=(maskA&maskB).sum((1,2))/(maskA|maskB).sum((1,2))
 mae=abs(vid.astype(float)-ray).mean((1,2,3))
 targets=Image.new('RGB',(size*n,size*2),'white')
 for j in range(n):
  for i,row in enumerate((vid,ray)):
   targets.paste(Image.fromarray(row[j]),(size*j,size*i))
 targets.thumbnail((1580,800))
 targets.save(root/('compare-'+name+'.jpg'),quality=90)
 measured.append(dict(model=asset['id'],key=asset['key'],views=n,mask_iou=iou.round(4).tolist(),mae=mae.round(3).tolist()))
 print(name,round(iou.min(),3),round(iou.mean(),3),round(mae.max(),2),flush=True)
(root/'integration.json').write_text(json.dumps(measured,indent=1))
assert all(min(i['mask_iou'])>.83 and max(i['mae'])<13 for i in measured)
