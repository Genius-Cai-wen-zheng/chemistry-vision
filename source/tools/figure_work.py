"""Review sheets for the figure bank; rectangles stored in page coordinates."""
from PIL import Image,ImageFont,ImageDraw
import io,math,sys,re,os,json,collections
from pathlib import Path
import numpy as np
d=Path('work/figs');d.mkdir(exist_ok=True)
src=json.load(open('tools/caption_base.json'))
def font(n):
 return ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',n,index=2)
def sort_key(p):return [int(i) for i in p.split('/')]
def image(p):return Image.open('dist/pages/'+p+'.webp').convert('RGB')
def cuts(p):
 # Physical reading order: top-to-bottom caption baselines then left-to-right.
 # A caption is usually below its picture or above its table.
 return sorted(src[p],key=lambda v:(round(v[3]*85),v[2]))
def pages(b):return [p for p in sorted(src,key=sort_key)if p[0]==str(b)]
def grid(b):
 ps=pages(b)
 for start in range(0,len(ps),12):
  sheet=Image.new('RGB',(4*340,3*468),'#edf4f6')
  for j,p in enumerate(ps[start:start+12]):
   x,y=(j%4)*340+21,(j//4)*468+25
   im=image(p)
   im=im.resize((300,420),Image.Resampling.LANCZOS)
   sheet.paste(im,(x,y))
   g=ImageDraw.Draw(sheet,'RGBA')
   for t in range(10,100,10):
    g.line((x+t*3,y,x+t*3,y+420),fill=(0,130,155,62),width=1)
    g.line((x,y+t*4.2,x+300,y+t*4.2),fill=(0,130,155,62),width=1)
    g.text((x+t*3,y+420),str(t),anchor='mt',font=font(11),fill='#07718b')
    g.text((x-3,y+t*4.2),str(t),anchor='rm',font=font(11),fill='#07718b')
   g.text((x,y-22),p+'　'+'  '.join(str(i+1)+' '+z[0]for i,z in enumerate(cuts(p))),fill='#153443',font=font(13))
   for i,(n,c,u,v,*_) in enumerate(cuts(p),1):
    a=x+300*u-7;h=y+420*v+2
    g.ellipse((a-5,h-5,a+5,h+5),fill=(178,3,75,207))
    g.text((a,h),str(i),font=font(10),fill='white',anchor='mm')
  sheet.save(d/f'B{b}-{start//12}.jpg',quality=95)
if __name__=='__main__':
 for b in map(int,sys.argv[1:]):grid(b)

