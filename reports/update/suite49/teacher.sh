#!/usr/bin/env bash
# From the project root. Keep the first single-core control run intact.
set -eu
d="$1"; project="$2"; tools=$(dirname "$0")
test -f "$d/runtime/dist/app.js"
test -f "$d/runtime/work/chemview"
test ! -d "$d/page-retry"
test ! -f "$d/raw/presentation.json"
export CHEM_SRC="$project/src" CHEM_DIST="$d/runtime/dist"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 GOMAXPROCS=1 PYTHONDONTWRITEBYTECODE=1
rc=0
probe(){
    tag=$1;shift
    test ! -f "$d/raw/$tag.log"
    echo "$tag" "$(date -u +%FT%TZ)"
    python -B -u "$@" > "$d/raw/$tag.log" 2>&1 || rc=$?
    tail -4 "$d/raw/$tag.log"
}
probe retry "$tools/page_retry.py" --dist "$CHEM_DIST" --out "$d/page-retry" --engine chromium --width 3840
probe retry-proof "$tools/page_assess.py" --pages "$d/page-retry" --out "$d/pages-retry.json" --proofs
probe edges "$tools/edges.py" --root "$d"
probe narrow "$tools/narrow.py" --root "$d"
probe narrow-proof "$tools/page_assess.py" --pages "$d/page-narrow" --out "$d/pages-narrow.json" --proofs
probe presentation acceptance/presentation.py --out "$d/raw"
probe portable acceptance/portable.py --out "$d/raw"
probe inline-export acceptance/inline_export.py --out "$d/raw"
probe inline-gestures-auto acceptance/inline_gestures.py --out "$d/raw" --engine Auto
probe app-pen acceptance/app_pen.py --out "$d/raw"
probe app-fast acceptance/app_fast.py --out "$d/raw"
probe browser-modes acceptance/browser_modes.py --out "$d/raw"
probe board acceptance/board.py --out "$d/raw"
probe field-export acceptance/field_export.py --out "$d/raw"
date -u +%FT%TZ
exit "$rc"
