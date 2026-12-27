"""Check that the Linux runtime *in the candidate distribution* exports identical HTML."""
from pathlib import Path
from types import SimpleNamespace
import asyncio,sys,tempfile
from export import export,need,sha,read,save,now

async def run(folder,project,repo):
 folder=folder.resolve();project=project.resolve();repo=repo.resolve()
 meta=read(folder/'new/export.json');dist=repo/'distribution.json';snapshot=read(folder/'manifest-comparison.json')['candidate']
 need(sha(dist)==snapshot['distribution'],'候选发布清单已变')
 client=repo/'runtime/linux-amd64/chemview'
 need(sha(client)==snapshot['packagedLinux']==read(dist)['binaries']['linux-amd64'],'Linux 服务校验失败')
 with tempfile.TemporaryDirectory(dir=folder)as t:
  root=Path(t);(root/'work').mkdir()
  for key,src in [('dist',project/'dist'),('work/build',project/'work/build'),('work/chemview',client)]:
   (root/key).symlink_to(src,target_is_directory=src.is_dir())
  o=SimpleNamespace(project=root,build=meta['stamp']['build'],out=root/'check',label='runtime/linux-amd64/chemview')
  await export(o)
  res=read(o.out/'export.json')
  res['verification']=dict(script=sha(Path(__file__)),releaseManifest=sha(dist),serviceFile=o.label,comparedHost=meta['files']['work/chemview'],
           sameOutput=res['materials']==meta['materials'],sameSources=res['sources']==meta['sources'])
  save(folder/'new/linux-runtime.json',res)
  need(res['verification']['sameOutput']and res['verification']['sameSources'],'发行程序导出不一致')
  print('发行 Linux 独立服务导出三个 HTML 均一致')
if __name__=='__main__':asyncio.run(run(*(Path(s)for s in sys.argv[1:])))
