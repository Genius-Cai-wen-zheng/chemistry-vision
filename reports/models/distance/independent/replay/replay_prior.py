"""Bridge different point selections with a second independent R51 pick of each R50 triplet."""
from before_after import rows,measure
from bulk import *
from retake import save
from exceptions import output
def exact(t,k,ids):
 m=instance(k)
 kind,name=k.split('/')
 if not t.g.locator(f'[data-act="model:{name}"]').count():
  t.act('domain:'+kind,140)
  t.g.locator(f'[data-act="model:{name}"]').first.wait_for(state='attached')
  stable(t,140)
 before=t.g.evaluate("key=>bulk.setup(key)",k)
 xy=points(m,before)[np.array(ids)-1]
 for i,(x,y) in enumerate(xy):
  t.g.mouse.click(float(x),float(y))
  if i==1:two=t.g.evaluate("()=>bulk.text()")
 out=dict(key=k,asked=ids,before=before,two=two,trials=[dict(xy=xy.round(3).tolist(),asked=ids,mode='stored GLB IDs',read=t.g.evaluate("()=>bulk.text()"))],initial=frame(t,None))
 if all(out['initial']['buttons']):
  for d in ['front','side','back']:out[d]=frame(t,d)
 else:out['exception']='missing controls'
 out['faults']=checks(out,m);out['errors']=t.err.copy()
 if out['errors']:out['faults'].append('runtime error')
 return out
def main():
 input_sha()
 prior,old=rows(P/'prior/reference.jsonl.gz');current,now=rows(RUN/'all.jsonl.gz')
 assert current['digest']==DIGEST and len(old)==len(now)==438
 extra={k:o['ids'] for k,o in old.items() if o['ids']!=now[k]['asked']}
 print('extra',len(extra),flush=True)
 if extra:
  with sync_playwright() as p:
   t=Device(p,1180,674,touch=False);t.g.emulate_media(reduced_motion='reduce');t.g.evaluate((P/'bulk.js').read_text())
   try:
    tests=[]
    for i,(k,ids) in enumerate(extra.items(),1):
     r=exact(t,k,ids);tests.append(r);now[k]=r
     if r['faults'] or i%10==0:print('extra',i,k,r['faults'],flush=True)
     if r['faults']:t.screen('prior-repeat-'+k.split('/')[1])
    save(tests,RUN/'same-points-extra.jsonl.gz',dict(t.meta,reduce=True,keys=len(extra)))
   finally:t.close()
 out=[];equal=collections.Counter();bad=[]
 for k,o in old.items():
  r=now[k];sel=r['asked']==o['ids'];vals=next((s for s in r['initial']['txt'].splitlines() if ('pm' in s or '空间角' in s)),'');same=bool(vals and measure(o['reading'])==measure(vals))
  status={name:o['states'][name]==r.get(name,{}).get('sha') for name in o['states']}
  ok=sel and same and all(status.values()) and not r['faults'] and not r['errors']
  if not ok:bad.append(k)
  equal.update({name:int(v) for name,v in status.items()})
  out.append({'模型 ID':k,'R50 与 R51 同点序':'-'.join(map(str,o['ids'])),'本轮记录来源':'补测上版选点' if k in extra else '本轮主表','R50 实读':o['reading'],'R51 实读':vals,'数值相同':same,'初始 RGBA 相同':status['initial'],'正视或横看 RGBA 相同':status.get('front'),'侧视或沿轴 RGBA 相同':status.get('side'),'转回 RGBA 相同':status.get('back'),'核验结果':ok})
 summary=dict(previous=prior['digest'],current=DIGEST,keys=len(out),additional_cases=len(extra),equal_rgba=equal,correct_values=sum(v['数值相同'] for v in out),issues=bad)
 output('同点序补齐后与R50比对.csv',out)
 (RUN/'same-points-summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2))
 print(summary,flush=True)
 input_sha()
if __name__=='__main__':main()
