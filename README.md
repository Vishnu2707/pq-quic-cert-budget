# Why Sending One Byte Less Can Slow Down a Secure Connection

## A Study of Post-Quantum QUIC

Vishnu Ajith, Quentangle, United Kingdom

When an app sends less data to start a secure QUIC connection, the server may have to wait longer to send its certificates. In the ML-DSA-44 experiment, removing a single byte eliminated a padded datagram and halved the server's initial send allowance. The mean delay on a simulated loss-free path rose from 41.0 to 60.7 ms for a client that already held the intermediate certificate. Across three simulated paths with loss, the mean penalty for shortening was 21.51 ms greater with the intermediate cached than with the full chain.

[Read the paper](paper/PQC-Budget-MDPI.pdf) · [Analysis plan](PREREG_PQC.md) · [Paired follow-up](FOLLOWUP.md) · [Reference checks](CITATIONS_CHECK.md)

## Verify the measurements

Use Python 3.12 on Linux. The analysis runs offline once these packages are installed. The experiment requirements in requirements.txt are separate. No external keys are needed.

```sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements-analysis.txt
make verify
make reproduce
```

The first check compares the release inventory and the 35 original CSV digests. It checks numbers in the retained tables and sensitivity text in order, checks that the original abstract, body and results retain the numerical values with their multiplicities, and recalculates the main interaction. The replay reclassifies archived client deliveries, verifies the independent reduction, and regenerates tables, figures and bootstrap estimates. It does not run the network experiments. See logs/replay.txt.

The figures use actual measurement records. Figure 1 uses the first specimen and four clean timelines. Figure 2 uses the first specimen for the breakdown and per-ceiling medians for the margin. Figure 3 plots discrete packetizer settings. Figure 4 combines impaired paired times with the four bootstrap summaries in tables/replication.csv. The eight-seed subset and repeat overlap the primary sample.

## Compile and inspect

