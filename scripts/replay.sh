set -eu
export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
mkdir -p work
python check.py
(cd h1 && sha256sum -c SHA256SUMS >/dev/null && python reduce.py >../work/reduction.txt && python verify.py >../work/archive.txt && diff -u evidence/reduction.log ../work/reduction.txt && diff -u evidence/verify.log ../work/archive.txt && sha256sum -c SHA256SUMS >/dev/null)
python analyze.py >work/numbers.txt
python replication.py >work/replication.txt
python display.py
python check.py generate
python check.py
