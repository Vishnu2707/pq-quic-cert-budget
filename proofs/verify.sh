set -eu
cd "$(dirname "$0")"
coqc --version
coqc Recovery.v > kernel.log
test "$(grep -c 'Closed under the global context' kernel.log)" -eq 9
coqchk -silent Recovery
coqc Trace.v > trace.log
test "$(grep -c "Closed under the global context" trace.log)" -eq 6
coqchk -silent Trace
echo "coqchk successful" >> trace.log
echo "coqchk successful" >> kernel.log
sh cproof.sh
python3 controls.py > controls.log
cat controls.log
