import subprocess as sp,json,pathlib,time,sys,collections
import numpy as np
from PIL import Image, ImageChops
folder=pathlib.Path('work/motion-review')
ref=json.loads(pathlib.Path('src/paths.json').read_text())
lib=json.loads(pathlib.Path('dist/data/library.json').read_text())
def movie(k):return pathlib.Path('dist/data/media')/(k+'.mp4')
def frames(f,gray=True,threads=1):
 pipe=sp.Popen(['ffmpeg','-threads',str(threads),'-loglevel','error','-xerror','-i',str(f),'-threads','1','-f','rawvideo','-vcodec','rawvideo','-pix_fmt','gray' if gray else 'rgb24','-'],stdout=sp.PIPE)
 shape=(810,1440) if gray else (810,1440,3)
 size=int(np.prod(shape))
 try:
  while True:
   b=pipe.stdout.read(size)
   if not b:break
   yield np.frombuffer(b,dtype='u1').reshape(shape)
 finally:
  pipe.stdout.close()
  assert pipe.wait()==0,f
def data():
 for a in lib['assets']:
  if a['kind']!='demo':continue
  k=a['key']
  p=pathlib.Path('work/films')/(k+'.json')
  if not p.exists():continue
  meta=json.loads(p.read_text())
  assert meta['id']==a['id']
  slug=a['id'].replace('demos/','').replace('/','_')
  yield slug,a,k,meta,movie(k)
def analyze(slug,a,k,meta,f):
 rate=meta['fps'];n=len(meta['frames']);p=meta['preroll'];count=n+p+round(1.35*rate)
 probe=json.loads(sp.check_output(['ffprobe','-threads','1','-loglevel','error','-of','json','-show_entries','stream=codec_name,width,height,nb_frames,r_frame_rate,pix_fmt,duration,level,profile:frame=best_effort_timestamp_time',str(f)]))
 assert len(probe['streams'])==1
 info=probe['streams'][0]
 assert len(probe['frames'])==count==int(info['nb_frames'])
 assert info['width']==1440 and info['height']==810 and info['codec_name']=='h264' and info['pix_fmt']=='yuv420p' and info['r_frame_rate']==str(rate)+'/1'
 pts=np.array([float(a['best_effort_timestamp_time'])for a in probe['frames']])
 ptserr=abs(pts-np.arange(count)/rate).max();assert ptserr<1e-6
 prev=None;adj=[];means=[];contrast=[];hists=[];shot=[]
 piv=ref['modes'][int(slug[-1]) if slug[-1].isdigit() else 0]['pivot'] if slug.startswith('motion') else n//2
 choose=[p,p+n//4,p+piv,p+3*n//4,p+n-1]
 if slug=='ph':choose[2]=next(p+i for i,v in enumerate(meta['frames'])if v[2]=='23.5')
 for i,ar in enumerate(frames(f,False)):
  frame=Image.fromarray(ar)
  if i in choose:
   frame.save(folder/(slug+'-'+str(choose.index(i))+'.png'))
   shot.append(frame.resize((480,270)))
  y=frame.convert('L')
  h=np.array(y.histogram());hists.append([int(h[:100].sum()),int(h[230:].sum())]);u=np.arange(256)
  mean=(u@h)/h.sum();means.append(mean);contrast.append(np.sqrt((u-mean)**2@h/h.sum()))
  if prev is not None:
   diff=np.array(ImageChops.difference(y,prev).histogram())
   adj.append([i,int(diff[1:].sum()),int(diff[10:].sum()),int(diff[30:].sum()),int(diff@u)])
  prev=y
 assert i+1==count
 active=np.array(adj)[p:p+n-1]
 assert len(active)==n-1
 res=dict(probe=info,maxPTSError=float(ptserr),frames=count,start=p,end=p+n-1,mean=[float(min(means)),float(max(means))],minContrast=float(min(contrast)),minDarkPixels=int(min(h[0]for h in hists)),minWhitePixels=int(min(h[1]for h in hists)),unchanged=active[active[:,1]==0][:,0].tolist(),nearUnchanged=active[active[:,2]<20][:,0].tolist(),typicalChange=np.percentile(active[:,2],[0,1,50,99,100]).astype(int).tolist())
 out=folder/(slug+'.adj.json')
 out.write_text(json.dumps(dict(summary=res,adjacent=adj),ensure_ascii=False))
 mont=Image.new('RGB',(480,270*5))
 for j,img in enumerate(shot):mont.paste(img,(0,j*270))
 mont.save(folder/(slug+'-mont.jpg'),quality=92)
 print(slug,info['duration'],count,'mean',res['mean'],'minContrast',min(contrast),'duplicates',len(res['unchanged']),'near',len(res['nearUnchanged']),'change',res['typicalChange'],flush=True)
 return res
if __name__=='__main__':
 results={}
 for item in data():
  if len(sys.argv)>1 and item[0]not in sys.argv[1:]:continue
  results[item[0]]=analyze(*item)
 if len(results)==10:(folder/'decode.json').write_text(json.dumps(results,ensure_ascii=False,indent=2))
