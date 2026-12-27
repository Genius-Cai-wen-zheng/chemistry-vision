"""Re-import the real PPTX's GLB triangles in Trimesh/Embree; compare screen samples.

Input is the PNG captured from the inspector canvas by native_roundtrip.py.
We never call the JavaScript decoder or read a browser scene graph. The camera
spec is a distance of 4.6 world radii, with focal length 0.426 * 4.6 times
the short side. A surface normal is not inferred from any 2-D perspective.
"""
from pathlib import Path
from zipfile import ZipFile
from io import BytesIO
from hashlib import sha256
from importlib.metadata import version
import json,sys,os,platform,argparse
import numpy as np
from PIL import Image
import trimesh
from trimesh.ray.ray_pyembree import RayMeshIntersector
from scipy.spatial.transform import Rotation

def sha(raw):return sha256(raw).hexdigest()

class Imported:
    def __init__(self,raw):
        scene=trimesh.load_scene(BytesIO(raw),file_type='glb',process=False)
        parts=[];colors=[];self.objects=[]
        for node in scene.graph.nodes_geometry:
            tr,key=scene.graph[node]
            assert np.linalg.det(tr[:3,:3])>0
            geo=scene.geometry[key].copy().apply_transform(tr)
            rgb=bytes.fromhex(geo.visual.material.name[1:])
            assert len(rgb)==3
            parts.append(geo)
            colors.append(np.tile(np.frombuffer(rgb,np.uint8),(len(geo.faces),1)))
            self.objects.append((node,geo.centroid,geo.bounds))
        self.palette=np.concatenate(colors)
        mesh=trimesh.util.concatenate(parts)
        self.center=mesh.bounds.mean(axis=0)
        self.radius=np.linalg.norm(mesh.vertices-self.center,axis=1).max()
        self.faces=len(mesh.faces)
        self.rays=RayMeshIntersector(mesh)
    def test(self,entry,pixels,step=4):
        h,w,_=pixels.shape
        assert w==entry['w'] and h==entry['h'] and entry['triangles']==self.faces
        assert np.isfinite(self.radius) and self.radius>0
        assert abs(np.linalg.norm(entry['pose'])-1)<1e-5
        rot=Rotation.from_quat(entry['pose']).as_matrix()
        focal_length=min(h,w)*.426*4.6*entry['scale']
        y,x=np.mgrid[1:h-1:step,1:w-1:step]
        x=x.ravel();y=y.ravel()
        origin=np.tile(self.center+np.array([0,0,4.6*self.radius])@rot,(len(x),1))
        dirs=np.column_stack((x+.5-w/2,h/2-y-.5,np.full_like(x,-focal_length,dtype=float)))@rot
        hit=self.rays.intersects_first(origin,dirs)
        active=hit>=0
        alpha=pixels[y,x,3]>0
        agree=active==alpha
        # A sample exactly at the silhouette may round to either adjacent
        # pixel. Record it as a raw mismatch, do not erase it from results.
        off=np.flatnonzero(~agree)
        boundary=np.zeros(len(off),bool)
        for a in [-1,0,1]:
            for b in [-1,0,1]:
                boundary|=((pixels[y[off]+a,x[off]+b,3]>0)==active[off])
        report=dict(samples=len(x),hits=int(active.sum()),visible=int(alpha.sum()),rawOff=len(off),
                    interiorOff=int(sum(~boundary)),surfaceColors=0,offColor=0)
        if len(off):
            report.update(example=[[int(x[i]),int(y[i]),bool(active[i])] for i in off[:4]])
        if entry['mode']=='solid':
            # In solid view diffuse lighting scales all channels and a
            # neutral reflection adds the same value. For unsaturated pixels
            # test whether a diffuse scale could give this front material.
            sel=np.flatnonzero(active&alpha)
            shown=pixels[y[sel],x[sel],:3].astype(float)
            base=self.palette[hit[sel]].astype(float)
            low=np.full(len(shown),.49)
            high=np.full(len(shown),1.18)
            bad=np.zeros(len(shown),bool)
            tested=np.zeros(len(shown),bool)
            for m,n in [(0,1),(0,2),(1,2)]:
                ok=(shown[:,m]<255)&(shown[:,n]<255)
                d=shown[:,m]-shown[:,n]
                k=base[:,m]-base[:,n]
                bad|=ok&(k==0)&(np.abs(d)>1.02)
                nz=ok&(k!=0)
                tested|=ok
                r=d[nz]/k[nz]
                tol=1.02/np.abs(k[nz])
                low[nz]=np.maximum(low[nz],r-tol)
                high[nz]=np.minimum(high[nz],r+tol)
            bad|=low>high
            report['surfaceColors']=int(tested.sum())
            report['offColor']=int(bad.sum())
            if bad.any():
                ids=np.flatnonzero(bad)
                report['colorExamples']=[[int(x[sel[j]]),int(y[sel[j]]),shown[j].astype(int).tolist(),base[j].astype(int).tolist()] for j in ids[:4]]
        return report

