#!/usr/bin/env bash
# Invoke only in the separate low-load observation window.
set -eu
d="$1"
unset CHEM_DIST CHEM_SRC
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
CHEM_DIST="$d/runtime/dist" python -B "$e/relay.py" stability --out "$d" || rc=$?
python -B "$e/diagnostics.py" "$d/low/control/finish.json"
python -B "$e/metrics.py" "$d"
exit "$rc"
