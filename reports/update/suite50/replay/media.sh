#!/usr/bin/env bash
set -eu
d="$1"
test -f "$d/control/fixture.json"
test ! -f "$d/raw/media.log"
export CHEM_DIST="$d/runtime/dist" CHEM_SRC="$d/runtime/src"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
date -u +%FT%TZ
python -B -u acceptance/media.py --out "$d/raw" >"$d/raw/media.log" 2>&1
date -u +%FT%TZ
tail -4 "$d/raw/media.log"
