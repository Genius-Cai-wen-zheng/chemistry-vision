#!/usr/bin/env bash
set -eo pipefail
unset CHEM_SRC CHEM_DIST
d="${1:-work/seewo-audit/suite48}"
test -s "$d/control/sensor.json"
test -s "$d/control/local.json"
test -s "$d/raw/step-references.json"
test -s "$d/raw/media.json"
test ! -d "$d/developer"
mkdir -p "$d/developer/raw"
for k in launchers scope-boundary step-references;do
    mv "$d/raw/$k.json" "$d/raw/$k.log" "$d/developer/raw/"
done
test -s "$d/control/fixture.json" || python -B "$d/fixture.py" --repo work/repo --science work/seewo-audit/science48 --out "$d"
export CHEM_DIST="$d/runtime/dist"
python -B "$d/relay.py" native --out "$d"
