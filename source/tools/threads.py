from pathlib import Path
import json
data=json.loads(Path('dist/data/library.json').read_text())
assets={a['id']:a for a in data['assets']}
notes=Path('tools/path_notes.txt').read_text().strip().splitlines()
paths=[]
covered=set()
for raw in Path('tools/paths.txt').read_text().splitlines():
 if not raw:continue
 if '|' not in raw:group=raw;continue
 name,question,line=raw.split('|')
 ids=[];media=[]
 for item in line.split():
  lesson,visual=item.split(':')
  if '/' not in visual:visual='explore/x'+visual
  assert visual in assets,visual
  assert lesson in assets[visual]['lessons'], (lesson,visual,assets[visual]['lessons'])
  ids.append(lesson)
  media.append(visual)
  covered.add(lesson)
 for a,b in zip(ids,ids[1:]):
  assert any(a in l[:2]and b in l[:2] for l in json.loads(Path('src/links.json').read_text())),(a,b)
 paths.append(dict(summary=notes[len(paths)],group=group,title=name,question=question,ids=ids,visuals=media))
assert len(paths)==len(notes) and len(covered)==65
print(len(paths),len(covered),set(l['id']for l in data['lessons'])-covered)
Path('src/threads.json').write_text(json.dumps(paths,ensure_ascii=False,indent=2))

