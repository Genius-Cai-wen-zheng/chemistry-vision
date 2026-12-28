"""For each missing front-view selection ring, identify the GLB surface in front of its projected centre."""
from pending import *
def inspect(tag):
 fitted={r['key']:r for r in [json.loads(s) for s in (RUN/(tag+'-fit.jsonl')).read_text().splitlines()]}
 rows=[]
 for row in decoded(RUN/(tag+'.jsonl.gz')):
  k=row['key']
  if 'front' not in row or k not in fitted:continue
  v=row['front'];ids=row['asked'];arcs=[a for a in v['ink'] if a[0]=='arc']
  if len(arcs)>=3:continue
  fit=fitted[k];R=np.array(fit['front']['R']);sc=fit['scale']*v['h']/row['initial']['h'];m=instance(k)
  who,z=compose(m,R,sc,(v['h'],v['w']))
  node=m['X']@R.T
  results=[]
  for i in ids:
   x,y=node[i-1,:2]*[sc,-sc]+[v['w']/2,v['h']/2]
   idx=who[int(y),int(x)]
   desc=m['N'][idx] if 0<=idx<len(m['X']) else 'rod'
   results.append(dict(id=i,particle=m['N'][i-1],foreground=desc,hidden=bool(idx!=i-1),delta_z=float(z[int(y),int(x)]/sc-node[i-1,2]-m['r'][i-1])))
  rows.append(dict(key=k,arcs=len(arcs),expected=sum(not r['hidden'] for r in results),results=results))
 print(len(rows),'samples;',sum(r['arcs']==r['expected'] for r in rows),'agree with depth')
 print('unexplained',[(r['key'],r['results']) for r in rows if r['arcs']!=r['expected']])
 (RUN/(tag+'-occluded.json')).write_text(json.dumps(rows,ensure_ascii=False,indent=1))
if __name__=='__main__':inspect(sys.argv[1] if len(sys.argv)>1 else 'all')
