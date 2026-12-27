"""Optional independent refresh of PubChem identities and computed conformers.

Only public numeric CIDs are sent. Keep raw HTTP responses outside the source tree.
The SDF header time can change with each fetch. Compare identities and all nuclear
distances, never a byte hash alone across two separate downloads.
"""
import argparse,hashlib,json,re,subprocess,time
from pathlib import Path
from rdkit import Chem,RDLogger
from rdkit.Chem import rdMolDescriptors
from evidence import THIS,AUDIT,read,sha,dump
from checks import require
from public_data import geometry_id

API='https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/cid/'
PROPS='property/MolecularFormula,InChIKey,SMILES,ConnectivitySMILES/JSON'
def get(folder,ids,suffix):
    require(all(re.fullmatch('[1-9][0-9]{0,9}',cid)for cid in ids),'无效 CID')
    url=API+','.join(ids)+'/'+suffix
    name=hashlib.sha256(url.encode()).hexdigest()[:18]
    f=folder/(name+('.json'if suffix==PROPS else'.sdf'))
    if not f.exists():
        tmp=f.with_suffix('.part')
        ret=subprocess.run(['curl','-sSfL','--retry','2','--max-time','50',url,'-o',str(tmp)],capture_output=True)
        if ret.returncode:raise ValueError('无法获取 '+url+' '+ret.stderr.decode()[:150])
        tmp.replace(f)
        time.sleep(.5)
    return f,dict(url=url,sha256=sha(f),cache=f.name)
def load(folder,ids):
    prop,source=get(folder,ids,PROPS)
    sd,coords=get(folder,ids,'SDF?record_type=3d')
    index={str(v['CID']):v for v in read(prop)['PropertyTable']['Properties']}
    require(set(ids)==set(index),'PubChem 属性表缺失')
    out={}
    for m in Chem.SDMolSupplier(str(sd),removeHs=False):
        require(m is not None and m.GetConformer().Is3D(),'非三维记录')
        cid=m.GetProp('PUBCHEM_COMPOUND_CID')
        require(cid not in out and cid in index and cid==m.GetProp('_Name').strip(),'3D 记录编号不符')
        key1=Chem.MolToInchiKey(m);conf=m.GetConformer()
        xyz=[[a.GetSymbol(),*conf.GetAtomPosition(a.GetIdx())]for a in m.GetAtoms()]
        Chem.RemoveStereochemistry(m)
        Chem.AssignStereochemistryFrom3D(m)
        Chem.AssignStereochemistry(m,force=True,cleanIt=True)
        propKey=index[cid]['InChIKey']
        out[cid]=dict(formula=index[cid]['MolecularFormula'],propertyKey=propKey,sdfKey=key1,
          keyFromXYZ=Chem.MolToInchiKey(m),coordinateType=m.GetProp('PUBCHEM_COORDINATE_TYPE').split(),
          sdfFormula=rdMolDescriptors.CalcMolFormula(m),conformer=m.GetProp('PUBCHEM_CONFORMER_ID'),
          publicSmiles=index[cid]['SMILES'],pairDigest=geometry_id(xyz),sdf=coords['sha256'],properties=source['sha256'])
    require(set(ids)==set(out),'PubChem 3D 坐标缺失')
    return dict(sdf=coords,properties=source),out

def run(o):
    RDLogger.DisableLog('rdApp.warning')
    refs=read(o.reference)['PubChem']
    ids=sorted(refs,key=int)
    folder=o.cache;folder.mkdir(parents=True,exist_ok=True)
    chunks=[];rows={};gaps={}
    for pos in range(0,len(ids),16):
        keys=ids[pos:pos+16]
        src,records=load(folder,keys)
        chunks.append(src);rows.update(records)
        print(len(rows),'/',len(ids),flush=True)
        for cid,m in records.items():
            issues=[label for label,v in dict(referencePair=m['pairDigest']==refs[cid]['pairDigest'],
                referenceKey=m['sdfKey']==refs[cid]['inchiKey'],formula=m['formula']==m['sdfFormula'],
                declared=m['propertyKey']==m['sdfKey'],inferred=m['sdfKey']==m['keyFromXYZ']).items()if not v]
            if issues:gaps[cid]=issues
    dump(o.output,dict(batches=chunks,byCid=rows,variations=gaps))
    print('variations',gaps)
    if gaps:raise SystemExit(1)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--reference',type=Path,default=THIS/'references.json')
    p.add_argument('--cache',type=Path,default=AUDIT/'pubchem')
    p.add_argument('--output',type=Path,default=AUDIT/'public-conformers.json')
    run(p.parse_args())
