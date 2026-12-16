#!/bin/sh
set -eu
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
trap 'exit 1' HUP INT TERM
python3 -EB checks/bounds.py
python3 -EB checks/intervals.py
python3 -EB checks/test_lookup.py
python3 -EB checks/witness.py
c++ -O3 -ftrapv -std=c++20 checks/recover.cpp -o "$tmp/recover"
for n in 12 14 15
do
    "$tmp/recover" "$n" "transcript/$n.grams" > "$tmp/$n.audit"
    cmp "$tmp/$n.audit" "transcript/$n.audit"
done
python3 -EB checks/summary.py transcript 12 14 15 > "$tmp/summary.log"
cmp "$tmp/summary.log" transcript/final-summary.log
cat "$tmp/summary.log"
sh referee/repeat.sh > "$tmp/modular.log"
cmp "$tmp/modular.log" referee/repeat-full.log
cat "$tmp/modular.log"
sh alternative/repeat.sh audit
echo "All witnesses, aggregates and both exclusion tests passed on the supplied transcripts."
echo "Use sh replay.sh 12 14 15 to regenerate the Gram search from the beginning."
