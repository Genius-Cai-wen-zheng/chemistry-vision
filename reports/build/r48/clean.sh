#!/bin/bash
set -emu
set -o pipefail
source env.sh
root=$PWD
dir="$PWD/work/final-source"
export PYTHONPATH=.:"$root/work/pylib"
export GOMAXPROCS=2 OPENBLAS_NUM_THREADS=1
test ! -e "$dir"
cp -pr "$PWD/work/repo/source" "$dir"
cd "$dir"
source env.sh
run_clean() {
  echo "== $(date -u +%T)" "$@"
  taskset -c 0,4 nice -n 15 "$@"
  echo "-- $(date -u +%T) complete"
}
run_clean node -v
run_clean go version
run_clean python -V
run_clean python tools/restore.py --from ../repo
run_clean npm ci --no-audit --no-fund
run_clean bash build.sh
run_clean python tools/restore.py --from ../repo --verify
run_clean npm test
run_clean python tools/model_pack.py
run_clean cmp output/ChemistryVision-3D.html "$root/output/ChemistryVision-3D.html"
run_clean bash tools/server.sh
run_clean sha256sum work/chemview dist/chemview.exe
run_clean cmp dist/chemview.exe "$root/dist/chemview.exe"
run_clean npm run test:server
run_clean work/chemview --root "$PWD/dist" verify
run_clean python tools/restore.py --from ../repo --verify
run_clean python -B ../ver48/hostcheck.py
run_clean python tools/restore.py --from ../repo --verify
echo Finished
