#!/usr/bin/env bash
set -eu
d="$1"
export CHEM_DIST="$d/runtime/dist" CHEM_SRC="$d/runtime/src" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
rc=0
python -B -u "$d/angle_recheck.py" --root "$d" --part cpu --only 3840 --name angles-4k > "$d/supplement/angles-4k.log" 2>&1 || rc=$?
tail -5 "$d/supplement/angles-4k.log"
python -B -u "$d/angle_recheck.py" --root "$d" --part files --name angles-firefox > "$d/supplement/angles-firefox.log" 2>&1 || rc=$?
tail -5 "$d/supplement/angles-firefox.log"
for key in transition fragments;do
    test ! -e "$d/supplement/angles-$key.json"
    date -u
    python -B -u "$d/angle_$key.py" --root "$d" > "$d/supplement/angles-$key.log" 2>&1 || rc=$?
    head -3 "$d/supplement/angles-$key.log"
done
exit "$rc"
