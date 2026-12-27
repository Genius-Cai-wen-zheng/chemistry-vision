#!/usr/bin/env bash
# Usage: bash work/mesh-audit/run.sh
# Serve a local dist at http://127.0.0.1:3547/ first.
set -euo pipefail
cd "$(dirname "$0")/../.."
source env.sh
export OPENBLAS_NUM_THREADS=1
cd work/mesh-audit
curl --silent --show-error --fail -I http://127.0.0.1:3547/index.html >/dev/null
node snapshot.cjs
python check_glb.py
python capture.py
python analyze_frames.py
python end_on.py

python summarize.py
