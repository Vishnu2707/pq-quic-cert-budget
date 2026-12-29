# Narrow server review

Question: Can an initially out-of-order fragment with only new offsets take the early duplicate-CRYPTO acceleration path? This is narrower than asking if a server sends anything. data/order.csv records clean and reordered local connections at D=1200. The opening is a natural two-datagram K1 emission from the same isolated TLS driver. Delaying delivery of its first datagram by one millisecond reverses the two reads. For each server the relevant row is K=1, swap=1, arm=0. No public endpoints were contacted. Source digests are in refs/source-digests.txt.

| Stack | Source location | Observation and evidence |
|---|---|---|
| aioquic 1.10.0 | quic/connection.py 2595 to 2676 and stream.py 134 to 170 | Yes. The gap returns no contiguous event. One all-new request on reversed K1, zero on ordered K1. See h1/AIOQUIC_PATH.md. |
| ngtcp2 1.27.0 with OpenSSL 3.5.7 | lib/ngtcp2_conn.c 7675 to 7701 and 10630 to 10645 | No for the inspected branch. The end exceeds the delivered prefix. A buffered gap with zero prefix and no token requests Retry. The reversed run shows 121 bytes prior to assembly and validation by then. The adapter implements Retry. Native probe counters are unavailable. |
| quic-go v0.67.0 | connection.go 2085 to 2099 | Source only. HandleCryptoFrame queues, then reads contiguous data until nil and processes handshake events. No direct duplicate probe at this call site. |
| quiche 0.30.2 | quiche/src/lib.rs 8787 onward | Source only. Buffers CRYPTO and feeds readable data to TLS before do_handshake. No direct equivalent at this branch. |
| MsQuic v2.5.4 | src/core/crypto.c 1260 to 1330 | Source only. The receive buffer returns DataReady and the caller tests it. No direct equivalent in this branch. |
| picoquic v2026.12.27.88da9a4 | picoquic/frames.c 2548 onward | Source only. The parser queues offset data in the TLS stream and tests new data availability. |
| OpenSSL 3.5.7 native QUIC | ssl/quic/quic_rx_depack.c 307 to 322 | Source only. The stream takes data at an offset and sets did_crypto_frame. This site alone does not determine the later scheduling decision. |
| lsquic v4.3.0 | src/liblsquic/lsquic_mini_conn_ietf.c 1069 to 1176 | Source only. The mini connection can stash noncontiguous frames. Admission and later scheduling remain untested. |

The last six entries are unknown at runtime. Source inspection is not a negative result, a runtime test of hybrid support, or a stack-wide conformance conclusion. The earlier seven-build archive used these as clients, not servers. This remains incomplete relative to the original multi-server request. The certificate-led revision limits live stack conclusions to the two measured servers. The paper counts six further source inspections.
