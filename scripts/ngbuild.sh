set -eu
cd work
url=https://github.com/ngtcp2/ngtcp2/releases/download/v1.27.0/ngtcp2-1.27.0.tar.xz
if test -f ../third_party/ngtcp2-1.27.0.tar.xz; then cp ../third_party/ngtcp2-1.27.0.tar.xz ng.tar.xz; fi
test -f ng.tar.xz || curl -fsSL "$url" -o ng.tar.xz
echo '47a45831928b84f6829834326820b25ecc5728a4971dd1b0cbd7dd4aed99c4d7  ng.tar.xz' |sha256sum -c -
tar xf ng.tar.xz
cd ngtcp2-1.27.0
./configure --enable-lib-only --with-openssl --disable-shared --with-pic
make -j2
