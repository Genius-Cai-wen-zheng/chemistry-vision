# Compare independently predicted foreground atoms with colors of real
# overlapping rays, on both displayed mesh and decoded MP4. No product imports.
from pathlib import Path
import hashlib,base64,json,sys
import numpy as np
from scipy.spatial.transform import Rotation
from playwright.sync_api import sync_playwright
pg=Path(sys.argv[1]if len(sys.argv)>1 else 'output/Rotation-check.html').resolve()
html=pg.read_bytes(); sha=hashlib.sha256(html).hexdigest()
bundle=json.loads(html.split(b'id="evidence">',1)[1].split(b'</script>',1)[0])
rows={q['id']:q for q in bundle['rows']}
cat={q['id']:q for q in json.load(open('dist/data/library.json'))['assets']}
db=json.load(open('dist/data/models.json'))
out=Path('work/rot-independent')/('foreground-'+sha[:8]+'.json')
report=dict(html=sha,geometry=[],measurements=[],complete=False,errors=[])
def save():out.write_text(json.dumps(report,ensure_ascii=False,indent=1))
def inspect(k,i,imgs):
 r=rows[k]; glb=json.loads(base64.b64decode(r['prefix'])[20:]); sph=glb['nodes'][1:r['spheres']+1]; symbols=np.array([a['name'].split()[0]for a in sph])
 p=Rotation.from_quat(glb['nodes'][0]['rotation']).apply([n['translation']for n in sph])
 xyz=Rotation.from_rotvec([0,i*(np.pi/96),0]).apply(p)
 radius=np.array([n['scale'][0]for n in sph])
 eye=np.array([0,0,3.65*r['radius']]);F=96*np.sqrt(3.65**2-1)/1.078
 u=np.arange(192)+.5-96
 x,y=np.meshgrid(u,-u)
 rays=np.stack((x,y,np.full_like(x,-F)),axis=2)
 rays/=np.linalg.norm(rays,axis=2)[...,None]
 # Distances to the perspective rays in world space, followed by the entry
 # distance among overlapping spheres. Avoid near-tangencies and edges.
 v=xyz-eye;along=rays@v.T;rho2=np.sum(v**2,axis=1)-along**2
 span2=radius**2-rho2
 d=along-np.sqrt(np.maximum(span2,0))
 d[span2<0]=np.inf
 near=symbols[d.argmin(2)]
 overlap=(rho2<(radius*.80)**2).sum(2)>=2
 if k.endswith('H2O'):
  hidden=(d==d.min(2)[...,None])&np.isfinite(d)
  return dict(id=k,index=i,insidePairs=int(overlap.sum()),visibleCenterHits=hidden.sum((0,1)).tolist(),atomNames=[a['name']for a in sph])
 tag='N' if k.endswith('NH3') else 'Cl'if k.endswith('HCl')else 'O'
 # Require two different atom classes on the same ray. A substitution of the
 # rear color is a physical failure even when silhouette overlap is perfect.
 overlap&=(rho2[...,symbols==tag]<(radius[symbols==tag]*.8)**2).any(2)
 overlap&=(rho2[...,symbols!=tag]<(radius[symbols!=tag]*.8)**2).any(2)
 expected=near[overlap]==tag
 a=dict(id=k,index=i,insidePairs=int(overlap.sum()),marked=tag,frontMarked=int(expected.sum()))
 for label,raw in zip(['mesh','film'],imgs):
  pix=np.frombuffer(base64.b64decode(raw),np.uint8).reshape(192,192,3).astype(np.int16)
  R,G,B=pix[overlap].T
  found=(B-R>40)if tag=='N'else(G-R>22)if tag=='Cl'else(R-G>22)
  a[label+'Correct']=int((found==expected).sum())
  a[label+'Ratio']=float(np.mean(found==expected)) if expected.size else None
 return a
with sync_playwright()as pw:
 b=pw.firefox.launch()
 p=b.new_page(viewport={'width':1366,'height':768},has_touch=True)
 p.context.set_offline(True);p.context.route('http**://**/*',lambda req:req.abort())
 p.on('pageerror',lambda e:report['errors'].append(str(e)))
 report['engine']=b.version
 p.goto(pg.as_uri(),wait_until='domcontentloaded')
 p.wait_for_function("()=>document.querySelector('#object').dataset.id==='lab/mol/H2O'&&!document.querySelector('#grid').disabled")
 p.locator('#grid').tap()
 for k,frames in [('lab/mol/H2O',[0,48,144]),('lab/mol/NH3',[64,158]),('lab/mol/CO2',[48,144]),('lab/mol/HCl',[55,151]),('lab/mol/HCHO',[48,144]),('lab/solid/NaCl',[]),('lab/solid/SO4-ion',[])]:
  p.evaluate('k=>location.hash=k',k)
  p.wait_for_function("k=>document.querySelector('#object').dataset.id===k&&!document.querySelector('#report').disabled",arg=k)
  p.locator('#report').tap()
  p.locator('#geometry summary').tap()
  values=p.evaluate("""()=>['points','bondTable','angleTable'].map(k=>Array.from(document.querySelectorAll('#'+k+' tbody tr'),a=>Array.from(a.cells,c=>c.textContent)))""")
  model=db[k];expected=[[[i+1,*v]for i,v in enumerate(model['positions'])],model.get('bonds',[]),model.get('angles',[])]
  for seen,ref in zip(values,expected):
   assert len(seen)==len(ref),(k,len(seen),len(ref))
   for line,known in zip(seen,ref):
    assert len(line)==len(known)
    assert all(float(a)==v if isinstance(v,(int,float))else a==v for a,v in zip(line,known)),(k,line,known)
  with p.expect_download(timeout=15000) as dl:p.locator('#saveGeometry').tap()
  item=dl.value;rev=json.loads(item.path().read_bytes());item.delete()
  assert rev==model
  result=dict(id=k,filename=item.suggested_filename,rows=[len(a)for a in values],downloadIdentical=rev==model,descriptor=p.locator('#descriptor').inner_text())
  report['geometry'].append(result)
  p.locator('#details .close').tap()
  if frames and 'video'not in rows[k]:p.locator('#local').set_input_files('dist/data/media/'+cat[k]['key']+'.mp4')
  for idx in frames:
   p.evaluate("n=>{const s=document.querySelector('#seek');s.value=n;s.dispatchEvent(new Event('input',{bubbles:true}))}",idx)
   p.wait_for_function("""n=>{const v=document.querySelector('video'),o=document.querySelector('#object')
    return v.readyState>=2&&!v.seeking&&Math.floor(v.currentTime*24)===n&&+o.dataset.frame===n&&o.dataset.grid==='false'&&document.querySelector('#locating').hidden&&document.querySelector('#sheet').hidden}""",arg=idx)
   pics=p.evaluate("""()=>{const o=document.querySelector('#object'),v=document.querySelector('video')
   const c=document.createElement('canvas');c.width=c.height=960;c.getContext('2d').drawImage(v,0,0)
   return [o,c].map(q=>{const w=q.width,h=q.height,s=Math.min(w,h),data=q.getContext('2d').getImageData(0,0,w,h).data
    let raw='';for(let j=0;j<192;j++)for(let i=0;i<192;i++){
     let x=Math.floor(w/2+(i+.5-96)*s/192),y=Math.floor(h/2+(j+.5-96)*s/192),ix=4*(y*w+x)
     raw+=String.fromCharCode(data[ix],data[ix+1],data[ix+2])
    }return btoa(raw)})}""")
   m=inspect(k,idx,pics)
   print(m,flush=True);report['measurements'].append(m)
  save()
 b.close()
report['complete']=True;save()
