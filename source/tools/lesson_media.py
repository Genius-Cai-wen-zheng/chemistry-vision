"""Teaching assets chosen per teaching step. The first entry targets the opening question."""
from pathlib import Path
import json
plan={}
for line in Path('tools/lesson_media.txt').read_text().splitlines():
 if not line.strip():continue
 key,*slots=line.split()
 assert key not in plan
 rows=[]
 for s in slots:
  step,name=s.split('.',1)
  assert step in ['1','2','3']
  asset=name if name=='table' or '/' in name else f'explore/x{key[0]}-{name}'
  rows.append(dict(step=int(step),visual=asset))
 assert rows and len(rows)==len(set(x['visual'] for x in rows))
 plan[key]=rows
assert set(plan)==set(json.loads(Path('src/cards.json').read_text()))
Path('src/lesson_media.json').write_text(json.dumps(plan,ensure_ascii=False,separators=(',',':'))+'\n')
