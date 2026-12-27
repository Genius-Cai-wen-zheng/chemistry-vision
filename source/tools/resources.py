from structure import *
from pathlib import Path
import json,os,sys,hashlib,base64,concurrent.futures
root=Path('dist/pages')
def pagejs(b):
 for i in range(1,books[b]['pages']+1):
  f=root/str(b+1)/(str(i)+'.webp')
  out=f.with_suffix('.js')
  if not out.exists():out.write_bytes(b'window.chemPage("'+str(b+1).encode()+b'/'+str(i).encode()+b'","data:image/webp;base64,'+base64.b64encode(f.read_bytes())+b'");')
if __name__=='__main__':
 for b in range(5):pagejs(b)
