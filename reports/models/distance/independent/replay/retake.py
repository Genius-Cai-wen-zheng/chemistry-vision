"""Re-run setup exceptions with stable real Playwright button presses. Preserve the original run."""
from bulk import *
from pending import decoded
from collections import Counter
def examine(t,k):
 out={'key':k,'retake':True};m=instance(k);trials=[]
 for ids,how in possible(m)[:5]:
  t.set(k);stable(t,260)
  if t.live('clearPick'):t.act('clearPick')
  if t.proj()!='orthographic':t.act('mv:projection',170)
  if 'chosen' not in t.g.locator('[data-act="mv:measure"]').first.get_attribute('class'):t.act('mv:measure',170)
  stable(t,180)
  before=t.g.evaluate("()=>audit.read(document.querySelector('#scene0>canvas:not(.overlay)'))")
  assert before['proj']=='orthographic'
  xy=points(m,before)[np.array(ids)-1]
  for i,(x,y) in enumerate(xy):
   t.tap(x,y)
   if i==1:two=t.g.evaluate("()=>bulk.text()")
  txt=t.g.evaluate("()=>bulk.text()")
  trials.append({'asked':ids,'mode':how,'xy':np.round(xy,2).tolist(),'read':txt})
  if [int(v) for v in re.findall(r'#(\d+)',txt)][:len(ids)]==ids:break
 out.update(before=before,asked=ids,two=two,trials=trials,initial=frame(t,None))
 if len(ids)==3 and all(out['initial']['buttons']):
  for d in ['front','side','back']:
   t.act('angleLook:'+d,120);out[d]=t.g.evaluate("d=>bulk.capture(d!=='back')",d)
 elif len(ids)==3:out['exception']='missing controls'
 out['faults']=checks(out,m);out['errors']=t.err.copy();t.err.clear()
 if out['errors']:out['faults'].append('runtime error')
 return out
def save(rows,where,meta):
 with gzip.open(where,'wt',encoding='utf-8',compresslevel=6) as fp:
  for x in [meta,*rows]:fp.write(json.dumps(x,ensure_ascii=False,separators=(',',':'),default=float)+'\n')
def run():
 input_sha()
 source=list(decoded(RUN/'bulk.jsonl.gz'));wanted=list(dict.fromkeys([r['key'] for r in source if r['faults']]))
 expected=[k for k,v in A.items() if v['kind']!='compare']
 wanted.extend(k for k in expected if k not in {r['key'] for r in source})
 assert len(set(wanted))==len(wanted)
 print('replaying',len(wanted),wanted)
 rows=[]
 with gzip.open(RUN/'bulk.jsonl.gz','rt') as fp:meta=json.loads(next(fp))
 if wanted:
  with sync_playwright() as p:
   t=Device(p,1180,674,touch=False)
   try:
    t.g.emulate_media(reduced_motion='reduce');t.g.evaluate((P/'bulk.js').read_text())
    for k in wanted:
     r=examine(t,k);rows.append(r);print(k,r['faults'],r.get('two','')[-75:]);t.screen('retake-'+k.split('/')[-1])
   finally:t.close()
 save(rows,RUN/'retake.jsonl.gz',dict(meta,keys=len(rows),retake=True))
 final={r['key']:r for r in source+rows};final=[final[k] for k in expected]
 save(final,RUN/'all.jsonl.gz',dict(meta,keys=len(final),retake=wanted))
 print('outstanding',[(r['key'],r['faults']) for r in final if r['faults']])
if __name__=='__main__':run()
