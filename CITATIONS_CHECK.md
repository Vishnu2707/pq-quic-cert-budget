# MDPI preprint reference audit

Checked 29 December 2026 UTC. The numbering follows the current 25-entry reference list.

## New comparisons

* **22. D. Sikeridis, P. Kampanakis and M. Devetsikiotis.** Post-Quantum Authentication in TLS 1.3: A Performance Study. NDSS 2020. The [official entry](https://www.ndss-symposium.org/ndss-paper/post-quantum-authentication-in-tls-1-3-a-performance-study/), [proceedings PDF](https://www.ndss-symposium.org/wp-content/uploads/2020/02/24203-paper.pdf) and [Crossref record](https://api.crossref.org/works/10.14722%2Fndss.2020.24203) agree on authors and title. The PDF prints [10.14722/ndss.2020.24203](https://doi.org/10.14722/ndss.2020.24203). Page 8, section D examines mixed certificate chains. The new comparison links the leaf and issuer choices to QUIC send credit.
* **23. C. Paquin, D. Stebila and G. Tamvada.** Benchmarking Post-quantum Cryptography in TLS. PQCrypto 2020, LNCS 12100, pages 72 to 91. [Crossref](https://api.crossref.org/works/10.1007%2F978-3-030-44223-1_5) and the [author's publication record](https://www.douglas.stebila.ca/research/papers/PQCrypto-PaqSteTam20/) confirm [10.1007/978-3-030-44223-1_5](https://doi.org/10.1007/978-3-030-44223-1_5). The [full version](https://www.douglas.stebila.ca/files/research/papers/PQCrypto-PaqSteTam20.pdf), figure 2, plots TLS signature experiments under emulated loss. The paper here pairs path histories across cache states and adjacent ClientHello lengths. The publisher's chapter page temporarily returned HTTP 503. The DOI metadata and author copy were available.
* **24. Bas Westerbaan.** [Sizing Up Post-Quantum Signatures](https://blog.cloudflare.com/sizing-up-post-quantum-signatures/), Cloudflare Blog, 8 November 2021. The named author, date and experimental setup appear on the official page under “Dummy certificates” and “Using challenge pages to launch probes”. It reports TLS response-size experiments with unrelated dummy certificates. It is not a measurement of deployed ML-DSA chains. This paper uses signed ML-DSA chains and records credit denial and feedback separately. No DOI was assigned in the bibliography.

## RFCs and exact draft revisions

* **8. RFC 9846.** E. Rescorla, The Transport Layer Security (TLS) Protocol Version 1.3. Proposed Standard, July 2026. [Datatracker](https://datatracker.ietf.org/doc/rfc9846/), [RFC Editor text](https://www.rfc-editor.org/rfc/rfc9846.txt), [RFC Editor record](https://www.rfc-editor.org/info/rfc9846/) and [Crossref](https://api.crossref.org/works/10.17487%2FRFC9846) agree. The header lists RFC 8446 among the obsoleted documents. DOI 10.17487/RFC9846.
* **6. RFC 10024.** K. Kwiatkowski, P. Kampanakis, B. E. Westerbaan and D. Stebila, Post-Quantum Traditional (PQ/T) Hybrid Key Agreement Mechanisms for TLS 1.3. Proposed Standard, August 2026. [Datatracker](https://datatracker.ietf.org/doc/rfc10024/), [RFC Editor text](https://www.rfc-editor.org/rfc/rfc10024.txt), [RFC Editor record](https://www.rfc-editor.org/info/rfc10024/) and [Crossref](https://api.crossref.org/works/10.17487%2FRFC10024) agree. DOI 10.17487/RFC10024.
* **12. draft-ietf-tls-mldsa-06.** T. Hollebeek, S. Schmieg and B. E. Westerbaan, Use of ML-DSA in TLS 1.3. Dated 11 September 2026. [Datatracker record](https://datatracker.ietf.org/doc/draft-ietf-tls-mldsa/), [exact revision](https://datatracker.ietf.org/doc/html/draft-ietf-tls-mldsa-06), [archived header](https://www.ietf.org/archive/id/draft-ietf-tls-mldsa-06.txt). The text lists the three signature schemes. The bibliography follows the initials in the document header.
* **17. draft-ietf-plants-merkle-tree-certs-09.** D. Benjamin, D. O'Brien, B. E. Westerbaan, L. Valenta and F. Valsorda, Merkle Tree Certificates. Dated 2 December 2026. [Datatracker record](https://datatracker.ietf.org/doc/draft-ietf-plants-merkle-tree-certs/), [exact revision](https://datatracker.ietf.org/doc/html/draft-ietf-plants-merkle-tree-certs-09), [archived header](https://www.ietf.org/archive/id/draft-ietf-plants-merkle-tree-certs-09.txt). The model remains an illustrative size calculation.
* **16. draft-ietf-tls-trust-anchor-ids-08.** B. Beck, D. Benjamin, D. O'Brien and K. Nekritz, TLS Trust Anchor Identifiers. Dated 2 December 2026. [Datatracker record](https://datatracker.ietf.org/doc/draft-ietf-tls-trust-anchor-ids/), [exact revision](https://datatracker.ietf.org/doc/html/draft-ietf-tls-trust-anchor-ids-08), [archived header](https://www.ietf.org/archive/id/draft-ietf-tls-trust-anchor-ids-08.txt). Selection and possession of an issuer remain distinct.

All three records showed active Internet-Drafts at lookup. The generic Datatracker /doc/ route with a revision suffix and trailing slash returned 404. Its versioned /doc/html/ route and the matching archive texts returned 200. The PDF hyperlinks therefore use /doc/html/ for exact drafts. These are not RFCs.

## Preprints

* **3. [arXiv:2612.10400](https://arxiv.org/abs/2612.10400).** Rahul, Manjesh K. Hanawal, Sameer G. Kulkarni and K Tirumaleswar Reddy. PQC Migration: End-to-End Performance Profiling of Quantum Cryptographic Algorithms in QUIC. Submitted 7 December 2026. The abstract describes offers, certificate reductions, Merkle credentials and amplification credit. The last author's name has been expanded to avoid ambiguity.
* **4. [arXiv:2612.12600](https://arxiv.org/abs/2612.12600).** David Rive Tolokoum, Yve Bruno Mbezoa and Herve Tale Kalachi. Predicting transport-induced latency thresholds in post-quantum TLS 1.3 and QUIC handshakes. Submitted 8 December 2026. The abstract describes implementation-aware models for TLS and QUIC. Both items are labeled as preprints.

The checks establish bibliographic identity and scope. They do not establish priority, peer review or independent replication. No revised research finding is inferred from these sources.

## Other retained references

The prior metadata records in refs/records.md cover the remaining RFCs (1, 9 to 11, 13, 19), FIPS publications (5, 7, 18), expired drafts (14 and 15), proceedings (2 and 20) and the Kempf preprint (21). The versioned links for [Trust Expressions](https://datatracker.ietf.org/doc/html/draft-davidben-tls-trust-expr-04) and [abridged compression](https://datatracker.ietf.org/doc/html/draft-ietf-tls-cert-abridge-02) were also opened. The companion research archive includes refs/eprint-evidence.json with response digests for this revision. A hash identifies the retrieved bytes. Web pages can change later.

## First-author work

**25. V. Ajith, M. Ibrahim, M. S. Haroon and R. Nagarajan.** Fuzzing, Auditing, and Formally Verifying Stateful Hash-Based Signature Verification in liboqs (Short Paper). Proceedings of the 2026 ACM Conference on Post-Quantum and Quantum-based Security, pages 267 to 273. [Crossref](https://api.crossref.org/works/10.1145%2F3839338.3857246) lists Vishnu Ajith first, identifies ORCID 0000-0008-6011-9245 and confirms [the DOI](https://doi.org/10.1145/3839338.3857246). The paper compares verification scopes in Section 10. The earlier study supplies no QUIC data. See refs/ajith-crossref.json.

## Rendered bibliography

All 25 works are cited. Page 12 carries the complete bibliography. Seven DOIs, five draft names, three arXiv identifiers and the Cloudflare URL each fit on a single line and match their PDF destinations. The repository link is separate. It is a proposed address and was not publicly reachable at preparation time.
