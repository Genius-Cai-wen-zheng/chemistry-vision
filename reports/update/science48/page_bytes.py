"""Bind the unpacked WEBP files used by the index reader to the versioned JS payloads."""
from pathlib import Path
from release_check import read,sha,now
import base64,hashlib,json,lzma,re,sys
def inspect(out,repo):
 refs={l[66:]:l[:64]for l in lzma.open(out/'dist.sha256.xz','rt').read().splitlines()}
 raw=repo/'dist';q=dict(start=now(),script=sha(Path(__file__)),pages={},failures=[])
 for name,h in refs.items():
  m=re.fullmatch(r'pages/(\d+)/(\d+)[.]js',name)
  if not m:continue
  key='/'.join(m.groups());p=raw/name;v=p.with_suffix('.webp')
  text=p.read_text().strip();a,b=json.loads('['+text.removeprefix('window.chemPage(').removesuffix(');')+']')
  body=base64.b64decode(b.partition(',')[2],validate=True);u=hashlib.sha256(body).hexdigest()
  ok=a==key and sha(p)==h and v.is_file() and u==sha(v) and b.startswith('data:image/webp;base64,')
  q['pages'][key]=dict(js=h,decoded=u,bytes=len(body),matches=ok)
  if not ok:q['failures'].append(name)
 q['finish']=now();(out/'page-bytes.json').write_text(json.dumps(q,ensure_ascii=False,indent=1)+'\n')
 print('本地页图和发行载荷对应',len(q['pages']),'异常',q['failures'][:10])
 if len(q['pages'])!=778 or q['failures']:raise SystemExit(1)
if __name__=='__main__':inspect(Path(sys.argv[1]),Path(sys.argv[2]))
