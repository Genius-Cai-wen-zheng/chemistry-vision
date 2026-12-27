"""Render isolated, reusable 3D illustrations for classroom presentations."""
from tools.screens import *
import json,sys,base64,subprocess,io,hashlib
data=Path('dist/data');lib=json.loads((data/'library.json').read_text())
compiled=Path('work/build/paint3d.js')
subprocess.run(['node_modules/.bin/esbuild','tools/paint3d.js','--bundle','--outfile='+str(compiled)],check=True)
out=Path('work/modelplates');out.mkdir(exist_ok=True)
def load(c):return Image.open(data/'media'/(c['key']+'.webp')).convert('RGBA')
def write_comparison(a):
 variants=[load(next(m for m in lib['assets'] if m['id']==x))for x in a['parts']]
 layer=Image.new('RGBA',(2600,1210))
 for i,img in enumerate(variants):
  img.thumbnail((1240,1180),Image.Resampling.LANCZOS)
  layer.alpha_composite(img,(650+i*1300-img.width//2,605-img.height//2))
 layer.save(data/'media'/(a['key']+'.webp'),quality=95,method=3)
def valid(a):
 im=load(a)
 assert im.getchannel('A').getextrema()==(0,255) or a['kind']=='cloud'
 l,t,r,b=im.getbbox()
 if a['kind']!='cloud':assert min(l,t,im.width-r,im.height-b)>=10,(a['id'],im.size,(l,t,r,b))
 assert max(im.size)>=1450
 im.thumbnail((226,158))
 return im
with sync_playwright() as p:
 b=launch(p);t=page(b);t.set_content('<!doctype html><title>Model rendering</title>')
 t.add_script_tag(path=str(compiled))
 tray=[]
 for i,a in enumerate(z for z in lib['assets'] if z['kind'] in ('mol','solid','cloud','compare')):
  path=data/'media'/(a['key']+'.webp')
  if not path.is_file() or '--all' in sys.argv or any(q in a['id'].split('/') for q in sys.argv[1:]):
   if a['kind']=='compare':write_comparison(a)
   else:path.write_bytes(base64.b64decode(t.evaluate('spec=>paint(spec)',{'key':a['id'].split('/')[-1]})))
  tray.append((a['id'],valid(a)))
  if i%30==0:print(i,a['id'],flush=True)
 b.close()
from PIL import ImageDraw
for k in range(0,len(tray),30):
 sheet=Image.new("RGB",(1150,6*188),"#dfe7ed");g=ImageDraw.Draw(sheet)
 for m,(key,tile)in enumerate(tray[k:k+30]):
  i=m%5*230;j=m//5*188
  sheet.paste(tile,(i+(230-tile.width)//2,j+8+(160-tile.height)//2),tile)
  g.text((i+3,j+167),key,fill='#233944')
 sheet.save(out/f'{k//30}.jpg',quality=96)
print(len(tray),'3D images')

