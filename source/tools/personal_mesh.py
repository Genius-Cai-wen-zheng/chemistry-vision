"""Offline export check for the personal molecule path.

Uses trusted PubChem fixtures from server/testdata, a clean Go test workspace,
the Khronos glTF validator and independent RDKit/NumPy measurements. No private
teacher file or real account is needed. Not a physical screen or PowerPoint test.
"""
import argparse, copy, hashlib, json, os, struct, subprocess, tempfile
from pathlib import Path
import numpy as np
from PIL import Image
from rdkit import Chem, rdBase
from rdkit.Chem import rdMolDescriptors

source=Path("server/testdata")

def sha(blob):
    return hashlib.sha256(blob).hexdigest()

def rotation(q):
    x,y,z,w=q
    assert abs(np.linalg.norm(q)-1)<1e-10, "normalization"
    m=np.array([[1-2*y*y-2*z*z,2*x*y-2*z*w,2*x*z+2*y*w],
                [2*x*y+2*z*w,1-2*x*x-2*z*z,2*y*z-2*x*w],
                [2*x*z-2*y*w,2*y*z+2*x*w,1-2*x*x-2*y*y]])
    assert abs(np.linalg.det(m)-1)<1e-10, "proper rotation"
    return m

def binary(raw):
    tag,version,total,n,form=struct.unpack_from("<4sIII4s",raw)
    assert (tag,version,total,form)==(b"glTF",2,len(raw),b"JSON")
    doc=json.loads(raw[20:20+n])
    length,kind=struct.unpack_from("<I4s",raw,20+n)
    assert kind==b"BIN\0" and total==28+n+length
    return doc,raw[28+n:]

def fixture(name):
    sdf=(source/(name+".sdf")).read_bytes()
    record=json.loads((source/(name+".json")).read_bytes())["PropertyTable"]["Properties"][0]
    mol=Chem.MolFromMolBlock(sdf.decode().split("$$$$")[0],removeHs=False)
    assert mol and mol.GetConformer().Is3D()
    assert rdMolDescriptors.CalcMolFormula(mol)==record["MolecularFormula"]
    return sdf,record,mol

