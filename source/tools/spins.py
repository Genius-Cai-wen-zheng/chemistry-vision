"""Render rigid 3D rotations. WebGL or ray/surface intersections. Identical physical coordinates and
element coding to the embedded laboratory. Feed H.264 encoder directly, then
assemble matching pair clips from the validated source clips without warping.
"""
from pathlib import Path
from tools.screens import launch,page,sync_playwright
import json,os,sys,math,time,subprocess,base64,tempfile,shutil
folder=Path('dist/data/media')
entries=json.load(open('dist/data/library.json'))['assets']
records={s['id']:s for s in entries if s['id'].startswith('lab/')}
N=int(os.getenv('N',192)); fps=int(os.getenv('FPS',24))
pixels=int(os.getenv('SIZE',960))
work=Path('work/spins');work.mkdir(exist_ok=True)
def target(a):return folder/(a['key']+'.mp4')
def verify(f,aspect=1):
  x=json.loads(subprocess.check_output(['ffprobe','-hide_banner','-v','error','-show_streams','-of','json',str(f)]))['streams']
  assert len(x)==1 and x[0]['codec_name']=='h264'and x[0]['pix_fmt']=='yuv420p' and x[0]['width']==pixels*aspect and x[0]['height']==pixels and int(x[0]['nb_frames'])==N,(f,str(x)[:210])
def select(a,parts):
 if bool(a.get('parts'))!=parts:return False
 ids=a['id'].split('/')[2:]
 given=[v for v in sys.argv[1:] if not v.startswith('--')]
 if given and not(any(id in given for id in ids)or a['id'] in given):return False
 return '--force'in sys.argv or not target(a).exists()
def start(extra,path):
 return subprocess.Popen(['ffmpeg','-y','-loglevel','error','-nostats','-filter_threads','1','-filter_complex_threads','1',*extra,
       '-c:v','libx264','-pix_fmt','yuv420p','-profile:v','high','-level','4.1','-preset',os.getenv('PRESET','medium'),'-crf',os.getenv('CRF','20'),
       '-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-color_range','tv',
       '-an','-threads','2','-movflags','+faststart','-metadata','comment=Chemistry Vision | rigid rotation | 360 degrees',
       str(path)],stdin=subprocess.PIPE)
