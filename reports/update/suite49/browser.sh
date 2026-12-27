#!/usr/bin/env bash
# Single queue. Preserve the first observation, even when a subsequent check fails.
set -eu
d="$1"; project="$2"; tools="$(dirname "$0")"
test -f "$d/runtime/dist/app.js"
test ! -f "$d/raw/step-pages.json"
test ! -f "$d/raw/review-sources.json"
test ! -d "$d/page-control"
test ! -d "$d/page-gpuoff"
mkdir -p "$d/raw"
rc=0
export CHEM_SRC="$project/src" CHEM_DIST="$d/runtime/dist"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 GOMAXPROCS=1 PYTHONDONTWRITEBYTECODE=1
observe(){
    log="$1";shift
    test ! -f "$d/raw/$log.log"
    date -u +%FT%TZ
    echo "$log"
    python -B -u "$@" > "$d/raw/$log.log" 2>&1 || rc=$?
    tail -8 "$d/raw/$log.log"
}
observe pages "$tools/page_number.py" --dist "$CHEM_DIST" --out "$d/page-control"
observe proof "$tools/page_assess.py" --pages "$d/page-control" --out "$d/pages-summary.json" --proofs
observe gpuoff "$tools/page_retry.py" --dist "$CHEM_DIST" --out "$d/page-gpuoff" --engine chromium --width 3840 --width 1024 --disable-gpu
observe extra "$tools/page_assess.py" --pages "$d/page-gpuoff" --out "$d/pages-gpuoff.json" --proofs
observe review-sources acceptance/review_sources.py --out "$d/raw"
observe step-pages acceptance/step_pages.py --out "$d/raw"
date -u +%FT%TZ
exit "$rc"