def check(doc,buf,record,mol):
    meta=doc["asset"]["extras"]
    assert meta["CID"]==record["CID"] and meta["inchiKey"]==record["InChIKey"]
    assert "computed" in meta["source"] and "angstrom" in meta["units"]
    assert not doc.get("images") and not doc.get("textures")
    assert doc["scenes"][doc["scene"]]["nodes"]==[0]
    nodes=doc["nodes"]
    root=nodes[0]
    assert set(root["children"])==set(range(1,len(nodes))), "disconnected"
    assert set(root)<=set(["rotation","children","name"])
    assert all(set(n)<=set(["name","mesh","translation","scale","rotation"]) for n in nodes[1:])
    orientation=rotation(root["rotation"])
    xyz=mol.GetConformer().GetPositions()
    assert np.isfinite(xyz).all()
    count=mol.GetNumAtoms()
    bonds=[(x.GetBeginAtomIdx(),x.GetEndAtomIdx(),int(x.GetBondTypeAsDouble())) for x in mol.GetBonds()]
    assert len(nodes)==1+count+sum(order for _,_,order in bonds), "node count"

    def mesh(n,prefix):
        item=doc["meshes"][n["mesh"]]
        assert item["name"].startswith(prefix)
        primitive,=item["primitives"]
        assert primitive.get("mode",4)==4
        def read(k,dtype):
            info=doc["accessors"][k]
            assert info["componentType"]==(5126 if dtype=="<f4" else 5123)
            view=doc["bufferViews"][info["bufferView"]]
            assert view["buffer"]==0 and 'byteStride' not in view
            offset=view.get("byteOffset",0)+info.get("byteOffset",0)
            return np.frombuffer(buf,dtype,info["count"]*(3 if info["type"]=="VEC3" else 1),offset)
        points=read(primitive["attributes"]["POSITION"],"<f4").reshape(-1,3)
        faces=read(primitive["indices"],"<u2").reshape(-1,3)
        assert len(faces)>40 and np.max(faces)<len(points)
        assert np.isfinite(points).all() and np.linalg.matrix_rank(points)==3, "flat mesh"
        if prefix=="sphere":
            assert np.max(np.abs(np.linalg.norm(points,axis=1)-1))<1e-6
        if prefix=="rod":
            assert np.allclose([np.min(points[:,1]),np.max(points[:,1])],[-.5,.5])
        return len(faces)

    triangles=0
    centers=[]
    for i,(node,element) in enumerate(zip(nodes[1:count+1],mol.GetAtoms(),strict=True)):
        triangles+=mesh(node,"sphere")
        assert node["name"]==element.GetSymbol()+" "+str(i+1), "element"
        assert len(set(node["scale"]))==1 and node["scale"][0]>0, "sphere scale"
        centers.append(node["translation"])
    centers=np.asarray(centers)
    world=centers@orientation.T
    assert np.isfinite(world).all()
    def pairs(v):
        return np.linalg.norm(v[:,None,:]-v[None,:,:],axis=-1)
    error=np.max(np.abs(pairs(world)-pairs(xyz)))
    assert error<1e-8, "distance"
    clone=Chem.Mol(mol)
    Chem.RemoveStereochemistry(clone)
    conf=clone.GetConformer()
    for i,point in enumerate(world):
        conf.SetAtomPosition(i,point.tolist())
    Chem.AssignStereochemistryFrom3D(clone,replaceExistingTags=True)
    assert Chem.MolToInchiKey(clone)==record['InChIKey'], "stereochemistry"
    offsets=centers-xyz
    assert np.max(np.abs(offsets-offsets[0]))<1e-9, "coordinates"
    rods=iter(nodes[1+count:])
    worst=0.
    for i,j,order in bonds:
        ends=[]
        diff=centers[j]-centers[i]
        for _ in range(order):
            node=next(rods)
            triangles+=mesh(node,"rod")
            r,length,r2=node["scale"]
            assert r==r2 and r>0 and length>0
            half=rotation(node["rotation"])[:,1]*(length/2)
            pos=np.asarray(node["translation"])
            ends.append([pos-half,pos+half])
        ends=np.asarray(ends)
        shifts=ends-centers[[i,j]]
        assert np.max(np.abs(shifts[:,0]-shifts[:,1]))<1e-8, "rod direction"
        assert np.max(np.abs(shifts@diff))<1e-8, "rod axial shift"
        if order>1:assert np.min(np.linalg.norm(shifts[:,0],axis=1))>.02
        worst=max(worst,float(np.max(np.abs(shifts.mean(axis=0)))))
    assert worst<1e-8,"bond centerline"
    return dict(atoms=count,bonds=len(bonds),rods=len(nodes)-count-1,
                atomPairs=count*(count-1)//2,trianglesWithInstances=triangles,
                pairErrorAngstrom=float(error),bondErrorAngstrom=worst,
                inchiKey=Chem.MolToInchiKey(clone),rotation=root["rotation"])

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out",type=Path,default=Path("work/personal-mesh"))
    args=p.parse_args()
    args.out.mkdir(exist_ok=True,parents=True)
    report=dict(rdkit=rdBase.rdkitVersion,inputs={},assets={},negative={})
    with tempfile.TemporaryDirectory(dir=Path('work').resolve())as base:
        scratch=Path(base)
        subprocess.run(["go","test","-count=1","-run","^TestPersonalNativeFixtures$","."],cwd="server",
                       env=dict(os.environ,CHEM_QA_NATIVE=base),check=True)
        verify="""const fs=require('fs'),v=require('gltf-validator');
        (async()=>{const data={}
          for(const path of process.argv.slice(1)){
            const r=await v.validateBytes(new Uint8Array(fs.readFileSync(path)))
            data[require('path').basename(path)]=[r.issues.numErrors,r.issues.numWarnings]
          }
          console.log(JSON.stringify(data))
        })().catch(e=>{console.error(e);process.exit(1)})"""
        paths=sorted(scratch.glob("*.glb"))
        validator=json.loads(subprocess.check_output(["node","-e",verify,*paths]))
        assert len(validator)==6 and all(x==[0,0]for x in validator.values()),validator
        for name in ("compound","lactate"):
            sdf,record,mol=fixture(name)
            assert Chem.MolToInchiKey(mol)==record["InChIKey"]
            report["inputs"][name]=dict(cid=record["CID"],formula=record["MolecularFormula"],
                                        sdfSHA256=sha(sdf),source="PubChem computed 3D conformer")
            views=set()
            for n in range(3):
                path=scratch/(name+"-"+str(n)+".glb")
                raw=path.read_bytes()
                doc,buf=binary(raw)
                row=check(doc,buf,record,mol)
                preview=path.with_suffix(".png").read_bytes()
                with Image.open(path.with_suffix(".png"))as im:
                    assert im.getbbox() and min(im.size)>90
                row.update(glbSHA256=sha(raw),previewSHA256=sha(preview),
                           validationErrorsWarnings=validator[path.name])
                report["assets"][path.name]=row
                views.add(sha(preview))
                (args.out/path.name).write_bytes(raw)
                (args.out/path.with_suffix(".png").name).write_bytes(preview)
            assert len(views)==3
        for label in ("mirror","scale","missing rod","element","misaligned rod","flat mesh"):
            bad=copy.deepcopy(doc)
            blob=buf
            if label=="mirror":
                for n in bad["nodes"][1:]:n["translation"][0]*=-1
            elif label=="scale":bad["nodes"][1]["translation"][1]*=2
            elif label=="missing rod":bad["nodes"].pop()
            elif label=="element":bad["nodes"][1]["name"]="H 1"
            elif label=="misaligned rod":bad["nodes"][-1]["translation"][0]+=.3
            elif label=="flat mesh":
                blob=bytearray(buf)
                a=bad["accessors"][0]
                d=bad["bufferViews"][a["bufferView"]]
                pts=np.frombuffer(blob,"<f4",a["count"]*3,d.get("byteOffset",0)+a.get("byteOffset",0)).reshape((-1,3))
                pts[:,2]=0
            try:check(bad,blob,record,mol)
            except AssertionError as exc:report["negative"][label]=str(exc)
            else:raise AssertionError("error went undetected: "+label)
        assert report["negative"]["mirror"]=="stereochemistry"
        assert report["negative"]["flat mesh"]=="flat mesh"
    (args.out/'results.json').write_text(json.dumps(report,ensure_ascii=False,indent=1)+'\n')
    print(len(report["assets"]),"verified models across two molecules and three poses per molecule")
    print("injected errors",report["negative"])

if __name__=="__main__":
    main()
