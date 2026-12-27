"""Cross-check the 36 ambiguous silhouette scores by visible color changes.
Derive the tangent cone in 3D and project it directly to the RGB image.
No production source imports. Only the five discrete neighboring poses are tested.
"""
from pathlib import Path
import hashlib,json,base64,subprocess,sys
import numpy as np
from scipy.spatial.transform import Rotation
pg=Path(sys.argv[1]if len(sys.argv)>1 else 'output/Rotation-check.html')
html=pg.read_bytes(); digest=hashlib.sha256(html).hexdigest()
data=json.loads(html.split(b'id="evidence">',1)[1].split(b'</script>',1)[0])
catalog={a['id']:a for a in json.load(open('dist/data/library.json'))['assets']}
F=480*np.sqrt(3.65**2-1)/1.078
# The +/-1 pixel probe is a radial change in the tangent cone angle.
def at(rgb,p):
 x,y=p.T
 i=x.astype(int);j=y.astype(int)
 assert min(i.min(),j.min())>=0 and max(i.max(),j.max())<959
 a=(x-i)[:,None];b=(y-j)[:,None]
 return (1-a)*((1-b)*rgb[j,i]+b*rgb[j+1,i])+a*((1-b)*rgb[j,i+1]+b*rgb[j+1,i+1])
def contrast(rgb,centers,radii,frame,r):
 pos=Rotation.from_rotvec([0,np.pi*(frame%192)/96,0]).apply(centers)
 pos[:,1]*=-1;pos[:,2]=3.65*r-pos[:,2]
 theta=np.arange(360)*np.pi/180
 sample=[]
 for j,(v,radius)in enumerate(zip(pos,radii)):
  length=np.linalg.norm(v)
  axis=v/length
  b1=np.cross(axis,[0.,1.,0.]);b1/=np.linalg.norm(b1)
  b2=np.cross(axis,b1)
  tangent=np.cos(theta[:,None])*b1+np.sin(theta[:,None])*b2
  s=radius/length;c=np.sqrt(1-s*s)
  u=c*axis+s*tangent
  du=c*tangent-s*axis
  # Remove a sphere's hidden arc when the same ray hits a closer sphere.
  along=u@pos.T
  disc=along**2-(np.sum(pos**2,axis=1)-radii**2)
  hidden=(disc>0)&(along-np.sqrt(np.maximum(disc,0))<length*c)
  hidden[:,j]=False
  visible=~hidden.any(1)
  if not visible.any():continue
  u,du=u[visible],du[visible]
  proj=F*u[:,:2]/u[:,2:]+479.5
  gradient=du[:,:2]*u[:,2:]-u[:,:2]*du[:,2:]
  gradient/=np.linalg.norm(gradient,axis=1)[:,None]
  sample.extend(np.linalg.norm(at(rgb,proj+gradient)-at(rgb,proj-gradient),axis=1))
 return float(np.mean(sample))
out=dict(html=digest,scope='Visible sphere tangent RGB change over ±1 pixel. Only sphere occluders are removed. Frame numbers are zero-based. Offsets -2,-1,0,1,2.',frames=[])
for r in data['rows']:
 if r['bestSelf']==192:continue
 src=Path('dist/data/media')/(catalog[r['id']]['key']+'.mp4')
 assert hashlib.sha256(src.read_bytes()).hexdigest()==r['mp4']
 glb=json.loads(base64.b64decode(r['prefix'])[20:]);nodes=glb['nodes']
 xyz=Rotation.from_quat(nodes[0]['rotation']).apply([n['translation']for n in nodes[1:1+r['spheres']]])
 radii=np.array([n['scale'][0]for n in nodes[1:1+r['spheres']]])
 ids=[i for i,j in r['others']]
 assert len(ids)==192-r['bestSelf']
 cmd=['ffmpeg','-nostdin','-v','error','-threads','1','-filter_threads','1','-i',src,'-vf',"select='"+'+'.join(f'eq(n,{i})'for i in ids)+"'",'-pix_fmt','rgb24','-fps_mode','passthrough','-an','-f','rawvideo','pipe:1']
 pixels=np.frombuffer(subprocess.check_output(cmd),np.uint8).reshape(len(ids),960,960,3)
 for i,rgb in zip(ids,pixels):
  s=[contrast(rgb,xyz,radii,i+offset,r['radius'])for offset in [-2,-1,0,1,2]]
  margin=s[2]-max(s[:2]+s[3:])
  out['frames'].append(dict(id=r['id'],index=i,scores=np.round(s,5).tolist(),winner=int(np.argmax(s))-2,gap=round(margin,5)))
out['summary']=dict(total=len(out['frames']),strictlyBest=sum(f['gap']>0 for f in out['frames']),minGap=min(f['gap']for f in out['frames']))
print(out['summary'],[f for f in out['frames']if f['gap']<=0][:4])
Path('work/rot-independent/rim-'+digest[:8]+'.json').write_text(json.dumps(out,ensure_ascii=False,indent=1))
