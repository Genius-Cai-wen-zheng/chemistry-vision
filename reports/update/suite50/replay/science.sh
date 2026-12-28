#!/usr/bin/env bash
set -eu
d="$1";s="$2";repo="$3"
test -f "$d/control/fixture.json"
export CHEM_DIST="$d/runtime/dist" CHEM_SRC="$d/runtime/src"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B "$s/release_check.py" "$s" "$d/runtime" "$repo/distribution.json" before
python -B "$s/page_bytes.py" "$s" "$d/runtime" > "$s/page-bytes.log"
python -B -u acceptance/run.py --group baseline --group science --out "$s" > "$s/run.log" 2>&1
python -B "$s/release_check.py" "$s" "$d/runtime" "$repo/distribution.json" after
python -B "$s/report.py" "$s" "$d/runtime"
node "$s/viewer_check.cjs" "$s" >"$s/viewer-check.log"
