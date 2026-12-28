#!/usr/bin/env bash
set -eu
d="$1"
export CHEM_DIST="$d/runtime/dist" CHEM_SRC="$d/runtime/src" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
rc=0
for key in contact sites;do
    test ! -e "$d/supplement/angles-$key.json"
    date -u
    python -B -u "$d/angle_$key.py" --root "$d" > "$d/supplement/angles-$key.log" 2>&1 || rc=$?
    head -4 "$d/supplement/angles-$key.log"
done
exit "$rc"
