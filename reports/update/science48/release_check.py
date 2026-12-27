"""Read an authorized project snapshot. Only the evidence directory is written."""
from pathlib import Path
from datetime import datetime,timezone
from collections import Counter
import json,hashlib,sys,lzma
RELEASE='cc62538037120c8681e8c8e237794395d85ba5dc77d09264c1f54ca90417f189'
STAMP=dict(version='1.0.0',build='228b2e9e54286732',sceneVersion='75ca6398b267311f')
def now():return datetime.now(timezone.utc).isoformat()
def sha(f):
 with open(f,'rb')as io:return hashlib.file_digest(io,'sha256').hexdigest()
def read(f):return json.loads(Path(f).read_bytes())
def inspect(out,repo,manifest,stage):
 out.mkdir(exist_ok=True,parents=True);dist=repo/'dist';mv=repo/'work/build/scene-version.json';stamp=read(mv)
 if sha(manifest)!=RELEASE or stamp!=STAMP:raise SystemExit('发行清单或构建戳与本轮不符')
 ref=read(manifest)['files'];obs={};sz=0;missing=[];changed=[]
 data=dict(start=now(),stage=stage,manifest=RELEASE,stamp=stamp,stampSHA=sha(mv),scriptSHA=sha(Path(__file__)),files=len(ref),entrySHA={})
 for k,h in sorted(ref.items()):
  f=dist/k
  if not f.is_file() or not f.resolve().is_relative_to(dist.resolve()):missing.append(k);continue
  obs[k]=sha(f);sz+=f.stat().st_size
  if obs[k]!=h:changed.append(k)
  if k in ('app.js','app.css','index.html','data/stage.html','data/library.json','data/models.json','data/chemistry.sqlite'):data['entrySHA'][k]=obs[k]
 inventory=''.join(v+'  '+k+'\n'for k,v in obs.items()).encode('utf8')
 if stage=='before':
  with lzma.open(out/'dist.sha256.xz','xb',preset=1)as stream:stream.write(inventory)
 if stage=='after'and lzma.open(out/'dist.sha256.xz').read()!=inventory:changed.append('与起始记录不符')
 extras=sorted(p.relative_to(dist).as_posix()for p in dist.rglob('*')if p.is_file() and p.relative_to(dist).as_posix()not in ref)
 data.update(inventorySHA=hashlib.sha256(inventory).hexdigest(),matched=len(ref)-len(missing)-len(changed),checkedBytes=sz,extraCount=len(extras),unlisted=extras[:25],missing=missing,changed=changed,finish=now())
 (out/('release-'+stage+'.json')).write_text(json.dumps(data,ensure_ascii=False,indent=1)+'\n')
 print(data['manifest'][:12],stage,'matched',data['matched'],'of',len(ref),'unlisted',len(extras),'unexpected',missing[:5],changed[:5],flush=True)
 if data['matched']!=17215 or read(mv)!=STAMP:raise SystemExit('发行字节或版本发生变化')
if __name__=='__main__':inspect(Path(sys.argv[1]),Path(sys.argv[2]),Path(sys.argv[3]),sys.argv[4])
