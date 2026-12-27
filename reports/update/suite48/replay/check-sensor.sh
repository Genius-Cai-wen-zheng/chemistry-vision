#!/usr/bin/env bash
# Run from the project root after source env.sh, with the working folders below.
set -eo pipefail
unset CHEM_SRC CHEM_DIST
d="${1:-work/seewo-audit/suite48}"
python -B "$d/relay.py" explicit --case scope_boundary --name clean --out "$d/sensor-clean"
python -B "$d/sensor_check.py" --out "$d"
