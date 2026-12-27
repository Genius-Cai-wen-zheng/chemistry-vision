"""Generate small preview renditions locally for the touch thumbnail gallery."""
from pathlib import Path
from PIL import Image
from multiprocessing import Pool
import json
def thumbnail(a):
 stem=Path('dist/data/media')/(a['key'])
 picture=stem.with_suffix('.webp')
 small=stem.with_suffix('.thumb.webp')
 if small.is_file() and picture.is_file() and picture.stat().st_mtime<small.stat().st_mtime:return 0
 with Image.open(picture)as img:
  img.thumbnail((548,288),Image.Resampling.LANCZOS)
  img.save(small,quality=89,method=4,exact=True)
 return 1
if __name__=='__main__':
 with Pool(2) as pool:print('Thumbnails generated',sum(pool.imap_unordered(thumbnail,json.load(open('dist/data/library.json'))['assets'])))

