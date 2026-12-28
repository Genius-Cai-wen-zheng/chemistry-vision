"""The two end-on silhouettes of acetylene coincide. Determine which hydrogen is in front by a fresh trusted centre pick with unchanged orientation."""
from focus_cases import *
from check_focus import prompt
from pending import decoded
def run(t):
 k='mol/C2H2';row=next(v for v in decoded(RUN/'all.jsonl.gz') if v['key']==k)
 ids=row['asked'];assert ids==[2,1,3]
 t.g.emulate_media(reduced_motion='reduce');t.g.evaluate((P/'bulk.js').read_text())
 start(t,k);picked=pick(t,k,ids)
 seq=[]
 def take(tag):
  stable(t,115);x=t.snap();v=t.g.evaluate("()=>bulk.capture(false)");seq.append(dict(tag=tag,snapshot=x,rgba=v['sha']))
  print(tag,x['txt'].split('自动旋转')[0][-100:].replace('\n',' '),v['sha'][:10],flush=True)
  save(trim(seq),RUN/'axis-depth.jsonl.gz',t.meta)
  t.screen('axis-'+tag);return x
 a=take('initial');t.act('angleLook:front');f=take('horizontal');t.act('angleLook:side');s=take('along-axis')
 x,y,w,h=s['models'][0]['box'];t.tap(x+w/2,y+h/2);q=take('new-pick')
 correct='H·#4' in prompt(q)
 checks=dict(initial=seq[0]['rgba']==row['initial']['sha'],front=seq[1]['rgba']==row['front']['sha'],side=seq[2]['rgba']==row['side']['sha'],canvas_unchanged=seq[2]['rgba']==seq[3]['rgba'],picked_H4=correct,no_ring_before=not any(a[0]=='arc' for a in s['ink'][0][2]),trusted=any(e[0]=='pointerdown' and e[-1] and e[4]=='CANVAS' for e in q['events']),ids=ids,errors=t.err)
 print(checks);(RUN/'axis-depth-summary.json').write_text(json.dumps(checks,ensure_ascii=False,indent=2))
if __name__=='__main__':
 input_sha()
 with sync_playwright() as p:
  t=Device(p,1180,674,touch=False)
  try:run(t)
  finally:t.close()
