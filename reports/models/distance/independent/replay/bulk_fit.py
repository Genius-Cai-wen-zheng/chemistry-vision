"""Compare full-size binary silhouettes recorded from unmodified canvas with orthographic GLB projections."""
from choose import *
from ray import compose,rotations
import gzip,base64
def mask(v):
 b=base64.b64decode(v['rle']);runs=[];a=n=0
 for t in b:
  a|=(t&127)<<n
  if t&128:n+=7
  else:runs.append(a);a=n=0
 values=(np.arange(len(runs))%2).astype(bool);M=np.repeat(values,runs).reshape(v['h'],v['w'])
 assert M.sum()==v['num']
 return M
def compute(m,ids,state,x,scale):
 A=mask(x);size=np.array([x['w'],x['h']]);target=np.array(x['bounds'])-np.tile(size/2,2)
 Rall=[np.eye(3)] if state=='initial' else rotations(m,ids,state)
 options=[]
 for i,R in enumerate(Rall):
  size_world=extents(m,R);xyerr=float(np.linalg.norm(size_world*scale-target))
  options.append((xyerr,i,R,size_world))
 best=None
 for xyerr,idx,R,extent in sorted(options,key=lambda v:v[0]):
  who=compose(m,R,scale,A.shape)[0];B=who>=0
  is_edge=np.array([False]*len(m['X'])+[c=='#557190' for _,_,_,c in m['rods']]+[False])[who]
  focus_iou=float((A&B&(~is_edge)).sum()/max(1,((A|B)&(~is_edge)).sum()))
  iou=float((A&B).sum()/(A|B).sum());s=float(extent@target/(extent@extent))
  if best is None or iou>best['iou']:
   best={'iou':iou,'focus_iou':focus_iou,'frame_pixels':int(is_edge.sum()),'frame_absent':int((is_edge&(~A)).sum()),'sphere_absent':int(((who>=0)&(who<len(m['X']))&(~A)).sum()),'i':idx,'dscale':s/scale-1,'err':xyerr,'det':float(np.linalg.det(R)),'R':R.round(9).tolist()}
  if iou>.985:break
 if state=='front' and len(ids)==3:
  centers=np.array([[a[1],a[2]] for a in x['ink'] if a[0]=='arc'])
  if len(centers)==3:
   # Recover the vertex from edge lengths, independent of camera orientation.
   Q=m['X'][np.array(ids)-1];fac=scale/np.mean([x['w']/x['box'][2],x['h']/x['box'][3]])
   DD=np.linalg.norm(Q[:,None]-Q[None,:],axis=-1)*fac
   aus=[]
   for order in itertools.permutations(centers):
    v=np.array(order);diff=np.max(np.abs(np.linalg.norm(v[:,None]-v[None,:],axis=-1)-DD))
    aus.append((float(diff),theta(*np.c_[v,np.zeros(3)])))
   best['onscreen_max_px'],meas=min(aus);best['onscreen_err_deg']=abs(meas-theta(*Q))
 if state=='side':
  arcs=[a for a in x['ink'] if a[0]=='arc']
  if len(arcs)>1:best['side_x_spread']=float(np.ptp([a[1] for a in arcs]))
 return best
def process(tag):
 src=RUN/(tag+'.jsonl.gz');out=RUN/(tag+'-fit.jsonl')
 summary=[]
 with gzip.open(src,'rt') as g,open(out,'w') as fp:
  meta=json.loads(next(g));assert meta['digest']==DIGEST
  for i,line in enumerate(g,1):
   row=json.loads(line);k=row['key']
   if row['faults']:print('REVIEW',k,row['faults'])
   if row.get('exception'):continue
   m=instance(k);ids=row['asked'];initial=row['initial'];scale=estimate(m,initial)
   result={'key':k,'ids':ids,'scale':scale,'faults':row['faults']}
   for d in ['initial','front','side']:
    if d not in row:continue
    o=row[d];result[d]=compute(m,ids,d,o,scale*o['h']/initial['h'])
   floor=min(result[d]['iou'] for d in ['initial','front','side'] if d in result);summary.append((floor,k))
   result['lowest_iou']=floor;fp.write(json.dumps(result,ensure_ascii=False,default=float,separators=(',',':'))+'\n');fp.flush()
   if floor<.975 or i%25==0 or i<5:print(i,k,ids,round(floor,5),[(d,round(result[d]['iou'],4),round(result[d]['dscale'],4))for d in ['initial','front','side'] if d in result],flush=True)
 print(len(summary),sorted(summary)[:10])
if __name__=='__main__':process(sys.argv[1] if len(sys.argv)>1 else 'bulk')
