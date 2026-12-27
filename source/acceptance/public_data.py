"""Optional refresh of public reference fingerprints. Default checks work without network."""
from itertools import combinations
from collections import defaultdict
from math import dist
import hashlib,json,sys,re
from urllib.parse import parse_qs,urlsplit
from pathlib import Path
from rdkit import Chem,RDLogger
from nist import read_nist, reference
from checks import BASIS,require
from evidence import AUDIT,BASE,SRC,THIS,sha,read,dump

def distances(rows):
    pairs=defaultdict(list)
    for a,b in combinations(rows,2):
        pairs['-'.join(sorted((a[0],b[0])))].append(round(dist(a[1:],b[1:]),6))
    return {k:sorted(v) for k,v in sorted(pairs.items())}

def geometry_id(rows):
    # A rigid isometry, including reflection, preserves all these distances.
    # Stereochemistry is tested separately by deriving InChI from the 3D coordinates.
    return hashlib.sha256(json.dumps(distances(rows),sort_keys=True).encode()).hexdigest()

def references(nist,sdf):
    RDLogger.DisableLog('rdApp.warning')
    records=read(SRC/'models.json')
    cc={}; pc={}
    files={}
    for path in sorted(sdf.glob('*.sdf')):
        if path.stat().st_size>0:
            cid=path.read_text().strip().splitlines()[0].strip()
            files[cid]=path
    for m in records:
        if 'NIST' in m['source']:
            cas=parse_qs(urlsplit(m['url']).query)['casno'][0]
            url=reference(cas)
            require(url==m['url'],'NIST URL 无效')
            page=read_nist(nist/(cas+'.html'))
            cc[cas]=dict(url=url,sha256=page['sha256'],pairDigest=geometry_id(page['atoms']))
            if cas in {v[5] for v in BASIS.values()}|{'75445'}:
                cc[cas].update(internal=page['internal'],cartesian_A=page['atoms'])
        if 'PubChem' in m['source']:
            ids={m['source'].split()[-1],m.get('reflection',{}).get('identity',m['source']).split()[-1]}
            for cid in ids:
                require(cid in files,'缺少 PubChem 3D SDF '+cid)
                path=files[cid]
                data=Chem.SDMolSupplier(str(path),removeHs=False)[0]
                require(data and data.GetProp('PUBCHEM_COMPOUND_CID')==cid and data.GetConformer().Is3D(),'无效 SDF '+cid)
                rows=[[a.GetSymbol(),*data.GetConformer().GetAtomPosition(a.GetIdx())] for a in data.GetAtoms()]
                pc[cid]=dict(sha256=sha(path),pairDigest=geometry_id(rows),inchiKey=Chem.MolToInchiKey(data))
    return dict(NIST=cc,PubChem=pc)

if __name__=='__main__':
    nist=Path(sys.argv[1]) if len(sys.argv)>1 else AUDIT/'nist'
    sdf=Path(sys.argv[2]) if len(sys.argv)>2 else BASE/'work/research'
    obj=references(nist,sdf)
    out=Path(sys.argv[3]) if len(sys.argv)>3 else AUDIT/'references.json'
    dump(out,obj)
    print(out,len(obj['NIST']),len(obj['PubChem']))
