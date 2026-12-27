"""Byte-level comparison of two read-only classroom packages. Preserve separate outcomes."""
from pathlib import Path
from argparse import ArgumentParser
from zipfile import ZipFile
import json
from audit import file_sha,sha,payload,need

def compare(first,second,dest):
 with ZipFile(first)as a,ZipFile(second)as b:
  path='演示/01-氯化银沉淀.html'
  all_names=sorted(set(a.namelist())|set(b.namelist()))
  table={k:[sha(z.read(k))if k in z.namelist()else None for z in [a,b]]for k in all_names}
  changed=[k for k,v in table.items()if v[0]!=v[1]]
  docs=[json.loads(z.read('课堂索引.json'))for z in (a,b)]
  old,new=[payload(z.read(path),'visual-data')for z in (a,b)]
  oldimages=old['images'];newimages=new['images']
  def shell(z):
   raw=z.read(path).decode()
   return raw.split('<script id="visual-data"',1)[0]+raw.split('<script id="visual-data"',1)[1].split('</script>',1)[1]
  r=dict(beforeSHA=file_sha(first),afterSHA=file_sha(second),beforeBuild=docs[0]['version'],afterBuild=docs[1]['version'],
         unionCount=len(all_names),changed=changed,sameCount=len(all_names)-len(changed),unchangedLesson=not any(k.startswith('课件/')for k in changed),
         unchangedGLB=not any(k.endswith('.glb')for k in changed),
         allGLB=sum(k.endswith('.glb')for k in table),
         ionImages=[list(oldimages),list(newimages)],same61=oldimages['B1-P61']==newimages['B1-P61'],
         sameSteps=old['states']==new['states'],sameShell=shell(a)==shell(b),
         sameOtherEntries=docs[0]['entries'][1:]==docs[1]['entries'][1:],
         ionMetadata={k:[old['asset'].get(k),new['asset'].get(k)]for k in set(old['asset'])|set(new['asset']) if old['asset'].get(k)!=new['asset'].get(k)},
         files=table)
  dest.write_text(json.dumps(r,ensure_ascii=False,indent=1)+'\n',encoding='utf8')
  print('比较',r['unionCount'],'项，改动',len(changed),'，原有 61 页保留',r['same61'])
  need(r['same61'] and r['sameOtherEntries']and r['sameSteps']and r['unchangedGLB']and r['unchangedLesson'],'有超出增补页图的变化，须独立核对。')
if __name__=='__main__':
 p=ArgumentParser();p.add_argument('old',type=Path);p.add_argument('new',type=Path);p.add_argument('output',type=Path)
 o=p.parse_args();compare(o.old,o.new,o.output)
