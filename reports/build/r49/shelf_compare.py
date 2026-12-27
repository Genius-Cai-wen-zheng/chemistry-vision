"""Read the two archives. Only allow the full application stamp and its checksum to change."""
from pathlib import Path
import sys,hashlib,zipfile,json
a,b=map(Path,sys.argv[1:])
first='228b2e9e54286732'
last='5771071e03461383'
def sha(data):return hashlib.sha256(data).hexdigest()
def compare(x,y,n):
 if x==y:return 'equal'
 s,t=first.encode(),last.encode()
 assert n.endswith(('.html','.json','.txt')),n
 if n=='catalog.json':
  oldSHA,newSHA=sha(originals[page]),sha(rebuild[page])
  assert json.loads(x)['sha256']==oldSHA and json.loads(y)['sha256']==newSHA
  assert x.replace(s,t).replace(oldSHA.encode(),newSHA.encode())==y
  return 'build + viewer sha256'
 assert s in x and x.replace(s,t)==y,n
 return f'build ×{x.count(s)}'
def catalog(z):
 records={n:z.read(n) for n in z.namelist()};assert len(records)==len(z.namelist())==446
 checks=records.pop('SHA256SUMS.txt')
 assert checks==''.join(f'{sha(v)}  {k}\n' for k,v in records.items()).encode()
 return records
archive='ChemistryVision-3D.zip'
page='ChemistryVision-3D.html'
with zipfile.ZipFile(a/archive) as old,zipfile.ZipFile(b/archive) as new:
 originals=catalog(old);rebuild=catalog(new)
 assert list(originals)==list(rebuild)
 assert originals[page]==(a/page).read_bytes() and rebuild[page]==(b/page).read_bytes()
 diffs={name:compare(originals[name],rebuild[name],name) for name in originals if originals[name]!=rebuild[name]}
 assert sum(n.endswith('.glb')for n in originals)==438
 print(json.dumps(dict(original=sha((a/archive).read_bytes()),updated=sha((b/archive).read_bytes()),oldHTML=sha(originals[page]),newHTML=sha(rebuild[page]),unchanged=len(originals)-len(diffs),changed=diffs,checksumLists='both validated'),indent=1,ensure_ascii=False))
