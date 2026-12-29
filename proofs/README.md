# Reproducing the receiver assurance checks

From the complete bundle root, run:

    sh proofs/verify.sh

Use Python 3, Coq 8.20.1 (the pre-renaming distribution of Rocq, including coqc and coqchk) and CBMC 6.11.0 on x86-64 Linux. Put all three on PATH. No network or cryptographic keys are needed for the checks. Keep proofs/ adjacent to research/. Verify the SHA256SUMS manifest before running, since logs are regenerated.

* Recovery.v proves union, duplicate characterization, concatenation, existence of a fresh byte, pointwise equivalence under equal offset sets, replay, probe eligibility, prior history and frame partitioning. Each Print Assumptions result must report closure. The final coqchk checks the compiled proof library independently of the tactic script.
* extract.py copies the original C observer and post-read conditional from research/adapter.c into extracted.h. The input digest is e6858d507a817a4225074cbb3c3aed56c52b9a8e97ec7df2f9bff39cdfcfcd54. Check this against research/design.sha256. The C wrapper gives the guard an arbitrary return status. It substitutes counters for the probe side effect and initializes instrumentation counters to zero.
* harness.c checks arbitrary initial map contents and normalized Boolean flags. The step entry uses a singleton range, the boundary entry covers ordered empty or over-limit ranges, and the guard entry checks the disposition of a pending request. cproof.sh explicitly enables unwinding assertions. Only the first entry needs a loop iteration. Do not sum property counts across entries, which include repeated and unreachable library instrumentation.
* controls.py creates temporary mutated copies, requires the intended failed property for each and leaves the original implementation untouched.

The proof treats each list as visits in a single datagram. The model abstracts the accepted offsets and the eligibility/fallback flags. There is no mechanized C-to-Coq translation, proof of the compiler, unbounded C loop, packet parser, reset discipline, caller, transport stack or cipher. The checks cannot establish a bound on network delay. These proof and negative-control runs do not enter the transaction count.

Tool references: https://rocq-prover.org/ and https://github.com/diffblue/cbmc/releases/tag/cbmc-6.11.0

## Trace extension

Compile Recovery.v first. Trace.v adds a structural loop on a natural-number range, folds it over a datagram with sticky overflow, and counts suppressions over a list of reads in one bitmap lifetime. The potential is the number of unset bits in [0,L). Eligibility is an input, not a theorem about the network. Six named conclusions in Trace.v are checked for closure in addition to the original nine. The sixth result rules out suppression for a single frame at or below a fully marked contiguous frontier when eligibility implies that end test. Replay and eligibility do not imply handshake completion.

The fourth CBMC harness extracts the per-read reset statement and applies it to two simulated reads of one symbolic byte. The first read can also include an excessive range. Each read succeeds and has a pending probe. A fifth mutation omits the novelty reset. This checks reset semantics under the harness schedule, not the real caller or a complete C implementation. The extraction covers adapter.c. The separate six-policy experimental adapter is not verified by these harnesses.