The author source is tex/main.tex. It uses the [MDPI template](https://www.mdpi.com/authors/latex) in preprints mode and the official Definitions directory dated 15 December 2026. For a manuscript-only build, enter tex/ and run pdflatex main.tex three times. The complete build requires TeX Live including the recommended, extra, font and science collections. Install Poppler utilities for pdffonts and the Python packages below to render pages and inspect links.

```sh
python -m pip install pymupdf
make build
python scripts/pdfcheck.py
```

The local TeX installation uses modern soul with built-in UTF-8 support. The MDPI class optionally loads the obsolete soulutf8 wrapper when present. Some TeX distributions emit a deprecation warning for that optional wrapper. The strict build treats warnings as errors. Keep the supplied class intact. Run the three direct pdfLaTeX passes for an ordinary author build.

The new repository packages a pre-existing study in a small set of commits. The original experiment identifiers and dates in the archived notes refer to earlier local records. They do not indicate public registration. The scripts detect changes to the frozen edition. After an intentional manuscript edit, use a separate working copy for direct compilation.

## Run new experiments

    docker build -t pq-budget .
    docker run --rm --network=none pq-budget
    docker run --rm --network=none pq-budget sh scripts/full.sh
    docker run --rm --network=none pq-budget sh scripts/replicate.sh

The image builds ngtcp2 from its checksum-checked release, installs aioquic, then generates an isolated copy with test TLS changes. The default command launches a reduced run with one specimen per profile, four policy seeds and all 256 follow-up seeds. The third command runs a full fresh design. The last checks both paired seed blocks and reports the first eight seeds separately. Output lives under work/sample or work/fresh inside the container. Omit --rm and use docker cp to retain it. No network is required after building. A Docker proxy can use the optional roots build secret for the local public CA bundle. The example is for Linux x86-64. The base image is pinned, but installed Debian packages can receive updates. Check the OpenSSL version when comparing builds.

For a native build, install GCC, make, pkg-config, OpenSSL 3.5 with development headers, xz and the Python packages. From the root run the following in order.

    mkdir -p work
    sh scripts/ngbuild.sh
    sh scripts/link.sh
    python setup_lab.py
    sh scripts/sample.sh
    sh scripts/full.sh

No sample overwrites the frozen evidence. Keys, serial numbers, certificate signatures and connection IDs are freshly generated. Small byte differences are expected. The seed controls path histories, not the cryptographic RNG. The isolated driver is single-process with one connection active at a time. Its fixed test offers and decoders must not be used as a public service. The old H1 archive is reanalyzed, not recollected.

## Find a measurement

* data/grid.csv and data/ng.csv contain the clean design. K=0,1,2,4 identifies group offers. D is UDP payload ceiling. z=0,1,2,3 denotes plain, zlib, Brotli and Zstandard. cache=1 passes the issuer locally to the verifier. rep identifies a credential set within one process. root, inter, leaf are DER sizes. Sig and Key suffixes denote certificate signature and SubjectPublicKeyInfo sizes. OID columns are DER extension value lengths before the enclosing extension fields. plain and cert are full TLS Certificate or CompressedCertificate lengths. ocsp is a separate signed response without status framing.
* H is ClientHello bytes. opening lists initial UDP lengths and ranges lists covered half-open intervals per server read. R, prior, F and wire mean creditable input at assembly, prior output, generated TLS bytes and calibrated UDP flight excluding prior writes. pre is actual prevalidation UDP. up and down include traffic through echo. blocks counts exhausted credit levels with a denied send and congestion room. rounds means maximum available feedback depth, not necessarily indispensable RTTs on impaired paths. Native rows lack independent wire calibration, TLS F, range and acceleration telemetry. Zeros or blanks in these fields are unavailable. In order.csv only, reversed ngtcp2 rows pass through Retry. Do not interpret R or pre there as a single-path ledger.
* data/timed.csv holds the 64-seed factorial. arm=0,1,2 denotes default, strict prefix and datagram freshness. asks counts acceleration candidates, new counts candidates on all-new reads, honor counts those allowed and live counts candidates with outstanding CRYPTO. pings includes ordinary timer activity. ms is capped echo time. See analyze.py for interaction order, upper empirical percentile and multiple testing. The output is tables/contrasts.csv.
* data/boundary.csv, cliff.csv and order.csv cover exploratory interventions. data/paired.csv contains the fixed follow-up. The two SLH rows are independent DER reference chains. tables/models.csv contains arithmetic sensitivity checks, not measured alternative protocols.
* h1/ holds the archived default rows and independent offset-set replay. Read H1_FIRST_LOOK.md, DESIGN.md, FOLLOWUP.md and PREREG_PQC.md in that order for the decision history. The baseline commit identifiers in the old files refer to the original local experiment.
* scripts/tlc.sh fetches the pinned TLC jar and runs the finite model with Java. Run it separately from the Docker sample. See proof/, logs/tlc.txt, proofs/README.md and research/adapter.c. The plural proofs/ directory holds earlier Coq and bounded C evidence. That adapter is distinct from the native adapter at the root.
* refs/records.md contains bibliographic checks. scripts/refs.py is for a separate online refresh, not the deterministic replay. The MDPI class and the bundled ngtcp2 release retain their upstream terms. No new license is asserted for third-party content.

The Docker build here used OpenSSL 3.5.10 and the host used 3.5.7. Full grid numbers use the host. logs/docker-reduced.txt records the original eight-seed smoke test with a noisy negative estimate. The default reduced command was then extended to all 256 paired seeds. The original image ran the current experiment files through a local source mount. The second block in data/fresh.csv is a sensitivity replication using new emulator histories, not an independent implementation. data/recheck.csv repeats the primary seeds and must never be counted as independent observations. data/timeline.csv gives the per-write stages from four separate clean illustrations. ready is 0 before assembly, 1 with unsent Handshake bytes and 2 on first-flight completion. left of -1 indicates validation. These timeline rows are events, not independent connections.

## Reading the article

The main effect is the difference between short-minus-long echo times with and without the cached issuer. It is not an overall saving or a comparison of a classical and post-quantum algorithm. The matched EC K4 client lengthens its protocol list to control size. The compact K1 comparison uses the same hybrid share and the same negotiated application protocol. See tables/replication.csv for all four subsets. The negative first eight are part of the primary series. The decision rule and dates are in FOLLOWUP.md.

