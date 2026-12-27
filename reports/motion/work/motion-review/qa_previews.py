from PIL import Image
from pathlib import Path
import json,sys
from decode import data,folder
for slug,a,k,m,f in data():
 if len(sys.argv)>1 and slug not in sys.argv[1:]:continue
 count=a['stepCount'];base=Path('dist/data/media')/k
 stepfiles=[Path(str(base)+'.s%02d.webp'%j)for j in range(1,count+1)]
 mid=stepfiles[count//2]
 def show(name,path,size):
  im=Image.open(path).convert('RGB');im.thumbnail(size, Image.Resampling.LANCZOS)
  im.save(folder/(slug+'-'+name+'.jpg'),quality=95)
 show('still',mid,(890,690));show('movie',folder/(slug+'-2.png'),(890,530))
 show('study',folder/(slug+'-interactive.png'),(895,600));show('stock',folder/(slug+'-library.png'),(895,600))
 canvas=Image.new('RGB',(3*326,((count+2)//3)*280),'#cdd4d4')
 for i,path in enumerate(stepfiles):
  im=Image.open(path).convert('RGB');im.thumbnail((324,278),Image.Resampling.LANCZOS);canvas.paste(im,(i%3*326,i//3*280+(278-im.height)//2))
 canvas.save(folder/(slug+'-steps.jpg'),quality=95)
