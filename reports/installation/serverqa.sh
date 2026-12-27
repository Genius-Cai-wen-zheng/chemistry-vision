#!/bin/bash
set -eu
source env.sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export GOMAXPROCS=3
r=work/ver44
run_suite() {
  local label=$1
  shift
  local rc=0
  echo "$(date -u +%T) Begin $label"
  taskset -c 2,3,4 nice -n 6 "$@" >"$r/qa-$label.log" 2>&1 || rc=$?
  echo "$rc $(date -u +%H%M%S) $label $*" >> "$r/serverqa.tsv"
  tail -c170 "$r/qa-$label.log"
  echo "End $rc $(date -u +%T)"
}
(
source work/wineenv.sh
run_suite portable python -u tools/portableqa.py --wine
run_suite win32 python -u tools/mcpcheck.py --wine --all
)
run_suite linux python -u tools/mcpcheck.py --all
run_suite private python -u tools/personalqa.py --online
run_suite provision python -B -u acceptance/personal_materials.py --fresh --all --strict --output work/ver44/personal
export URL=http://127.0.0.1:50761/
run_suite download python -u tools/downloadqa.py
run_suite cue python -u tools/kimi_dialog_qa.py
run_suite profile env NAME=v44p python -u tools/mineQA.py
