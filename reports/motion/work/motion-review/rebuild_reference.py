"""Build the independent G3 comparison library in the QA scratch area.

No downloading. Accepts the licensed ChemPotPy 1.0.7 unmodified source only.
Usage: python work/motion-review/rebuild_reference.py [path/to/ClH2_LEPS_ALTG1_1996.f]
"""
from pathlib import Path
from hashlib import sha256
from subprocess import run
from shutil import which
import sys
root=Path('work/potential')
src=Path(sys.argv[1]) if len(sys.argv)>1 else root/'chempotpy/ClH2/ClH2_LEPS_ALTG1_1996.f'
if not src.is_file():
    raise SystemExit('Supply the original ChemPotPy 1.0.7 chempotpy/ClH2/ClH2_LEPS_ALTG1_1996.f file')
data=src.read_bytes().replace(b'\r\n',b'\n')
assert sha256(data).hexdigest()=='909573fe44f551e2ac36d5a84f233ebf7ac23131a43d9701d8aef1b18549b32a'
# PREPOT is a one-time initializer, as specified by the source comment itself.
for line in [b'if(first_time_data) then',b'first_time_data=.false.',b'endif']:
    data=data.replace(b'      !'+line+b'\n',b'      '+line+b'\n',1)
assert sha256(data).hexdigest()=='375536af5258d33d04ece2f63d6817f80113edde8871204ef85fd796e7df2e08'
dest=Path('work/motion-review/native')
dest.mkdir(exist_ok=True)
src2=dest/'clh2g3_local.f';lib=dest/'clh2.so';obj=src2.with_suffix('.o')
src2.write_bytes(data)
options=['-O3','-fno-automatic','-fdefault-real-8','-fdefault-double-8','-fPIC','-std=legacy','-ffixed-line-length-none']
if which('gfortran'):
    run(['gfortran',*options,'-shared',src2,'-o',lib],check=True)
else:
    # Build workstation has a locally extracted GNU Fortran compiler.
    cmd=root/'gfc/usr/bin/x86_64-linux-gnu-gfortran-14'
    if not cmd.is_file():raise SystemExit('Install GNU Fortran and rerun')
    run([cmd,'-B'+str(root/'gfc/usr/lib/gcc/x86_64-linux-gnu/14')+'/',*options,'-c',src2,'-o',obj],check=True)
    run(['gcc','-shared',obj,'-Wl,-l:libgfortran.so.5','-lm','-o',lib],check=True)
print('Reference library built in',lib)
