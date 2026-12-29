# Certificate standards snapshot

IETF Datatracker lookup on 29 December 2026. The snapshot is historical. Check for newer revisions before implementing a draft. Short metadata excerpts and direct links appear in refs/records.md.

| Work | Status at lookup | Meaning for this study |
|---|---|---|
| [TLS 1.3](https://datatracker.ietf.org/doc/rfc9846/) | RFC 9846, Proposed Standard, July 2026, obsoletes RFC 8446 | TLS transcript and certificate messages |
| [Hybrid groups](https://datatracker.ietf.org/doc/rfc10024/) | RFC 10024, Proposed Standard, August 2026 | X25519MLKEM768 agreement. Crossref confirms 10.17487/RFC10024 |
| [ML-DSA certificates](https://datatracker.ietf.org/doc/rfc9881/) | RFC 9881, October 2025 | X.509 identifiers |
| [SLH-DSA certificates](https://datatracker.ietf.org/doc/rfc9909/) | RFC 9909, December 2025 | X.509, DER-only test |
| [TLS signatures](https://datatracker.ietf.org/doc/draft-ietf-tls-mldsa/) | active draft 06 | Experimental TLS binding for ML-DSA |
| [Certificate compression](https://datatracker.ietf.org/doc/rfc8879/) | RFC 8879, December 2020 | Serialized TLS body in the private test implementation |
| [Abridged compression](https://datatracker.ietf.org/doc/draft-ietf-tls-cert-abridge/) | draft 02 expired | A four-byte reference is a sensitivity assumption only |
| [Merkle Tree Certificates](https://datatracker.ietf.org/doc/draft-ietf-plants-merkle-tree-certs/) | active draft 09 | Size scenarios only, no log or proof validation |
| [Trust Expressions](https://datatracker.ietf.org/doc/draft-davidben-tls-trust-expr/) | individual draft 04 expired | Historical |
| [Trust Anchor Identifiers](https://datatracker.ietf.org/doc/draft-ietf-tls-trust-anchor-ids/) | active draft 08 | Chain selection, not evidence of intermediate possession |

The local issuer cache has no negotiation overhead. It assumes the client already has the correct intermediate. None of these records establishes public WebPKI acceptance. The test combination does not imply a production interoperability profile.
