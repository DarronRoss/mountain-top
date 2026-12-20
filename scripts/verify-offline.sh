#!/bin/sh
# Run from any directory with Node 22+ and Python 3.11+. No network or AI.
set -eu
cd "$(dirname "$0")/.."
node scripts/check-wave1.mjs
node scripts/check-global-cities.mjs >/dev/null
node --test scripts/check-global-preview.test.mjs
node scripts/check-profile-data.mjs
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
python3 scripts/source-batch.py > "$tmp/first"
python3 scripts/source-batch.py > "$tmp/repeat"
test -s "$tmp/first"
cmp "$tmp/first" "$tmp/repeat"
echo "Reproducible candidate rows: $(wc -l < "$tmp/first")"
node scripts/packet.mjs
python3 scripts/collect.py validate-registry
(cd collection && python3 -m unittest discover -s tests -t .)
