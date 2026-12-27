from pathlib import Path
import subprocess,urllib.parse,time, json, re
from rdkit import Chem
from rdkit.Chem import rdMolDescriptors
store=Path('work/research')
prefix='https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/'
def get(url,f):
 if f.exists()and f.stat().st_size>0:return True
 time.sleep(.35)
 r=subprocess.run(['curl','--max-time','19','-sSfL',url,'-o',str(f)+'_'],capture_output=True)
 if r.returncode:print('failed',f.name,r.stderr.decode()[:100],flush=True);return False
 Path(str(f)+'_').rename(f)
 return True
def run():
 out={}
 for line in Path('tools/pubchem.txt').read_text().splitlines():
  key,name=line.split(' ',1)
  path=store/(key+'.sdf')
  url=prefix+('cid/' if name.isdigit()else 'name/')+urllib.parse.quote(name,safe='')+'/SDF?record_type=3d'
  if not get(url,path):continue
  data=Chem.SDMolSupplier(str(path),removeHs=False)[0]
  if data is None:print(key,'bad file');continue
  cid=data.GetProp('PUBCHEM_COMPOUND_CID')
  if name.isdigit():assert name==cid
  code=Chem.MolToInchiKey(data)
  record=store/(key+'-pc.json')
  if not get(prefix+'cid/'+cid+'/property/Title,SMILES,InChIKey,MolecularFormula/JSON',record):continue
  ref=json.loads(record.read_text())['PropertyTable']['Properties'][0]
  Chem.AssignStereochemistryFrom3D(data); Chem.AssignStereochemistry(data,force=True,cleanIt=True)
  detected=Chem.MolToInchiKey(data)
  print(key,cid,ref.get('Title'),ref['MolecularFormula'],Chem.FindMolChiralCenters(data,includeUnassigned=True),('match' if detected==ref['InChIKey']==code else 'MISMATCH'),flush=True)
  if detected==ref['InChIKey']==code:
   out[key]=ref
   Path('work/pubchem.json').write_text(json.dumps(out,ensure_ascii=False))
if __name__=='__main__':run()
