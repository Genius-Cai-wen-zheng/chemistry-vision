#!/usr/bin/env bash
# Run with Bash, Python 3.12+, Linux Chromium and Playwright's Firefox.
set -euo pipefail
if [[ $# -lt 2 ]]; then
  printf '%s\n' 'Usage: bash rerun.sh /project/root /path/ChemistryVision-3D.html [new-output-directory]' >&2
  exit 2
fi
HERE="$(cd "$(dirname "$0")" && pwd)"
export CHEMISTRY_ROOT="$(cd "$1" && pwd)"
export AUDIT_PATH="$(realpath "$2")"
export ANGLE_OUTPUT="$(realpath -m "${3:-$CHEMISTRY_ROOT/work/angle-replay-$(date -u +%Y%m%dT%H%M%SZ)}")"
cd "$CHEMISTRY_ROOT"
if [[ -f env.sh ]]; then source env.sh; fi
export PYTHONPATH="$CHEMISTRY_ROOT:$CHEMISTRY_ROOT/work/pylib:${PYTHONPATH:-}"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 TMPDIR="$ANGLE_OUTPUT/tmp"
if [[ -f "$ANGLE_OUTPUT/evidence.sha256" || -f "$ANGLE_OUTPUT/inputs.sha256" ]]; then
  echo "Use a fresh output directory to keep existing evidence intact." >&2
  exit 2
fi
mkdir -p "$TMPDIR"
cd "$HERE"
run_angle_check() {
  echo "[$(date -u +%H:%M:%S)] $*"
  if [[ -n "${ANGLE_CPU:-}" ]]; then taskset -c "$ANGLE_CPU" nice -n 7 python -u "$@"
  else python -u "$@"; fi
}
sha256sum "$AUDIT_PATH"
for part in geometry focus_cases check_focus bulk retake before_after trusted candidate_sizes touch mirror small trajectory perspective timing recover_case axis_probe replay_prior ray controls candidate_verify; do
  run_angle_check "$part.py"
done
run_angle_check bulk_fit.py all
for part in occluded summarize depth_check joint_depth exceptions motion_fit check_extra perspective_fit verdict; do
  run_angle_check "$part.py"
done
echo "Results: $ANGLE_OUTPUT"
