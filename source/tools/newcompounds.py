"""Download public PubChem reference records, or validate the local cache with --offline."""
from pathlib import Path
import argparse, subprocess, urllib.parse, time, json
from rdkit import Chem
from rdkit.Chem import rdMolDescriptors

store=Path('work/research')
prefix='https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/'
index=Path('work/newcompounds.json')

def get(url,f):
 if f.exists() and f.stat().st_size>0:return True
 time.sleep(.35)
 r=subprocess.run(['curl','--max-time','19','-sSfL',url,'-o',str(f)+'_'],capture_output=True)
 if r.returncode:print('failed',f.name,r.stderr.decode()[:100],flush=True);return False
 Path(str(f)+'_').rename(f)
 return True

def validate(data,ref):
 if data is None or not data.GetConformer().Is3D():return False
 if data.GetProp('PUBCHEM_COMPOUND_CID')!=str(ref['CID']):return False
 if rdMolDescriptors.CalcMolFormula(data)!=ref['MolecularFormula']:return False
 smi=Chem.MolFromSmiles(ref['SMILES'])
 if smi is None or Chem.MolToInchiKey(smi)!=ref['InChIKey']:return False
 if Chem.MolToInchiKey(data)!=ref['InChIKey']:return False
 # Infer all stereochemical labels afresh. SDF annotations should never
 # overrule a contradictory three-dimensional conformer.
 Chem.RemoveStereochemistry(data)
 Chem.AssignStereochemistryFrom3D(data,replaceExistingTags=True)
 Chem.AssignStereochemistry(data,force=True,cleanIt=True)
 return Chem.MolToInchiKey(data)==ref['InChIKey']

def run(offline=False):
 cached=json.loads(index.read_text()) if index.exists() else {}
 out={}
 if offline and not cached:raise ValueError('Missing local PubChem metadata')
 for line in Path('tools/newcompounds.txt').read_text().splitlines():
  if not line.strip():continue
  key,name=line.split(' ',1)
  path=store/(key+'.sdf')
  if offline:
   if key not in cached:continue
   assert path.exists(),key
  else:
   url=prefix+('cid/' if name.isdigit()else 'name/')+urllib.parse.quote(name,safe='')+'/SDF?record_type=3d'
   if not get(url,path):continue
  data=Chem.SDMolSupplier(str(path),removeHs=False)[0]
  if data is None:print(key,'bad file');continue
  cid=data.GetProp('PUBCHEM_COMPOUND_CID')
  if name.isdigit():assert name==cid,key
  ref=cached.get(key)
  if not offline and (ref is None or str(ref['CID'])!=cid):
   record=store/(key+'-pc.json')
   if not get(prefix+'cid/'+cid+'/property/Title,SMILES,InChIKey,MolecularFormula/JSON',record):continue
   ref=json.loads(record.read_text())['PropertyTable']['Properties'][0]
  ok=validate(data,ref)
  print(key,cid,ref.get('Title'),ref['MolecularFormula'],Chem.FindMolChiralCenters(data,includeUnassigned=True),('match'if ok else 'MISMATCH'),flush=True)
  if ok:out[key]=ref
 missing=set(cached)-set(out)
 if missing:raise ValueError('Previously verified entries missing or mismatched: '+', '.join(sorted(missing)))
 if not offline:
  tmp=index.with_suffix('.json.tmp')
  tmp.write_text(json.dumps(out,ensure_ascii=False))
  tmp.replace(index)
 print('Validated',len(out),'PubChem records')

if __name__=='__main__':
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument('--offline',action='store_true',help='verify the selected metadata and SDF files without writing or requesting any files')
 run(offline=parser.parse_args().offline)
