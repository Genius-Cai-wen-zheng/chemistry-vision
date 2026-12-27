#!/usr/bin/env bash
# One foreground browser suite at a time. No performance runs.
set -eu
d="$1"; shift
test -f "$d/control/fixture.json"
test -s "$d/runtime/work/chemview"
unset CHEM_SRC CHEM_DIST
summary=0
for key in "$@"; do
    case "$key" in
        source|export) export CHEM_DIST="$d/runtime/dist" ;;
        slides|classroom|layouts|playback) unset CHEM_DIST ;;
        *) echo "仅接受功能组名称"; exit 2 ;;
    esac
    python -B "$d/relay.py" "$key" --out "$d" || summary=$?
done
exit "$summary"
