set -eu
export PYTHONDONTWRITEBYTECODE=1
export PYTHONPATH="$PWD/work/vendor:$PWD:$(printenv PYTHONPATH || true)"
mkdir -p work/fresh/data work/fresh/tables work/fresh/tex work/fresh/figures work/fresh/work
cd work/fresh
ln -sf ../../server.so work/server.so
python ../../lab.py grid 3 >data/grid.csv
python ../../lab.py ng 3 >data/ng.csv
python ../../lab.py timed 64 >data/timed.csv
python ../../paired.py 256 >data/paired.csv
python ../../extra.py >data/boundary.csv
python ../../timeline.py >data/timeline.csv
python ../../slh.py >data/slh.csv
python ../../cliff.py
python ../../analyze.py
python ../../display.py
