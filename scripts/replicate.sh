set -eu
mkdir -p work/test
export PYTHONPATH="$PWD/work/vendor:$PWD:$(printenv PYTHONPATH || true)"
python paired.py 256 0 >work/test/recheck.csv
python paired.py 256 256 >work/test/fresh.csv
mkdir -p work/test/data work/test/tables
cd work/test
ln -sf ../recheck.csv data/recheck.csv
ln -sf ../fresh.csv data/fresh.csv
for f in grid ng timed paired;do ln -sf ../../../data/$f.csv data/$f.csv;done
python ../../replication.py
