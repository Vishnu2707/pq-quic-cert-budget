FROM python:3.12-slim-trixie@sha256:df5f432ededef71dda688441d1e57f631b2427541ac6cce5cf65da41745d3f76
WORKDIR /study
RUN --mount=type=bind,source=.,target=/src --mount=type=secret,id=roots,mode=0444 \
    set -eu; \
    cp -r /src/. .; \
    if test -f /run/secrets/roots; then export PIP_CERT=/run/secrets/roots CURL_CA_BUNDLE=/run/secrets/roots; echo 'Acquire::https::CaInfo "/run/secrets/roots";' >/etc/apt/apt.conf.d/90build; fi; \
    sed -i 's|http://deb.debian.org|https://deb.debian.org|g' /etc/apt/sources.list.d/debian.sources; \
    apt-get update; apt-get install -y --no-install-recommends build-essential pkg-config libssl-dev openssl curl ca-certificates xz-utils; \
    pip install --no-cache-dir -r requirements.txt; \
    mkdir -p work; sh scripts/ngbuild.sh; sh scripts/link.sh; python setup_lab.py; \
    apt-get purge -y --auto-remove build-essential pkg-config libssl-dev; \
    rm -rf /var/lib/apt/lists/* /etc/apt/apt.conf.d/90build; \
    python -c 'import ctypes; ctypes.CDLL("./work/server.so")'
CMD ["sh","scripts/sample.sh"]
