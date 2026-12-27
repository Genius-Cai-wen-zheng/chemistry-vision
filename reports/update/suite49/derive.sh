#!/usr/bin/env bash
set -eu
d="$1";project="$2";prior="$3";tools=$(dirname "$0")
test -f "$d/raw/review-sources.json" && test -f "$d/steps.csv"
test ! -f "$d/raw/reexport.log"
test ! -f "$d/raw/step-references.log"
export CHEM_SRC="$project/src" CHEM_DIST="$d/runtime/dist"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 GOMAXPROCS=1 PYTHONDONTWRITEBYTECODE=1
rc=0
probe(){
    tag=$1;shift
    test ! -f "$d/raw/$tag.log"
    echo "$tag" "$(date -u +%FT%TZ)"
    python -B -u "$@" > "$d/raw/$tag.log" 2>&1 || rc=$?
    tail -3 "$d/raw/$tag.log"
}
probe fit "$tools/fit.py" --root "$d"
probe reexport "$tools/reexport.py" --root "$d" --prior "$prior"
probe printed-pages acceptance/printed_pages.py --out "$d/raw"
probe step-references acceptance/step_references.py --out "$d/raw"
date -u +%FT%TZ
exit "$rc"
