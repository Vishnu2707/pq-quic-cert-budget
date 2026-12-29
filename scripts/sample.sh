set -eu
export PYTHONDONTWRITEBYTECODE=1
PYTHONPATH=${PYTHONPATH:-}
export PYTHONPATH="$PWD/work/vendor:$PYTHONPATH"
mkdir -p work/sample/data work/sample/tables work/sample/figures work/sample/tex
python lab.py grid 1 >work/sample/data/grid.csv
python lab.py ng 1 >work/sample/data/ng.csv
python lab.py timed 4 >work/sample/data/timed.csv
python paired.py 256 >work/sample/data/paired.csv
python extra.py >work/sample/data/boundary.csv
python timeline.py >work/sample/data/timeline.csv
python slh.py >work/sample/data/slh.csv
export PYTHONPATH="$PWD:$PYTHONPATH"
cd work/sample
mkdir -p work; ln -sf ../../server.so work/server.so
python ../../cliff.py
python ../../analyze.py
python ../../display.py
wc -l data/*.csv
