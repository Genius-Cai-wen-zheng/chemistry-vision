#!/usr/bin/env bash
set -eu
d="$1"
export CHEM_DIST="$d/runtime/dist" CHEM_SRC="$d/runtime/src" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
mkdir -p "$d/supplement"
r=0
for v in Auto Canvas WebGL;do
    python -B -u "$d/pinch_trial.py" --root "$d" --mode "$v" > "$d/supplement/pinch-$v.log" 2>&1 || r=$?
    head -8 "$d/supplement/pinch-$v.log"
done
exit "$r"
