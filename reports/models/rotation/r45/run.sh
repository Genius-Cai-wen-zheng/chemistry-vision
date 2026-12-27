set -eu
cd "$(dirname "$0")"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
export TMPDIR="$PWD/.scratch"
mkdir -p "$TMPDIR"
trap 'rmdir "$TMPDIR" || true' EXIT
python audit.py "$@"
