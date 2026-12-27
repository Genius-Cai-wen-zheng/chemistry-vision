#!/usr/bin/env bash
# 用法：从项目根目录运行 bash path/to/run.sh [DATA_DIR] [PPTX] [RESULT_DIR]
set -euo pipefail
here=$(cd -- "$(dirname -- "$0")" && pwd)
data=$(realpath -- "${1:-dist/data}")
deck=$(realpath -- "${2:-output/Polarity-3D.pptx}")
out=$(realpath -m -- "${3:-$here/results}")
mkdir -p -- "$out"
sandbox=$(mktemp -d "$out/.blender-tmp.XXXXXXXX")
trap 'rm -rf -- "$sandbox"' EXIT
export HOME="$sandbox" TMPDIR="$sandbox" XDG_CONFIG_HOME="$sandbox" XDG_CACHE_HOME="$sandbox"
export BLENDER_USER_CONFIG="$sandbox" BLENDER_USER_SCRIPTS="$sandbox" BLENDER_USER_DATAFILES="$sandbox"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
blender=${BLENDER:-/usr/bin/blender}
phase=${PHASE:-all}
[[ -f "$data/library.json" && -f "$data/models.json" && -f "$deck" ]] || {
  echo "请指定 DATA_DIR、PPTX 和可选的 RESULT_DIR。" >&2
  exit 2
}
case "$phase" in all|audit|render|summary) ;; *) echo 'PHASE = all | audit | render | summary' >&2; exit 2;; esac
run_blender_audit_phase() {
  nice -n 16 "$blender" --factory-startup -b -t 1 --disable-autoexec --python-exit-code 17 \
    -P "$here/$1.py" -- "$data" "$deck" "$out"
}
if [[ "$phase" = all || "$phase" = audit ]]; then run_blender_audit_phase audit; fi
if [[ "$phase" = all || "$phase" = render ]]; then run_blender_audit_phase render; fi
if [[ "$phase" = all || "$phase" = summary ]]; then nice -n 16 python3 "$here/summary.py" "$data" "$deck" "$out"; fi
