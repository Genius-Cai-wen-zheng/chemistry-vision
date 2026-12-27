set -eu
cd "$(dirname "$0")"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python surface.py
python shape_check.py
python replay.py
python verify_axis.py
python glyphs.py
python symbols.py
python subpixel.py
python raster.py
python line_depth.py
python overlap.py
python sweep.py
python results.py
python report.py
python check_gallery.py
python inventory.py --write
python inventory.py
