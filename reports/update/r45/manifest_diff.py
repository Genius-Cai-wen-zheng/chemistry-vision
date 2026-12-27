"""Independently compare release manifests and the actual archives relevant to this scope."""
import gzip,io,json,sys,re
from pathlib import Path
from zipfile import ZipFile
from export import read,sha,digest,decode,need,save,now,IDS

ARCHIVES=['viewer-01','viewer-02','media-json-01','pages-1-01','pages-3-01']
def read_manifest(repo,folder):
 f=repo/'distribution.json';m=read(f);d=read(folder/'export.json')
 result=dict(distribution=sha(f),packagedLinux=m['binaries']['linux-amd64'],testedHost=d['files']['work/chemview'],
        build=d['stamp']['build'],archives={},sampled={},pages={},counts={k:len(m[k])for k in ('files','payload','binaries')})
 (folder/'distribution.json.gz').write_bytes(gzip.compress(f.read_bytes(),compresslevel=2,mtime=0))
 required={k[5:]:v for k,v in d['files'].items()if k.startswith('dist/')and not k.startswith('dist/pages/')}
 src={s['file'][5:].replace('.webp','.js'):s for s in d['sources'].values()}
 nav=None
 for tag in ARCHIVES:
  key='payload/'+tag+'.zip';f=repo/key
  h=sha(f);need(m['payload'][key]==h,'压缩分卷指纹不同 '+key)
  with ZipFile(f)as z:
   result['archives'][key]=dict(sha256=h,memberCount=len(z.namelist()))
   for path in z.namelist():
    if path not in required and path not in src:continue
    b=z.read(path);need(digest(b)==m['files'][path],'发行清单不同 '+path)
    if path in src:
     key=src[path];raw=b.decode().strip();need(raw.startswith('window.chemPage(')and raw.endswith(');'),'页图格式错误')
     k,u=json.loads('['+raw[len('window.chemPage('):-2]+']')
     need('pages/'+k+'.js'==path and digest(decode(u))==key['sha256'],'实际图像与输入不符')
     result['pages'][path]=dict(wrapperSHA=digest(b),decodedWebpSHA=key['sha256'],pdf=key['pdf'],paper=key['paper'])
    else:
     need(digest(b)==required[path],'发布内容与导出使用的文件不同 '+path)
     result['sampled'][path]=digest(b)
    if path=='data/library.json':nav=json.loads(b)
 need(set(result['sampled'])==set(required) and set(result['pages'])==set(src),'分卷材料不齐')
 return m,result,nav

def delta(u,v):return {k:dict(before=u.get(k),after=v.get(k))for k in sorted(u.keys()|v.keys())if u.get(k)!=v.get(k)}
def run(root,before,after):
 result={'started':now(),'script':sha(Path(__file__))}
 a,result['original'],x=read_manifest(before,root/'old')
 b,result['candidate'],y=read_manifest(after,root/'new')
 result['difference']={k:delta(a[k],b[k])for k in ['files','payload','binaries']}
 left={q['id']:q for q in x.pop('assets')};right={q['id']:q for q in y.pop('assets')}
 need(left.keys()==right.keys(),'资源 ID 变化')
 result['otherTopKeys']=[k for k in sorted(x.keys()|y.keys())if x.get(k)!=y.get(k)]
 result['libraryChanges']={k:delta(v,right[k])for k,v in left.items() if right[k]!=v}
 result['finished']=now();save(root/'manifest-comparison.json',result)
 print('清单差异', {k:len(v)for k,v in result['difference'].items()})
 print('资源差异',list(result['libraryChanges']),'其他',result['otherTopKeys'])
 need(set(result['difference']['files'])=={'app.js','data/library.json','data/chemistry.sqlite'} and not result['difference']['binaries'],'发布内容另有变化')
 need(set(result['libraryChanges'])==set(IDS),'教材资源元数据超出预期')
if __name__=='__main__':run(*(Path(t)for t in sys.argv[1:]))
