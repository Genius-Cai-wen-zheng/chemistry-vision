from geometry import *
def rows(name):
 data=[json.loads(v) for v in (RUN/(name+'.jsonl')).read_text().splitlines()]
 assert data[0]['digest']==DIGEST
 return data[1:]
def check():
 source=json.loads((RUN/'source-geometry.json').read_text())
 assert len(source)==438
 base={r['id']:r for r in source if 'edges' in r}
 target={'mol/CH4':(1.087,109.47),'mol/H2O':(.958,104.48),'mol/NH3':(1.012,106.67),'mol/CO2':(1.162,180),'mol/C6H6':(1.397,120)}
 for k,(length,degrees) in target.items():
  r=base[k];assert max(abs(e-length) for e in r['edges'])<=.03;assert max(abs(a-degrees) for a in r['angles'])<=2
  assert np.ptp(r['edges'])/np.mean(r['edges'])<=.02
 r=base['mol/C6H6'];assert r['offplane']<=.02 and max(abs(180-a) for a in r['outward'])<=.02*180 and max(abs(e-1.084) for e in r['C-H'])<=.03 and np.ptp(r['C-H'])/np.mean(r['C-H'])<=.02
 assert r['rod_lengths']['0.0782']==60
 trusted=rows('trusted');fit=json.loads((RUN/'trusted-fit.json').read_text());assert len(trusted)==len(fit)==14
 residual=[];ious=[];cos=[];scales=[];ev=[]
 for row,f in zip(trusted,fit):
  assert row['key']==f['key'] and row['asked']==f['ids'] and row['back_equals_initial'] and not row['err']
  m=instance(row['key']);p,q,r=m['X'][np.array(f['ids'])-1]
  d=np.linalg.norm(p-q)*100*(m['extra']['cell']['lengths'][0] if m['extra']['unit']=='a' else 1)
  pm=float(re.search(r'([\d.]+) pm',row['picks'][1]['txt'])[1]);assert abs(pm-d)<=.0501,(row['key'],pm,d)
  for st in ['initial','front','side','back']:
   x=row[st];ev.extend(x['events'])
   assert all(x['controls']['angleLook:'+d][4] for d in ['front','side','back'])
   assert [int(v) for v in re.findall(r'#(\d+)',x['txt'])[:3]]==f['ids']
   deg=float(x['txt'].split('空间角')[1].split('°')[0]);residual.append(abs(deg-f['theta']));assert residual[-1]<.05001
   assert x['controls']['angleLook:front'][0]==('横看' if deg in (0.,180.) else '正视')
   if st=='back':continue
   im=x['models'][0];assert hashlib.sha256((RUN/im['image']).read_bytes()).hexdigest()==im['sha256']
   v=f[st];R=np.array(v['R']);assert np.allclose(np.eye(3),R@R.T) and abs(v['det']-1)<1e-6
   ious.append(v['iou']);cos.append(v['cos_mean']);scales.append(abs(v['estimatedScale']/f['scale']-1))
   assert ious[-1]>.98 and cos[-1]>.97 and scales[-1]<.02
   if st=='front':assert abs(v['screenAngle']-f['theta'])<1e-5
   if st=='side' and deg not in [0,180]:assert abs(v['screenAngle'])<1e-5
 occ=json.loads((RUN/'occlusion.json').read_text())
 for ob in occ:
  if ob['opposing_pixels']:assert ob['proper_cos']>ob['reflected_cos']
  if 'halogen' in ob['k'] or 'lactic' in ob['k']:assert ob['near_agreement']>.90
 screen=[]
 for name in ['single','pair']:
  rr=rows(name);assert len(rr)==12
  for r in rr:
   if 'back' in r:assert [o['hash'] for o in r['initial']['models']]==[o['hash'] for o in r['back']['models']]
   assert not r['errors']
   x=r['initial']
   if not all(x['controls']['angleLook:'+d][4] for d in ['front','side','back']):screen.append([name,r['w'],r['h']])
 touch={r['tag']:r['state'] for r in rows('touch')}
 mirror={r['tag']:r['state'] for r in rows('mirror')}
 def hashes(x):return [o['hash'] for o in x['models']]
 for tag in ['rapid-return','drag-return','pinch-return']:assert hashes(touch[tag])==hashes(touch['rapid-initial'])
 for tag in ['clear','reset','toggle','replace','pair-exit']:
  assert 'angleLook:back' not in touch[tag]['controls'] and '空间角' not in touch[tag]['txt']
 assert 'angleLook:back' not in mirror['mirror-cross']['controls'] and '再选一点测距' in mirror['mirror-cross']['txt']
 for obj in [touch,mirror]:
  for x in obj.values():ev.extend(x['events'])
 for i in [0,1]:
  p='pair'+str(i)+'-';ready=hashes(touch[p+'ready']);assert ready==hashes(touch[p+'back']);side=hashes(touch[p+'side'])
  assert [a!=b for a,b in zip(ready,side)]==[bool(i),True]
  for j in [0,1]:
   p=f'mirror-{i}-{j}-';ready=hashes(mirror[p+'before'])
   assert ready==hashes(mirror[p+'back'])==hashes(mirror[p+'rapid'])
   assert [a!=b for a,b in zip(ready,hashes(mirror[p+'side']))]==[i==0 or j==0,i==0 or j==1]
 assert all(e[-1] for e in ev)
 return dict(html=DIGEST,source=len(source),atoms=sum(r['n'] for r in source),rods=sum(r['rod'] for r in source),two=sum(r['n']==2 for r in source),suite=len(trusted),states=len(residual),rendered=len(ious),min_iou=min(ious),min_cos=min(cos),max_angle_error=max(residual),max_bbox_scale_drift=max(scales),screen_inaccessible_without_scroll=screen,events=collections.Counter(e[0] for e in ev),pointer_types=collections.Counter(e[1] for e in ev if e[0]=='pointerdown'))
if __name__=='__main__':
 v=check();print(v);(RUN/'verification.json').write_text(json.dumps(v,ensure_ascii=False,indent=2))
