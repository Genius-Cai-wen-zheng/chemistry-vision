"""Quick read-only check of completed records."""
from pathlib import Path
import json
import collections
for filename in sorted(Path('full').glob('*.jsonl')):
    raw=filename.read_bytes().split(b'\n')[:-1]
    data=[json.loads(x)for x in raw if x.strip()]
    if not data:continue
    frames=[f for row in data for f in row['frames']]
    seconds=sum(x['seconds'] for x in data)
    print(filename.stem,'models',len(data),'/ 438','last',data[-1]['id'],'seconds',round(seconds),'recent average',round(sum(x['seconds']for x in data[-25:])/min(25,len(data)),2))
    print('rays',sum(f['n']for f in frames),'raw',sum(f['raw']for f in frames),'far',sum(f['far']for f in frames),
        'multi sphere',sum(f['pick']['spheres']>1 for f in frames),'nearer sphere',sum(f['pick']['expected']!=f['pick']['centre'] for f in frames),
        'issues',[(row['id'],row['issues']) for row in data if row['issues']])
    pairs=[p for f in frames for p in f['rodTap']['pairs']]
    colours=[p for f in frames for p in f['colour']]
    print('occluded pairs',sum(p['pass'] for p in pairs),'of',len(pairs),'colour points',sum(p['clear'] for p in colours),'of',len(colours),
          'colour exceptions',[(r['id'],j,p['xy'])for r in data for j,f in enumerate(r['frames'])for p in f['colour'] if not p['clear']][:5])
