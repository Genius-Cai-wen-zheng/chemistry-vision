#!/usr/bin/env bash
set -eu
d="$1"
export CHEM_DIST="$d/runtime/dist" CHEM_SRC="$d/runtime/src"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
mkdir -p "$d/supplement"
flags=0
for mode in gpu cpu files;do
  test ! -e "$d/supplement/angles-$mode.json"
  date -u
  python -B -u "$d/angle.py" --root "$d" --part "$mode" > "$d/supplement/angles-$mode.log" 2>&1 || flags=$?
  tail -8 "$d/supplement/angles-$mode.log"
done
python -B -u "$d/page_number.py" --dist "$d/runtime/dist" --out "$d/page-control" > "$d/supplement/page-control.log" 2>&1 || flags=$?
python -B "$d/page_assess.py" --pages "$d/page-control" --out "$d/control/r50-page.json" --proofs >> "$d/supplement/page-control.log" 2>&1 || flags=$?
tail -10 "$d/supplement/page-control.log"
exit "$flags"
