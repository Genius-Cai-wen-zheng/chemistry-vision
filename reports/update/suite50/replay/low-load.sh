#!/usr/bin/env bash
# Invoke only in the separate low-load observation window.
set -eu
d="$1"
export CHEM_DIST="$d/runtime/dist" CHEM_SRC="$d/runtime/src" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 GOMAXPROCS=1
e="$(dirname "$0")"
test -s "$d/raw/presentation/materials.json"
test -s "$d/control/fixture.json"
mkdir -p "$d/low/raw/presentation"
for f in "$d"/raw/presentation/V*.html "$d/raw/presentation/materials.json"; do
    ln "$f" "$d/low/raw/presentation/"
done
rc=0
python -B "$e/diagnostics.py" "$d/low/control/start.json"
python -B "$e/relay.py" explicit --name low --case browser_modes --case portable --out "$d/low" || rc=$?
# Reference thresholds may be exceeded. Retain all measurements before reporting.
python -B "$e/diagnostics.py" "$d/low/control/pre-touch.json"
python -B "$e/relay.py" stability --out "$d" || rc=$?
python -B "$e/diagnostics.py" "$d/low/control/finish.json"
python -B "$e/metrics.py" "$d"
exit "$rc"
