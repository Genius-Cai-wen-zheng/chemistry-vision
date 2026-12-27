"""Check stereochemistry after GLB / real PPTX export, independent of the UI.

Use actual world-space atom centers, the model index for connectivity, and RDKit
for stereochemical assignment. Do not copy stereo tags from a reference molecule.
Optional --pptx-dir uses the complete trusted batches produced by pptxqa.py --full.
"""
from pathlib import Path
from zipfile import ZipFile
from xml.etree import ElementTree as ET
import argparse, hashlib, json, struct, posixpath
import numpy as np
from rdkit import Chem, rdBase

def load(path):
    return json.loads(path.read_bytes())

def digest(blob):
    return hashlib.sha256(blob).hexdigest()

def pptx_bytes(folder,ids):
    # Parse each slide's actual model relationships, not merely ppt/media.
    out={}
    if (folder/'decks.json').is_file():
        decks=[]
        for file in load(folder/'decks.json')['files']:
            deck=folder/'decks'/file['name']
            assert deck.parent==folder/'decks' and deck.name.startswith('objects-') and deck.suffix=='.pptx'
            assert digest(deck.read_bytes())==file['sha256']
            decks.append(deck)
        assert len(decks)==19
    else:decks=sorted(folder.rglob('glb-*.pptx'))
    for presentation in decks:
        with ZipFile(presentation)as z:
            for slide in z.namelist():
                if not slide.startswith('ppt/slides/slide') or not slide.endswith('.xml'):continue
                shapes=ET.fromstring(z.read(slide))
                objects=shapes.findall('.//{*}model3d')
                if not objects:continue
                rels=posixpath.join(posixpath.dirname(slide),'_rels',posixpath.basename(slide)+'.rels')
                targets={r.attrib['Id']:r for r in ET.fromstring(z.read(rels))}
                for obj in objects:
                    embed=next(val for k,val in obj.attrib.items() if k.endswith('}embed'))
                    rel=targets[embed]
                    assert rel.get('TargetMode','Internal')=='Internal'
                    part=posixpath.normpath(posixpath.join(posixpath.dirname(slide),rel.get('Target'))).lstrip('/')
                    assert part.endswith('.glb') and part.startswith('ppt/media/')
                    raw=z.read(part)
                    key=ids[digest(raw)]
                    assert key not in out,key
                    assert obj.find('.//{*}spPr/{*}xfrm').get('flipH','0')=='0'
                    assert obj.find('.//{*}spPr/{*}xfrm').get('flipV','0')=='0'
                    trans=obj.find('./{*}trans')
                    unit=trans.find('./{*}meterPerModelUnit')
                    assert int(unit.get('n'))>0 and int(unit.get('d'))>0
                    for axis in ('x','y','z'):
                        r=trans.find('./{*}scale/{*}s'+axis)
                        assert int(r.get('n'))==int(r.get('d'))>0
                    assert not trans.find('./{*}rot').attrib
                    out[key]=(raw,dict(file=presentation.name,slide=slide,part=part))
    assert set(out)==set(ids.values()),['Incomplete batches',len(out),len(ids)]
    return out

def world(raw, model):
    magic,version,length,n,tag=struct.unpack_from('<4sIII4s',raw)
    assert (magic,version,length,tag)==(b'glTF',2,len(raw),b'JSON')
    g=json.loads(raw[20:20+n])
    assert g['scenes'][g.get('scene',0)]['nodes']==[0]
    root=g['nodes'][0]
    assert not any(k in root for k in ('matrix','scale','translation'))
    q=np.array(root['rotation'])
    assert np.isfinite(q).all() and abs(np.linalg.norm(q)-1)<1e-7
    x,y,z,w=q
    K=np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
    R=np.eye(3)+2*w*K+2*K@K
    assert abs(np.linalg.det(R)-1)<1e-7
    values=[]
    for i,(symbol,*pos) in enumerate(model['positions'],1):
        assert i in root['children']
        node=g['nodes'][i]
        assert node['name']==symbol+' '+str(i) and 'matrix' not in node
        assert g['meshes'][node['mesh']]['name'].startswith('sphere')
        values.append(node['translation'])
    values=np.array(values)
    ref=np.array([row[1:] for row in model['positions']])
    # Origin can change. Any axis stretch or reflection is a hard failure.
    assert np.max(np.abs((values-values.mean(0))-(ref-ref.mean(0))))<1e-6
    return values@R.T

