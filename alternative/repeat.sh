#!/bin/sh
# Use one core by default. Each part visits a disjoint set of depth-two branches.
set -eu
cd "$(dirname "$0")/.."
work=$(mktemp -d "${TMPDIR:-/tmp}/gram-verification.XXXXXXXX")
ref=alternative/logs
trap 'rm -rf "$work"' EXIT
trap 'exit 1' HUP INT TERM
case ${1:-audit} in audit|full|parallel) ;; *) echo 'Specify audit, full, or parallel' >&2; exit 2;; esac
python3 -EB alternative/safety.py
build() {
  "${CXX:-c++}" -std=c++20 -O3 -ftrapv "$1" -o "$work/$2"
}
build alternative/degrees.cpp degrees
build checks/odd.cpp original
build checks/recover.cpp exact
build referee/residual.cpp modular
"$work/degrees" 11 "$work/other11" - 1 0 >"$work/11.out"
cmp "$work/11.out" "$ref/11.out"
"$work/original" 11 0 269 "$work/original11" > "$work/old.out"
python3 -EB alternative/compare.py 11 "$work/original11" "$work/other11" > "$work/ctrl11.log"
cmp "$work/ctrl11.log" "$ref/ctrl11.log"
"$work/exact" 11 "$work/other11" > "$work/11.factor"
cmp "$work/11.factor" "$ref/11.factor"
python3 -EB alternative/check.py "$work/11.factor"
runpart() {
   "$work/degrees" 15 "$work/$1.grams" data/positive15.txt 3 "$1" >"$work/$1.out" 2>"$work/$1.log" || { tail -5 "$work/$1.log" >&2;return 1; }
   cmp "$ref/$1.out" "$work/$1.out"
   echo "Finished part $1."
}
case ${1:-audit} in
    audit) cp "$ref/alternate.grams" "$work/alternate.grams";;
    full) for i in 0 1 2; do runpart "$i";done;;
    parallel)
      runpart 0 & a=$!
      runpart 1 & b=$!
      runpart 2 & c=$!
      ok=0
      wait "$a" || ok=1
      wait "$b" || ok=1
      wait "$c" || ok=1
      test "$ok" = 0;;
esac
if [ "${1:-audit}" != audit ]; then
    python3 -EB alternative/assemble.py "$work" . 3 > "$work/sums.log"
    cmp "$work/sums.log" "$ref/sums.log"
    cmp "$work/alternate.grams" "$ref/alternate.grams"
    cat "$work/sums.log"
fi
python3 -EB alternative/compare.py 15 transcript/15.grams "$work/alternate.grams" > "$work/comparison.log"
cmp "$work/comparison.log" "$ref/full-comparison.log"
head -4 "$work/comparison.log"
"$work/modular" 15 "$work/alternate.grams" > "$work/other.log"
cmp "$work/other.log" "$ref/modular.log"
cat "$work/other.log"
"$work/exact" 15 "$work/alternate.grams" > "$work/other.audit"
cmp "$work/other.audit" "$ref/alternate.audit"
python3 -EB alternative/check.py "$work/11.factor" "$work/other.audit" "$work/alternate.grams"
echo "Completed mode ${1:-audit}."
