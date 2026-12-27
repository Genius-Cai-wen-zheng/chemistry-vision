"""Match every named illustration to its actual public controls and source.
No independent claims about the chemistry. Read-only unless --write is given.
"""
from tools.states import batch,open_view,run,folder,data,items
from pathlib import Path
import json,sys,collections
out=Path('work/state-context');out.mkdir(exist_ok=True)
replay='''qs=>{
 const action='''+run+'''
 return qs.map(q=>{action("reset");let d=action(q);let title=document.querySelector(".x45-heading h2")?.textContent;
 return {question:d.question,source:d.source,explanation:d.explanation,caption:d.caption,title}})
}'''
errors=[];rows=[]
def observe(t,i,a):
 target=data/'media'/(a['key']+'.steps.json')
 steps=json.loads(target.read_text());open_view(t,a)
 frames=t.evaluate(replay,[v['input'] for v in steps])
 assert len(steps)==len(frames)
 issues=[]
 for j,(s,f)in enumerate(zip(steps,frames),1):
  source=f['source']or a['source']
  question=f['question']or a.get('question','')
  if source not in [a['source'],*a['additional']]:issues.append([a['id'],j,'source',source,a['source'],a['additional']])
  for k in ('caption','explanation'):
   if s.get(k,'')!=f[k]:issues.append([a['id'],j,k,s.get(k,''),f[k]])
  if f.get('title') and s.get('title') and s['title'].split()!=f['title'].split():
   issues.append([a['id'],j,'title',s['title'],f['title']])
  if '--write' not in sys.argv and (s.get('source')!=source or s.get('question')!=question):
   issues.append([a['id'],j,'metadata',s.get('source'),source,s.get('question'),question])
  s.update(source=source,question=question)
  rows.append([a['id'],j,source,source!=a['source'],question,f['explanation']])
 if issues:
  errors.extend(issues)
  print('REVIEW',a['id'],len(issues),str(issues[0])[:174],flush=True)
 elif '--write'in sys.argv:
  temp=out/target.name
  temp.write_text(json.dumps(steps,ensure_ascii=False,separators=(',',':')))
  if temp.read_bytes()!=target.read_bytes():temp.replace(target)
  else:temp.unlink()
 if i%40==0:print(i,len(rows),len(errors),flush=True)
 (out/'errors.json').write_text(json.dumps(errors,ensure_ascii=False,indent=1))
if __name__=='__main__':
 batch(observe)
 (out/'records.json').write_text(json.dumps(rows,ensure_ascii=False))
 print(dict(assets=len(set(x[0]for x in rows)),frames=len(rows),questions=sum(bool(x[4])for x in rows),sourceChanges=sum(x[3]for x in rows),issues=len(errors)))
 assert not errors