def render_single(page,a,i,total):
 path=work/(a['key']+'.mp4')
 since=time.monotonic()
 cmd=start(['-f','image2pipe','-vcodec','mjpeg','-framerate',str(fps),'-i','-','-vf','scale=out_color_matrix=bt709:in_range=full:out_range=tv'],path)
 try:
  for frame in range(N):
   raw=page.evaluate('(x)=>paint(x)',dict(key=a['id'].split('/')[2],limit=pixels,turn=2*math.pi*frame/N))
   cmd.stdin.write(base64.b64decode(raw))
 finally:
  cmd.stdin.close()
  rc=cmd.wait()
 assert not rc,(a['id'],rc)
 verify(path)
 path.replace(target(a))
 print(i+1,total,a['id'],round(time.monotonic()-since,2),'s',target(a).stat().st_size//1024,'KiB',flush=True)
def twin(a,i,total):
 a1,a2=[records[x] for x in a['parts']]
 files=[str(target(p))for p in(a1,a2)]
 if not all(Path(f).exists()for f in files):
  print('waiting',a['id']);return
 # Mirror partners use equal and opposite increments as they do on screen.
 x,y=[p['id'].split('/')[-1]for p in (a1,a2)]
 mirror=x[:-1]==y[:-1] and set([x[-1],y[-1]])=={'S','R'}
 path=work/(a['key']+'.mp4')
 right='[0:v][1:v]'
 # When reversing, retain frame zero at the start and loop without a duplicated end.
 if mirror:
  # concat cannot infer a reliable duration for its one-frame segment. Give both
  # sides the same rational frame clock before synchronizing with hstack.
  right=f'[1:v]split=2[a][b];[a]trim=end_frame=1,setpts=PTS-STARTPTS[one];[b]trim=start_frame=1,reverse,setpts=PTS-STARTPTS[rest];[one][rest]concat=n=2:v=1:a=0,settb=1/{fps},setpts=N[r];[0:v]settb=1/{fps},setpts=N[l];[l][r]'
 cmd=start(['-threads','1','-i',files[0],'-threads','1','-i',files[1],'-filter_complex',right+'hstack=inputs=2:shortest=1[v]','-map','[v]','-r',str(fps)],path)
 assert cmd.wait()==0
 verify(path,2)
 path.replace(target(a))
 print(i+1,total,a['id'],'mirrored' if mirror else 'sync',target(a).stat().st_size//1024,'KiB',flush=True)
def ray_scenes():
  # Offline toolchain only. Classroom devices consume plain H.264.
  js=work/'stream.cjs'
  subprocess.run(['node_modules/.bin/esbuild','tools/raystream.js','--bundle','--platform=node','--outfile='+str(js)],check=True)
  data=subprocess.check_output(['node',str(js)])
  (work/'stream.json').write_bytes(data)
  exe=work/f'rayspin-{os.getpid()}'
  subprocess.run([os.getenv('CXX','g++'),'-O3','-march=native','-ffp-contract=fast','-fno-math-errno','-std=c++17','tools/rayspin.cpp','-o',str(exe)],check=True)
  exe.replace(work/'rayspin')
  return json.loads(data)
def render_rays(scene,a,i,total):
 path=work/(a['key']+'.ray.mp4')
 since=time.monotonic()
 cmd=start(['-f','rawvideo','-pix_fmt','rgb24','-s:v',f'{pixels}x{pixels}','-framerate',str(fps),'-i','-','-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p'],path)
 try:
  subprocess.run([str(work/'rayspin'),str(pixels),str(N)],input=scene.encode(),stdout=cmd.stdin,check=True)
 finally:
  cmd.stdin.close()
  rc=cmd.wait()
 assert not rc,(a['id'],rc)
 verify(path)
 path.replace(target(a))
 print(i+1,total,a['id'],'ray',round(time.monotonic()-since,2),'s',target(a).stat().st_size//1024,'KiB',flush=True)
def main():
 singles=[a for a in records.values()if select(a,False)]
 if singles and '--pairs' not in sys.argv:
  if '--classics' in sys.argv:
   first='H2O NH3 CH4 CO2 CH3CH2OH C2H4 C2H2 CH3COOH C6H6 CH3COOCH2CH3 SO2 BF3 H2S H2O2 P4 C60 C2H6 HCHO Cl2 HF HCl CO SF6 PCl5'.split()
   singles.sort(key=lambda s: first.index(s['id'].split('/')[-1]) if s['id'].split('/')[-1]in first else (-1 if s['kind']in ['solid','cloud']else len(first)))
  if '--ray' in sys.argv:
   scenes=ray_scenes()
   pending=[q for q in singles if q['kind']!='cloud']
   for i,a in enumerate(pending):
    render_rays(scenes[a['id'].split('/')[-1]],a,i,len(pending))
   singles=[q for q in singles if q['kind']=='cloud']
  if singles:render_webgl(singles)
 if '--single'in sys.argv:return
 doubles=[a for a in records.values()if select(a,True)]
 for i,a in enumerate(doubles):twin(a,i,len(doubles))
def render_webgl(singles):
  compiled=work/'paint.js'
  subprocess.run(['node_modules/.bin/esbuild','tools/paint3d.js','--bundle','--outfile='+str(compiled)],check=True)
  with sync_playwright() as p:
   for j in range(0,len(singles),26):
    b=launch(p)
    try:
     t=page(b,400,400)
     t.set_content('<!doctype html><title>Rigid motion</title>')
     t.add_script_tag(path=str(compiled))
     for i,a in enumerate(singles[j:j+26],j):render_single(t,a,i,len(singles))
    finally:b.close()
if __name__=='__main__':main()

