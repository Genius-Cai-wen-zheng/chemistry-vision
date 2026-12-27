import json,base64,hashlib,re,struct,sys
from pathlib import Path
from collections import Counter
import numpy as np
from scipy.spatial.transform import Rotation as R
def sha(raw):return hashlib.sha256(raw).hexdigest()
page=Path(sys.argv[1]) if len(sys.argv)>1 else Path('output/Rotation-check.html')
data=page.read_bytes()
bundle=json.loads(data.split(b'id="evidence">',1)[1].split(b'</script>',1)[0])
db=Path('dist/data')
catalog={r['id']:r for r in json.loads((db/'library.json').read_bytes())['assets']if r['kind']in('mol','solid')}
models=json.loads((db/'models.json').read_bytes())
logs=[p for p in Path('work').glob('*/*/observations.json')if p.is_file() and sha(p.read_bytes())==bundle['trace']]
orig={r['id']:r for r in json.loads(logs[0].read_bytes())['assets']}if logs else {}
rows={r['id']:r for r in bundle['rows']};assert set(rows)==set(catalog) and len(rows)==438
records=[];issues=[];meta=[]
stats={'html':sha(data),'trace':str(logs[0])if logs else None,'catalogIdentical':sha((db/'library.json').read_bytes())==bundle['source'],'packets':0,'triangles':0,'spheres':0,'atoms':0,'molecules':0,'bonds':0,'angles':0,'clips':0,'embeddedClips':0,'auditedFrames':0,'geometryEqual':0,'noteEqual':0,'modelFileDigest':sha((db/'models.json').read_bytes()),'modelGeometries':{}}
def box(v,tag):
 j=v.index(tag); size=int.from_bytes(v[j-4:j],'big')
 assert j>=4 and size>=8
 return v[j+4:j+size-4]
def words(v):return np.frombuffer(v,'>u4')
def packets(v,r):
 moov=box(v,b'moov');trak=box(moov,b'trak');mdia=box(trak,b'mdia')
 stbl=box(box(mdia,b'minf'),b'stbl')
 ts=words(box(mdia,b'mdhd'))[3]
 ticks=words(box(stbl,b'stts'));assert len(ticks)==4 and ticks[2]==192 and ticks[3]*24==ts
 keys=words(box(stbl,b'stss'))[2:]
 ctts=words(box(stbl,b'ctts'))[2:].reshape(-1,2)
 dt=np.repeat(ctts[:,1],ctts[:,0])
 idx=(np.arange(192)*ticks[3]+dt-dt[0])*24/ts
 assert list(sorted(idx))==list(range(192))
 sizes=words(box(stbl,b'stsz'))[3:].astype('i8')
 offsets=words(box(stbl,b'stco'))[2:]
 chunks=words(box(stbl,b'stsc'))[2:].reshape(-1,3);i=0
 for ix,pos in enumerate(offsets):
  assert pos==offsets[0]+sizes[:i].sum();i+=int(chunks[chunks[:,0]<=ix+1][-1,1])
 assert i==192
 s=r['stream']
 assert offsets[0]==s['start']
 assert s['start']+sizes.sum()==len(v)
 desc=box(box(stbl,b'stsd'),b'avcC');assert desc==v[s['config']:s['config']+s['size']]
 seq=base64.b64decode(s['seq'])
 expected=b''.join(struct.pack('<IB',int(sz)+(0x80000000 if i+1 in keys else 0),int(idx[i]))for i,sz in enumerate(sizes))
 assert seq==expected
 stats['packets']+=len(idx)
