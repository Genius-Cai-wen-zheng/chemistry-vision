"""Freeze or restore only the six integrity-checked local files, without downloading any data."""
from pathlib import Path
import argparse,io,sys,tarfile,gzip,shutil
from export import read,sha,digest,need

def collect(folder):
 out={}
 for mode in ('old','new'):
  inp=read(folder/mode/'export.json')
  for mat in inp['materials'].values():
   name=mat['file']
   need(name in ('V01.html','V02.html','V03.html'),'未知样本文件')
   out[mode+'/fixtures/'+name]=mat['sha256']
 need(len(out)==6,'导出文件不全')
 return out

def run(folder,action,dest=None):
 archive=folder/'fixtures.tar.xz'
 rows=collect(folder)
 if action=='freeze':
  need(not archive.exists(),'快照已存在，避免覆盖')
  with tarfile.open(archive,'x:xz',preset=5) as tf:
   for name,h in rows.items():
    b=(folder/name).read_bytes();need(digest(b)==h,'样本已变')
    info=tarfile.TarInfo(name);info.size=len(b);info.mode=0o600;info.mtime=0
    tf.addfile(info,io.BytesIO(b))
 if action=='restore':
  need(dest is not None and not dest.exists(),'输出目录必须是新目录')
  dest.mkdir(parents=True)
  for mode in ('old','new'):
   (dest/mode/'fixtures').mkdir(parents=True)
   shutil.copyfile(folder/mode/'export.json',dest/mode/'export.json')
   shutil.copyfile(folder/mode/'distribution.json.gz',dest/mode/'distribution.json.gz')
  shutil.copyfile(folder/'manifest-comparison.json',dest/'manifest-comparison.json')
 with tarfile.open(archive,'r:xz') as tf:
  files=tf.getmembers()
  need(len(files)==len(rows) and {e.name for e in files}==rows.keys(),'快照成员变更')
  for item in files:
   need(item.isreg() and item.size<20_000_000,'只允许普通 HTML 文件')
   b=tf.extractfile(item).read();need(digest(b)==rows[item.name],'快照 HTML 指纹不符')
   if action=='restore':(dest/item.name).write_bytes(b)
 cmp=read(folder/'manifest-comparison.json')
 for mode,label in (('old','original'),('new','candidate')):
  m=gzip.decompress((folder/mode/'distribution.json.gz').read_bytes())
  need(digest(m)==cmp[label]['distribution'],'发行清单快照变更')
 print('六份 HTML 和两版清单验证通过',sha(archive))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('action',choices=('freeze','restore','verify'));p.add_argument('folder',type=Path);p.add_argument('destination',type=Path,nargs='?')
 opts=p.parse_args();run(opts.folder,opts.action,opts.destination)
