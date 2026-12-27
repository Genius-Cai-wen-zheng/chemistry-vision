"""Restore the 15 distinct classroom modules from the named private ZIP into an empty working folder."""
from pathlib import Path
from zipfile import ZipFile
import base64,json,shutil,sys
from export import sha,read,digest,need
from kit_pages import parse

def restore(archive,run,current):
 reference=archive/'classroom';group=run/'classroom'
 delta=read(reference/'delta.json');need(sha(current)==delta['new'],'随堂 ZIP 版本不符')
 meta=read(reference/'materials/export.json');out=group/'materials/fixtures';out.mkdir(parents=True)
 shutil.copyfile(reference/'materials/export.json',out.parent/'export.json')
 for name in ['delta.json','b43ef807/evidence.json']:
  (group/name).parent.mkdir(parents=True,exist_ok=True)
  shutil.copyfile(reference/name,group/name)
 expected={f'V{n:02d}.html' for n in range(1,16)}
 with ZipFile(current)as z:
  dk=parse(z.read('课件/互动课件.html'),'<script id="source" type="application/json">')
  head,tail=(base64.b64decode(x,validate=True)for x in dk['template'])
  for k,row in meta['materials'].items():
   if k in delta['scripts']:b=z.read(delta['scripts'][k]['file'])
   else:b=head+base64.b64decode(dk['entries'][delta['inline'][k]['entry']],validate=True)+tail
   need(row['file'] in expected and row['sha256']==digest(b),'随堂资源不符 '+k)
   expected.remove(row['file']);(out/row['file']).write_bytes(b)
 need(not expected,'文件不完整');print('已由随堂包还原并核实 15 项。')
if __name__=='__main__':restore(*(Path(a)for a in sys.argv[1:]))