def assign(model,xyz):
    rw=Chem.RWMol()
    for symbol,*_ in model['positions']:
        a=Chem.Atom(symbol)
        a.SetNoImplicit(True)
        rw.AddAtom(a)
    orders={1:Chem.BondType.SINGLE,2:Chem.BondType.DOUBLE,3:Chem.BondType.TRIPLE,
            '芳香环连接':Chem.BondType.AROMATIC}
    for i,j,b,*_ in model['bonds']:
        rw.AddBond(i-1,j-1,orders[b])
    molecule=rw.GetMol()
    conf=Chem.Conformer(len(xyz))
    conf.Set3D(True)
    for i,point in enumerate(xyz):conf.SetAtomPosition(i,point.tolist())
    molecule.AddConformer(conf)
    Chem.SanitizeMol(molecule)
    Chem.RemoveStereochemistry(molecule)
    Chem.AssignStereochemistryFrom3D(molecule,replaceExistingTags=True)
    Chem.AssignStereochemistry(molecule,force=True,cleanIt=True)
    return Chem.MolToInchiKey(molecule)

def check(args):
    folder=Path('dist/data')
    assets=[a for a in load(folder/'library.json')['assets'] if a['kind'] in ('mol','solid')]
    models=load(folder/'models.json')
    files={a['id']:folder/'media'/(a['key']+'.glb') for a in assets}
    ids={digest(p.read_bytes()):key for key,p in files.items()}
    assert len(ids)==len(assets)
    inp=pptx_bytes(args.pptx_dir,ids) if args.pptx_dir else {}
    rows=[];issues=[];controls=[]
    for key,f in files.items():
        if not key.startswith('lab/mol/'):continue
        model=models[key]
        smiles=model.get('smiles','')
        stereo='@'in smiles
        alkene='/'in smiles or '\\'in smiles
        if not(stereo or alkene):continue
        raw,source=inp[key] if inp else (f.read_bytes(),dict(file=f.name))
        row=dict(id=key,name=model['name'],tetrahedral=stereo,doubleBond=alkene,sha256=digest(raw),source=source)
        rows.append(row)
        try:
            expected=model['InChIKey']
            assert Chem.MolToInchiKey(Chem.MolFromSmiles(smiles))==expected
            xyz=world(raw,model)
            found=assign(model,xyz)
            row.update(expected=expected,actual=found)
            assert expected==found,('world stereochemistry',found,expected)
            if key in ('lab/mol/halogenS','lab/mol/lacticR','lab/mol/alanineS'):
                wrong=assign(model,xyz*np.array([-1,1,1]))
                assert wrong!=expected
                assert wrong==models[key[:-1]+('S' if key.endswith('R') else 'R')]['InChIKey']
                controls.append(dict(id=key,change='reflect a single axis',expected=expected,mutant=wrong,rejected=True))
            if key in ('lab/mol/dichloroetheneE','lab/mol/dibromoetheneZ'):
                # Exchange the H and halogen coordinates on just one alkene carbon.
                k=next(i for i,p in enumerate(model['positions']) if p[0]=='C')
                adj=[j-1 if i-1==k else i-1 for i,j,*_ in model['bonds'] if k+1 in (i,j)]
                a,b=[n for n in adj if model['positions'][n][0]!='C']
                other=xyz.copy()
                other[[a,b]]=xyz[[b,a]]
                wrong=assign(model,other)
                assert wrong!=expected and wrong==models[key[:-1]+('Z' if key.endswith('E') else 'E')]['InChIKey']
                controls.append(dict(id=key,change='swap sites on one alkene carbon',expected=expected,mutant=wrong,rejected=True))
            row['passed']=True
        except Exception as exc:
            row.update(passed=False,reason=repr(exc))
            issues.append([key,repr(exc)])
    stats=dict(assets=len(files),embedded=len(inp),stereospecific=len(rows),tetrahedral=sum(x['tetrahedral'] for x in rows),
        doubleBond=sum(x['doubleBond'] for x in rows),mutants=len(controls),issues=len(issues))
    report=dict(stats=stats,rdkit=rdBase.rdkitVersion,models=digest((folder/'models.json').read_bytes()),
        rows=rows,mutations=controls,issues=issues)
    args.out.parent.mkdir(parents=True,exist_ok=True)
    args.out.write_text(json.dumps(report,ensure_ascii=False,indent=1)+'\n')
    print(stats)
    if issues:print(issues[:5])
    assert not issues and len(controls)==5

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pptx-dir',type=Path,help='directory from a trusted full QA run or work/native-round')
    parser.add_argument('--out',type=Path,default=Path('work/native-stereo.json'))
    check(parser.parse_args())
