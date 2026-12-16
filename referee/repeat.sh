#!/bin/sh
set -eu
cd "$(dirname "$0")"
work=$(mktemp -d ./repeat.XXXXXX)
trap 'rm -rf "$work"' EXIT
python3 -EB positive.py
python3 -EB controls.py
c++ -std=c++20 -O3 -ftrapv residual.cpp -o "$work/residual"
python3 -EB positive_controls.py "$work/residual"
for n in 12 14 15
do
    "$work/residual" "$n" "../transcript/$n.grams"
done
