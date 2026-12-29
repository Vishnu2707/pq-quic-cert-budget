set -eu
python3 extract.py
cbmc --version
for entry in step boundary guard two_reads; do
 cbmc harness.c --function "$entry" --unwind 2 --unwinding-assertions --bounds-check --pointer-check --signed-overflow-check --unsigned-overflow-check --undefined-shift-check --conversion-check --trace > "$entry.log" || { tail -40 "$entry.log";exit 1; }
 grep 'VERIFICATION SUCCESSFUL' "$entry.log"
done
