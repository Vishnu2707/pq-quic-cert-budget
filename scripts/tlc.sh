set -eu
test -f work/tla || curl -fsSL https://github.com/tlaplus/tlaplus/releases/download/v1.7.4/tla2tools.jar -o work/tla
echo '936a262061c914694dfd669a543be24573c45d5aa0ff20a8b96b23d01e050e88  work/tla' | sha256sum -c -
cd proof
java -XX:+UseParallelGC -cp ../work/tla tlc2.TLC -workers 1 -metadir ../work/tlc Credit >../logs/tlc.txt
grep 'No error' ../logs/tlc.txt