def read_images(where,deck,item,step):
    b=deck[item['sha256']]
    c=Imported(b)
    assert len(c.objects)==sum(item['counts'][:2])
    row=dict(id=item['id'],sha256=item['sha256'],deck=item['deck'],slide=item['slide'],
             counts=item['counts'],extent=c.radius)
    for tag in ['grid','solid']:
        frame=item[tag]
        file=where/frame['file']
        assert sha(file.read_bytes())==frame['sha256']
        pixels=np.array(Image.open(file).convert('RGBA'))
        row[tag]=c.test(frame,pixels,step)
        if item['n']==0 and tag=='solid':
            injected=[np.zeros_like(pixels),np.roll(pixels,19,axis=1),pixels[:,:,[2,1,0,3]]]
            sanity=[c.test(frame,v,step) for v in injected]
            assert sanity[0]['interiorOff']>20 and sanity[1]['interiorOff']>20
            assert sanity[2]['offColor']>15
            row['injected']=dict(zip(['empty','shift19','redBlueSwap'],sanity))
    return row
def read_deck(f):
    with ZipFile(f)as z:
        return {sha(b):b for b in (z.read(k)for k in z.namelist()if k.endswith('.glb'))}
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--out',type=Path,default=Path('work/native-round'))
    ap.add_argument('--engine',choices=['chromium','firefox'],default='chromium')
    ap.add_argument('--step',type=int,choices=[1,2,3,4,5,6,8],default=4)
    ap.add_argument('--pilot',action='store_true')
    ap.add_argument('--shelf',type=Path,help='For replay only. Use identical GLB files from the offline shelf ZIP, matched to the PPTX by SHA-256.')
    ap.add_argument('--report',type=Path,help='Write a fresh report to a separate path.')
    opt=ap.parse_args()
    p=opt.out/opt.engine
    d=json.loads((p/'result.json').read_bytes())
    tot=dict(samples=0,hits=0,visible=0,rawOff=0,interiorOff=0,surfaceColors=0,offColor=0)
    bad=[];rows=[]
    summary=dict(browser=d['browser'],stamp=d['stamp'],system=platform.system(),python=platform.python_version(),
                 deps={k:version(k)for k in ['trimesh','embreex','numpy','scipy','Pillow']},step=opt.step,
                 totals=tot,exceptions=bad,measurements=rows)
    last=''
    if opt.shelf:
        assert opt.report is not None and not opt.report.exists(),'Keep the original evidence. Set --report to a new path.'
        deck=read_deck(opt.shelf)
        assert len(deck)==438
        summary['source']='replay via the released GLB hashes'
        assert len(d['entries'])==438
    if opt.report is not None:
        opt.report.parent.mkdir(parents=True,exist_ok=True)
    for e in d['entries']:
        if not opt.shelf and e['deck']!=last:
            last=e['deck']
            deck=read_deck(opt.out/'decks'/last)
        result=read_images(p,deck,e,opt.step)
        rows.append(result)
        for k in ['grid','solid']:
            part=result[k]
            for key in tot:tot[key]+=part[key]
            if part['interiorOff'] or part['offColor'] or not part['hits']:
                bad.append((e['id'],k,part['interiorOff'],part['offColor']))
        if len(rows)%24==0 or len(rows)==len(d['entries']):
            dest=opt.report or p/('pilot.json' if opt.pilot else 'rays.json')
            dest.write_text(json.dumps(summary,ensure_ascii=False,indent=1)+'\n',encoding='utf-8')
            print('Embree',len(rows),tot,len(bad),flush=True)
    if not opt.pilot:
        assert len(rows)==len({x['id'] for x in rows})==438
        assert not bad,bad[:8]
if __name__=='__main__':main()
