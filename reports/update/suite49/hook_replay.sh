#!/usr/bin/env bash
set -eu
E=$(dirname "$0")
O="$1"; B="$2"; A="$3"
mkdir -p "$O/raw"
unset CHEM_SRC CHEM_DIST
python -B "$E/hook_replay.py" --source "$B" --version before --out "$O/raw/before.json"
rc=0
python -B "$E/hook_replay.py" --source "$A" --version after --out "$O/raw/after.json" || rc=$?
CHEM_DIST="$A/dist" CHEM_SRC="$A/src" python -B acceptance/scope_boundary.py --out "$O/raw" || rc=$?
exit "$rc"
