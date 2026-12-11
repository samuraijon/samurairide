# Samurai Ride build. `make all` is what a clean clone runs.
.PHONY: fetch results build check all

fetch:
	python3 scripts/fetch_raw.py

results:
	python3 scripts/emit_results.py

build:
	npm run build

check:
	node scripts/qms-check.mjs

all: results build check