for k,r in rows.items():
 try:
  m=models[k];a=catalog[k];key=a['key'];raw=base64.b64decode(r['prefix'])+base64.b64decode(bundle['bin']);assert sha(raw)==r['glb'] and raw==(db/'media'/(key+'.glb')).read_bytes()
  g=json.loads(raw[20:20+int.from_bytes(raw[12:16],'little')]);root=g['nodes'][0]
  assert not(g.keys() & {'images','textures','animations','skins','cameras','extensionsRequired'})
  assert 'uri'not in g['buffers'][0] and set(g['scenes'][g['scene']]['nodes'])=={0} and len(g['nodes'])==len(root['children'])+1
  assert abs(np.linalg.norm(root['rotation'])-1)<1e-7
  assert not set(root.keys())&{'translation','scale','matrix'}
  children=[g['nodes'][i]for i in root['children']]
  assert all(min(q['scale'])>0 for q in children)
  spheres=[q for q in children if g['meshes'][q['mesh']]['name'].startswith('sphere#')]
  assert len(spheres)==r['spheres']==len(m['positions'])
  assert all(n['name']==f'{mark[0]} {i}'for i,(n,mark)in enumerate(zip(spheres,m['positions']),1))
  ntri=sum(g['accessors'][prim['indices']]['count']//3 for node in children for prim in g['meshes'][node['mesh']]['primitives'])
  assert ntri==r['triangles'];stats['triangles']+=ntri;stats['spheres']+=len(spheres)
  cfg=g['asset']['extras']
  if not(cfg['label']==m['name']==r['name'] and cfg['formula']==m['formula']==r['formula'] and cfg['textbook']==r['source']==a['source']):meta.append((k,cfg['textbook'],r['source'],a['source']))
  assert m['guide']==r['guide'] and m['source']==r['credit']
  assert m==r['geometry']
  stats['geometryEqual']+=1
  assert r['note']==(m.get('conventions') or ' '.join(t for t in [m.get('note'),m.get('meaning')]if t))
  stats['noteEqual']+=1
  stats['modelGeometries'][m['model']]=1+stats['modelGeometries'].get(m['model'],0)
  coords=np.array([n['translation'] for n in spheres])
  modelPos=np.array([p[1:]for p in m['positions']])
  delta=np.max(np.abs((coords-coords.mean(0))-(modelPos-modelPos.mean(0))))
  assert delta<1e-6,(k,delta)
  radius=np.max(np.linalg.norm(coords,axis=1)+[n['scale'][0]for n in spheres])
  assert abs(radius-r['radius'])<1e-8
  if k.startswith('lab/mol/'):
   stats['molecules']+=1;stats['atoms']+=len(spheres)
   formula=Counter({symbol:int(num or 1)for symbol,num in re.findall(r'([A-Z][a-z]?)([0-9]*)',r['formula'])})
   atoms=Counter(n['name'].split()[0]for n in spheres)
   assert atoms==formula,(k,formula,atoms)
   for i,j,order,pm in m['bonds']:
    assert abs(np.linalg.norm(coords[i-1]-coords[j-1])*100-pm)<.000501
    stats['bonds']+=1
   for i,j,l,deg in m['angles']:
    a,b=coords[i-1]-coords[j-1],coords[l-1]-coords[j-1]
    assert abs(np.degrees(np.arctan2(np.linalg.norm(np.cross(a,b)),a@b))-deg)<.00051
    stats['angles']+=1
  v=(db/'media'/(key+'.mp4')).read_bytes()
  assert sha(v)==r['mp4'];packets(v,r)
  stats['clips']+=1
  if r.get('video'):
   assert v==base64.b64decode(r['video']);stats['embeddedClips']+=1
  if orig:
   t=orig[k]
   assert t['mp4']==r['mp4'] and t['glb']==r['glb'] and len(t['frameScores'])==192
   assert [round(v*1e6)for v in t['frameScores']]==r['tube']
   assert [[i,j] for i,j in enumerate(t['bestFrames'])if i!=j]==r['others']
   stats['auditedFrames']+=192
  records.append([k,str(round(float(delta),12))])
 except Exception as e:
  import traceback
  issues.append([k,repr(e),traceback.extract_tb(e.__traceback__)[-1].lineno])
stats.update(ok=len(records),issues=len(issues),metadata=len(meta))
report={'summary':stats,'issues':issues,'metadata':meta,'checked':records}
print(stats,issues[:8],meta[:4])
Path('work/rot-independent/header-'+stats['html'][:8]+'.json').write_text(json.dumps(report,ensure_ascii=False,indent=1))
