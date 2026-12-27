"""Allowlist the auditable source tree. Generated material belongs to the
distribution volumes. Test output belongs only in a separate evidence bundle.
Usage from the build environment: python tools/publish_source.py --target work/repo
"""
import argparse,json,os,re
from pathlib import Path
root=Path(__file__).resolve().parents[1]
os.chdir(root)
args=argparse.ArgumentParser(description=__doc__)
args.add_argument('--target',default='work/repo')
repo=Path(args.parse_args().target).resolve()
assert repo.is_relative_to(root/'work') and (repo/'distribution.json').is_file()
out=repo/'source'
allowed={
 'src':'.css .json .js .html',
 'server':'.go .mod .sum .sdf .json .wasm',
 'tools':'.py .json .txt .js .mjs .cjs .c .cpp .sh .cif .html .css .cs .csproj',
 'pack':'.md .txt .cmd .docx',
 'acceptance':'.py .json .txt .md .html .tsv .cif'
}
decisions={}
def include(key,data):
 p=out/key
 assert p.is_relative_to(out) and '..'not in p.parts and not p.is_symlink()
 assert len(data)<16*(1<<20),key
 if p.suffix not in {'.docx','.wasm'}:
  txt=data.decode('latin1' if str(key)=='pack/licenses/pdfium/freetype.txt' else 'utf-8-sig')
  if re.search(r'(?:gh[pousr]_\w{25,}|github_pat_\w{30,}|sk-\w{26,}|BEGIN [A-Z ]*PRIVATE KEY|https?://[^ /\n]{1,90}:[^ /\n]+@|/(?:workspace/chemistry|home/oai/|mnt/data/))',txt):
   raise ValueError('review secret or absolute user path '+str(key))
 decisions[p]=data
def include_file(f,name=None):
 assert f.is_file() and not f.is_symlink() and not any(x.startswith('.') for x in f.parts),f
 data=f.read_bytes()
 # Only resolve relative Markdown links. Keep the original historical files,
 # with unchanged hashes, alongside the downloadable evidence.
 if f==Path('acceptance/REPORT.md'):
  for label in ('index.html','assets.csv','raw.zip','SHA256SUMS.txt','supplement-ice-and-references.zip'):
   data=data.replace(f']({label})'.encode(),f'](../../reports/stage1/{label})'.encode())
 if f==Path('acceptance/README.md'):
  data=data.replace(b'](evidence/index.html)',b'](../../reports/independent/index.html)')
  data=data.replace(b'`acceptance/evidence/images/`',b'`../reports/independent/images/`')
 include(name or f,data)
for folder,types in allowed.items():
 for f in sorted(Path(folder).rglob('*')):
  if '__pycache__'in f.parts or f.parts[:2]==('pack','examples') or not f.is_file():continue
  if f.suffix not in types.split() and f.name!='SHA256SUMS':
   raise ValueError('review file '+str(f))
  include_file(f)
for name in ('package.json','package-lock.json','build.sh','structure.py','verify.py'):
 include_file(Path(name))
include_file(Path('SOURCE.md') if Path('SOURCE.md').exists() else Path('README.md'),Path('README.md'))
# Only the five chemistry records are used by verify.py, never other subjects.
catalog=Path('catalog/archive/2026-12-26.json')
entries=[{k:v for k,v in x.items() if k!='source'} for x in json.loads(catalog.read_bytes()) if x['sub']=='化学']
assert len(entries)==5 and all(x['asset'].endswith('.pdf')for x in entries)
include(catalog,json.dumps(entries,ensure_ascii=False,indent=2).encode())
template=Path('examples/polarity')
for filename in ('kit.py','bundle.py','slides.js','slide.html','slide.css','lesson.json','liveqa.py'):
 include_file((template if template.exists()else Path('work/lesson-kit'))/filename,template/filename)
include('env.sh',b'export PYTHONPATH="$PWD${PYTHONPATH:+:$PYTHONPATH}"\n')
include('.gitignore',b'''/work/
/dist/
/output/
/books/
/pack/examples/
/distribution/
/node_modules/
.venv/
__pycache__/
*.pyc
''')
for p in out.rglob('*'):
 if p.is_file() and p not in decisions:
  raise ValueError('unexpected source file, inspect before release '+str(p))
for p,data in decisions.items():
 p.parent.mkdir(parents=True,exist_ok=True)
 if not p.exists() or p.read_bytes()!=data:p.write_bytes(data)
 if p.suffix=='.sh':p.chmod(0o755)
print(len(decisions),'approved source files',sum(len(x) for x in decisions.values())//1024,'KiB')
