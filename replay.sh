#!/bin/sh
set -eu
cd "$(dirname "$0")"
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
cxx=${CXX:-c++}
python3 -EB checks/witness.py
$cxx -std=c++20 -O3 checks/recover.cpp -o "$work/recover"
$cxx -std=c++20 -O3 checks/cell.cpp -o "$work/cell"
$cxx -std=c++20 -O3 checks/odd.cpp -o "$work/odd"
if [ $# = 0 ]; then set -- 12 14; fi
for n do
    case "$n" in
        12) prog=cell; t=739; last=6;;
        14) prog=cell; t=6739; last=7;;
        15) prog=odd; t=21278; last=0;;
        *) exit 2;;
    esac
    cut=0
    : > "$work/$n.grams"
    while [ "$cut" -le "$last" ]; do
        echo "enumerating $n, class size $cut"
        "$work/$prog" "$n" "$cut" "$t" "$work/part" 1 "data/positive$n.txt" > "$work/$n-$cut.log"
        cmp "$work/$n-$cut.log" "transcript/$n-$cut.log"
        cat "$work/part" >> "$work/$n.grams"
        cut=$((cut+1))
    done
    cmp "$work/$n.grams" "transcript/$n.grams"
    "$work/recover" "$n" "$work/$n.grams" > "$work/$n.audit"
    cmp "$work/$n.audit" "transcript/$n.audit"
    python3 -EB checks/summary.py "$work" "$n"
done
