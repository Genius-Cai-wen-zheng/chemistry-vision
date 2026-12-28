"""Check orientation ambiguity explicitly. Mirror-symmetric silhouettes can differ in depth.
Use a front view and a quarter-turn side view of the same proper rotation. Compare both
permitted camera signs. Measure what the silhouette alone can and cannot determine."""
from depth_check import *
def at_markers(m,R,ids,sc,v):
 xy,idx,dz=analytic(m,R,ids)
 vis=idx==ids
 scale=sc*round(v['box'][3])/v['h'];origin=np.array([round(v['box'][2]),round(v['box'][3])])*.5
 pos=xy*[scale,-scale]+origin
 arc=np.array([a[1:3] for a in v['ink'] if a[0]=='arc'])
 labels=[m['N'][i] if i<len(m['X']) else ('rod '+str(int(i)-len(m['X'])+1)) for i in idx]
 def spread(allowed):
  if len(allowed)<len(arc):return 1e6
  if not len(arc):return 0.
  ds=np.linalg.norm(arc[:,None,:]-pos[None,:,:],axis=-1)
  return float(min(max(ds[i,j] for i,j in enumerate(indices)) for indices in itertools.permutations(allowed,len(arc))))
 return dict(visible=vis.tolist(),expected=int(sum(vis)),actual=len(arc),closest=labels,dz=dz.round(7).tolist(),to_any=spread(range(len(ids))),to_visible=spread(np.where(vis)[0]))
def inspect():
 fit={r['key']:r for r in map(json.loads,(RUN/'all-fit.jsonl').read_text().splitlines())}
 results=[];rows=[];skips=[];disputed=[]
 for raw in decoded(RUN/'all.jsonl.gz'):
  k=raw['key'];m=instance(k);f=fit[k];ids=np.array(raw['asked'])-1
  if 'front' not in raw:continue
  orient={s:rotations(m,raw['asked'],s) for s in ['front','side']}
  linear=min(abs(raw['degrees_expected']-180),abs(raw['degrees_expected']))<1e-5
  pairs=[(1,3),(3,1)] if not linear else [(0,0),(0,2),(2,0),(2,2)]
  assessments=[]
  for front,side in pairs:
   option={}
   for stage,id in [('front',front),('side',side)]:
    R=orient[stage][id];v=raw[stage];scale=f['scale']*v['h']/raw['initial']['h']
    marks=at_markers(m,R,ids,scale,v)
    # Omit impossible orientations early if the model extents are demonstrably incompatible.
    box=np.array(v['bounds'])-[v['w']/2,v['h']/2]*2;trial=extents(m,R)*scale
    deviation=float(np.max(np.abs(trial-box)))
    if id==f[stage]['i']:iou=f[stage]['iou']
    elif deviation>max(f[stage]['err']+4,4):iou=0.
    else:
     A=mask(v);B=compose(m,R,scale,A.shape)[0]>=0
     iou=float((A&B).sum()/(A|B).sum())
    option[stage]=dict(i=id,det=float(np.linalg.det(R)),iou=iou,deficit=float(f[stage]['iou']-iou),bbox_error=deviation,**marks)
   option['outline']=all(option[s]['deficit']<=.006 for s in ['front','side'])
   option['projection']=option['outline'] and all(option[s]['to_any']<=1 for s in ['front','side'])
   option['depth']=option['projection'] and all(option[s]['expected']==option[s]['actual'] and option[s]['to_visible']<=1 for s in ['front','side'])
   assessments.append(option)
  good=[o for o in assessments if o['depth']]
  consistent=[o for o in assessments if o['projection']]
  equiv=len({(o['front']['expected'],o['side']['expected']) for o in consistent})<=1
  allowed=[o for o in assessments if o['outline']]
  unique=len({(o['front']['expected'],o['side']['expected']) for o in allowed})<=1
  def quality(o):return sum(o[s]['deficit'] for s in ['front','side'])
  actual=min(good or consistent or allowed or assessments,key=quality)
  if not good:disputed.append((k,actual['front']['i'],actual['side']['i'],tuple((o['front']['expected'],o['side']['expected'],round(quality(o),5)) for o in assessments),[actual[s]['actual'] for s in ['front','side']]))
  if not equiv:skips.append(k)
  rows.append({'ID':k,'共线':linear,'基于轮廓的可行方向数':len(allowed),'基于轮廓和投影的可行方向数':len(consistent),'与实际遮挡相符的方向数':len(good),'只凭轮廓能判断标记数':bool(unique and allowed),'加上投影位置可判断标记数':bool(equiv and consistent),'正视模型编号':actual['front']['i'],'正视标记预期':actual['front']['expected'],'正视标记实测':actual['front']['actual'],'侧视模型编号':actual['side']['i'],'侧视标记预期':actual['side']['expected'],'侧视标记实测':actual['side']['actual'],'正视首个表面':' / '.join(actual['front']['closest']),'侧视首个表面':' / '.join(actual['side']['closest']),'实际标记最大位置差 px':round(max(actual[s]['to_visible'] for s in ['front','side']),6),'通过':bool(good)})
  results.append(dict(key=k,options=assessments))
 print('keys',len(rows),'ambiguous',len(skips),'disputed',len(disputed),disputed[:12],flush=True)
 stats=dict(keys=len(rows),unresolved=disputed,ambiguous=skips,silhouette_determinate=sum(r['只凭轮廓能判断标记数'] for r in rows),projection_determinate=sum(r['加上投影位置可判断标记数'] for r in rows),max_err_px=max(r['实际标记最大位置差 px'] for r in rows if r['通过']))
 print('silhouette',stats['silhouette_determinate'],'projection',stats['projection_determinate'],'max_err',stats['max_err_px'])
 output('联合视角遮挡复核.csv',rows)
 (RUN/'joint-depth-summary.json').write_text(json.dumps(stats,ensure_ascii=False,indent=1))
 with gzip.open(RUN/'joint-depth-options.jsonl.gz','wt') as g:
  g.write(json.dumps(dict(digest=DIGEST,keys=len(rows)))+'\n')
  for v in results:g.write(json.dumps(v,ensure_ascii=False,separators=(',',':'))+'\n')
if __name__=='__main__':inspect()
