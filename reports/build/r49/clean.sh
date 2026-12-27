#!/usr/bin/env bash
# Bash on Linux. Run in a new empty location. Supply a checked-out repo as argument.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
repo=$(cd "${1:?provide checkout path}" && pwd)
job=$(mktemp -d "${TMPDIR:-/tmp}/cv-rebuild-XXXXXXXX")
echo "$job"
mkdir "$job/ver49"
cp "$here"/{hostcheck.py,shelf_compare.py} "$job/ver49/"
ln -s "$repo" "$job/repo"
cp -pr "$repo/source" "$job/clean49"
cd "$job/clean49"
source env.sh
export GOMAXPROCS=2 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
unset TMPDIR
run_clean() {
  echo "== $(date -u +%T)" "$@"
  "$@"
  echo "-- $(date -u +%T) complete"
}
run_clean node -v
run_clean go version
run_clean python -V
run_clean sha256sum ../repo/distribution.json
run_clean python -B tools/restore.py --from ../repo
run_clean npm ci --no-audit --no-fund
run_clean bash build.sh
run_clean python -B tools/restore.py --from ../repo --verify
run_clean npm test
run_clean python -B tools/model_pack.py
run_clean python -B ../ver49/shelf_compare.py ../repo/reports/models output
run_clean bash tools/server.sh
run_clean sha256sum work/chemview dist/chemview.exe
run_clean cmp dist/chemview.exe ../repo/runtime/windows-amd64/chemview.exe
run_clean npm run test:server
run_clean work/chemview --root "$PWD/dist" verify
run_clean python -B tools/restore.py --from ../repo --verify
run_clean python -B ../ver49/hostcheck.py
run_clean python -B tools/restore.py --from ../repo --verify
echo Finished
