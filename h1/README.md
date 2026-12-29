# Reproduce the first look

Python 3.12 standard library is sufficient for the data reduction. The included gzip file preserves each selected R0 JSON line verbatim. In a scratch copy use the commands below.

    sha256sum -c SHA256SUMS
    python reduce.py > rerun.log
    python verify.py > independent.log
    diff -u evidence/reduction.log rerun.log
    diff -u evidence/verify.log independent.log
    sha256sum -c SHA256SUMS

The optional extraction step is only needed to reselect R0 from the previous Decision A archive. Extract that archive next to this directory as ../gate, then run python extract.py. Its manifest validates both worker logs. The program checks complete block membership and creates the compressed R0 extract. The subsequent reduction checks the digest of the uncompressed rows recorded in evidence/extract.log.

The tables use contributing reads for delivery class. reads_to_cover includes repeats. The size_exact table is the joint breakdown by build, offered shares, variant, H and both read counts. connections contains one row per default attempt. For an unobserved ClientHello the archive encodes H and counts as zero. Ignore percentage cells with delivery unknown or band missing. The sensitivity tables select the Clean profile, zero realized upstream drops, or zero drops in either direction. The latter two filters depend on the realized connection history. They are descriptive.

The trace arrays store an ordered list of half-open ranges followed by candidate count, old flag, new flag and cumulative prevalidation server payload after the read. pings counts built probe PING frames including timer activity. A request is an invocation of the early acceleration hook. It need not produce a PING. See H1_FIRST_LOOK.md and the baseline source note for interpretation. Commit history is local. No outside service is required.

The optional decision brief uses ReportLab and Liberation Sans. Run python brief.py to redraw it. The report PDF is supplied separately. The metadata timestamp may differ on a fresh build.
