# Does a hybrid key share explain early QUIC probe requests?

**Decision A | Stop after Phase 0**  
Vishnu Ajith, Quentangle, United Kingdom

## Finding

The pooled “mostly” prediction holds, but the client-side explanation fails the prespecified counterexample test. The same ngtcp2/BoringSSL build triggered the optional early request in **216 of 216** X25519-only attempts and **216 of 216** ordinary dual-share attempts. The classical message occupied one observed datagram. The dual-share message needed two. The result persists on the Clean profile and in the subset with no recorded upstream drops.

The distinction matters for PQ migration. Larger hybrid messages changed how many datagrams carried the ClientHello in these configurations. The receiver could also encounter a gap while handling a single datagram. Different clients created different opportunities for that to happen. A split was neither necessary nor sufficient for a request.

## What was counted

The analysis used the two archived Decision A worker logs. Their names identify processes, not treatments. I verified 46 baseline checksums and 4,536 complete four-arm blocks before selecting the default server arm R0. I kept all 4,536 attempts. One ngtcp2/GnuTLS attempt lost all three upstream transmissions and supplied no ClientHello. It is marked unknown. No new network tests were run.

An all-new request is the optional early callback on a UDP read with nonempty Initial CRYPTO offsets disjoint from the history before that read. The classification applies to the whole read. It is a proxy for a premature request. It says nothing by itself about actual retransmission, latency or wasted bytes. All 1,691 such requests found no outstanding handshake CRYPTO. The remaining 162 default callbacks were on repeated-only reads.

For a ClientHello of H bytes, I counted UDP reads contributing at least one new offset until [0,H) was covered. I also counted every CRYPTO-bearing read up to that point, including pure repeats. The logs describe what reached the server. They cannot reconstruct a client's original sends after loss. Tables use the contributing count. H is the TLS message length, not UDP payload length. The analysis uses the observed TLS group identifiers. K0 means X25519 alone (29). K1 means X25519MLKEM768 alone (4588). K2 offers both. The GnuTLS pair of X25519 and P-256 (29 and 23) is a separate classical control.

## Direct comparisons

| Client and option | H in bytes | Contributing datagrams | All-new requests | Rate |
| --- | ---: | ---: | ---: | ---: |
| ngtcp2/BoringSSL K0 | 221 | 1 | 216/216 | 100% |
| ngtcp2/BoringSSL K2 | 1,439 | 2 | 216/216 | 100% |
| ngtcp2/BoringSSL K2 with ECH GREASE | 1,629 to 1,725 | 2 | 216/216 | 100% |
| OpenSSL K0 | 272 | 1 | 0/163 | 0% |
| OpenSSL K1 | 1,448 | 2 | 33/161 | 20.50% |
| OpenSSL K2 | 1,494 | 2 | 25/163 | 15.34% |
| OpenSSL K2 with long ALPN | 3,102 | 3 or 4 | 49/161 | 30.43% |

Only OpenSSL supplied the exact K0 and K1 comparison. The OpenSSL association is consistent with H1. Its Clean subset shows why split delivery alone cannot predict a request. There were zero all-new requests in 17 K0, 20 K1 and 18 ordinary K2 attempts. On ngtcp2/BoringSSL the exact K0 versus K1 contrast is unavailable. Its ordinary K2 comparison meets the plan's alternative same-build stop criterion. The no-upstream-drop subset gave 173/173 for K0 and 160/160 for ordinary K2. These are descriptive, unpaired comparisons across settings. The original arm randomization did not randomize K0 against K1 or K2 within a block.

| Other client and option | H in bytes | Contributing datagrams | All-new requests | Rate |
| --- | ---: | ---: | ---: | ---: |
| aioquic K2 | 1,465 | 2 | 61/326 | 18.71% |
| aioquic K2 with long ALPN | 3,073 | 3 | 101/322 | 31.37% |
| ngtcp2/GnuTLS classical pair | 362 | 1 | 0/647 | 0% |
| picoquic K1 | 1,450 to 1,453 | 2 | 119/648 | 18.36% |
| quic-go K1 | 1,473 to 1,488 | 2 | 213/213 | 100% |
| quic-go K2 | 1,511 to 1,526 | 2 | 218/218 | 100% |
| quic-go K2 with long ALPN | 3,119 to 3,134 | 3 | 217/217 | 100% |
| quiche K2 | 1,477 | 2 | 7/648 | 1.08% |

## The pooled association

| Contributing datagrams | Attempts | All-new requests | Rate |
| ---: | ---: | ---: | ---: |
| 1 | 1,026 | 216 | 21.05% |
| 2 | 2,809 | 1,108 | 39.44% |
| 3 | 699 | 366 | 52.36% |
| 4 | 1 | 1 | 100% |
| Unknown | 1 | 0 | Undefined |

Among classified attempts, split deliveries had 1,475/3,509 requests (42.03%). Single deliveries had 216/1,026 (21.05%). Of all 1,691 requests, 1,475 (87.23%) occurred with split delivery. The single four-datagram case cannot establish a trend. In 19 quiche attempts two contributing reads took three observed reads to complete. In one aioquic attempt three contributing reads took four.

| H in bytes | Requests / attempts | Rate |
| --- | ---: | ---: |
| At most 1,200 | 216/1,026 | 21.05% |
| 1,201 to 1,452 | 283/542 | 52.21% |
| Above 1,452 | 1,192/2,967 | 40.18% |

The length bands are descriptive. For instance, the 1,439-byte K2 message already required two observed datagrams. The archive has no deliberately size-matched classical K4 or K3 group. Every classified hybrid observation was split and every classified classical observation used one contributing datagram. This confounds key-share choice with splitting. The build mix further changes the pooled rates. The logs cannot identify an ML-KEM-specific effect beyond length and layout.

## What triggered the call

In block 182, Clean seed 970060, a 221-byte classical ClientHello arrived in one UDP read. The first of eleven ranges was [137,151). The seventh was [0,110). The union covered the entire message. When processing the first range, aioquic could deliver nothing to TLS yet. The default receiver requested a probe before the remaining frames closed the gap. This attempt recorded no probe PING. See evidence/example.json.

A frame-order replay predicted the recorded callback on all 9,092 reads by firing once on the first frame that failed to advance the contiguous prefix. A separate reconstruction using byte sets checked the bitmap results. In 1,131 all-new request reads a gap remained after the read. In 560 the gap had closed by then, including all 216 one-datagram cases. One repeated-only request in block 2608 consumed the latch before a subsequent gap. This prevents treating every later gap as a fresh opportunity.

**Exploratory observation.** On Clean, the BoringSSL variants had requests in 24/24 classical and 23/23 ordinary hybrid attempts. The count of attempts recording at least one probe PING was 0/24 and 23/23, respectively. The PING counters include timer probes through the observed endpoint. They do not establish which request caused a transmission. Credential choices were not matched across these two sets. This finding motivates a question about actual credit consumption even though H1 fails for request incidence.

## Recommendation

Reframe the proposed paper around **The Post-Quantum Certificate Budget in QUIC**. Make the main question whether the additional credit from a larger hybrid ClientHello offsets the authenticated server flight, and which permissible chain choices avoid a wait for more credit. Retain the gap observation as an implementation caveat. If authorized, instrument each optional request through PING creation, packet emission and the next credit decision. Treat that as a new hypothesis. Distinguish a zero balance from a send that was actually prevented.

H2, H3 and H4 remain untested under the new plan. No new paper, upstream draft or follow-on experiment was produced at this stop. The complete tables by exact H, group, client variant, delivery count and path are in the accompanying archive.
