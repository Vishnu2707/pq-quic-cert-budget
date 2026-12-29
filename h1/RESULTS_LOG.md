# PQC migration study log

**Scope** | Phase 0 only. Decision A requested by the author. All inputs are archived lab observations.

1. Local preregistration c766212 fixed hypotheses, primary definitions, negative cases and decision rules before the new reduction. The older aggregate results were already known. No new trials were run.
2. Verified the 46 baseline manifest entries, the two worker shards and all four arm memberships. Extracted only default records. Rerunning the bitmap classifier reproduced 4,536 attempts, 9,092 CRYPTO-bearing reads, 1,691 all-new requests and 162 repeated-only requests. One attempt lacked observable CRYPTO. See evidence/extract.log and evidence/reduction.log.
3. Split deliveries contributed 1,475 of 1,691 all-new requests. A counterexample meets the stop rule. On ngtcp2/BoringSSL the 221-byte K0 and ordinary 1,439-byte K2 configurations each triggered 216 times in 216 attempts. The K0 call occurred with temporary gaps within a single UDP delivery. On Clean, all 24 K0 trials had a request but no recorded probe PING.
4. OpenSSL had 0/163 K0 versus 33/161 K1. All 20 Clean K1 deliveries were split with zero all-new requests. The comparison varies across implementations and does not identify a causal effect. The raw sample has no size-matched classical K4 client.
5. The independent set reconstruction agreed with the bitmap method on every classified connection. A separate one-shot replay of the first nonadvancing frame predicted the logged callback on all 9,092 reads. One connection (block 2608) had a repeat-triggered request before a later gap. The replay correctly consumed its latch before that gap. This is a reconstruction on the same data.
6. A post hoc check of Clean ngtcp2/BoringSSL trials found a probe PING somewhere in 0/24 K0 and 23/23 ordinary K2 attempts. The PING counter covers timer probes through the endpoint. This observation is distinct from the all-new callback endpoint.
7. Stopped after Phase 0. No new handshake experiments, external contacts or submissions. Later work requires an explicit go-ahead.
