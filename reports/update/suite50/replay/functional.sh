#!/usr/bin/env bash
set -eu
d="$1";shift
test -f "$d/control/fixture.json"
export CHEM_DIST="$d/runtime/dist" CHEM_SRC="$d/runtime/src"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
rc=0
for group in "$@";do
    case "$group" in
        local|classroom|playback|layouts|slides|links|export)
            python -B -u "$d/relay.py" "$group" --out "$d" || rc=$?
            ;;
        web)
            python -B -u "$d/batch_html.py" --root "$d" || rc=$?
            ;;
        *) echo "未知组名";exit 2;;
    esac
done
exit "$rc"
