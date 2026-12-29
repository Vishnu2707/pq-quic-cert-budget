set -eu
r=work/ngtcp2-1.27.0
cc -O2 -shared -fPIC -DHAVE_CONFIG_H -I$r -I$r/lib -I$r/lib/includes -I$r/crypto/includes adapter.c monitor.c $r/crypto/ossl/.libs/libngtcp2_crypto_ossl.a $r/lib/.libs/libngtcp2.a -lssl -lcrypto -o work/server.so
