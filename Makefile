.PHONY: verify reproduce build sample
verify:
	python check.py
reproduce:
	sh scripts/replay.sh
build: reproduce
	sh scripts/build.sh
sample:
	sh scripts/sample.sh
