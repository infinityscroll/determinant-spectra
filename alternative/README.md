# A second enumeration at sign order 15

The [first program](../checks/odd.cpp) enumerates rows in lexicographic order and tests potential replacements within earlier cells. The [second program](degrees.cpp) gives priority to the label histogram of every row over the **whole** graph, then uses the earlier cells to break ties. The state encodes accumulated corrections to a constant-diagonal matrix. The formulas and validity argument appear in [Section 6](../spectra.pdf#page=4).

| Quantity | First program | Second program |
|---|---:|---:|
| Terminal nodes | 1,529,659,060 | 1,515,579,131 |
| Square nodes | 553,299 | 548,703 |
| Different square magnitudes | 1,671 | 1,671 |
| Records for magnitudes without witnesses | 17,110 | 17,000 |
| Different magnitudes without witnesses | 681 | 681 |
| Permutation classes among those records | 5,912 | 5,912 |
| Records at 21,278 | 197 | 194 |
| Permutation classes at 21,278 | 56 | 56 |
| Sign factors found for records without witnesses | 0 | 0 |

A difference in multiplicity is expected. Neither program insists on a unique representative. The [comparison](compare.py) uses iterative vertex coloring as a preliminary partition and searches for an actual permutation within the color classes. It checks all entries of every matched matrix and checks coverage in both directions. The [table by magnitude](logs/full-comparison.log) records class counts. This comparison concerns residual matrices only. Both implementations use the same parity condition, Schur determinant bound and positive witness table. The same exact and modular factor programs ran on both lists.

## Reproduction

Run from the repository root with assertions enabled.

* `sh alternative/repeat.sh audit` rebuilds both generators on the order-11 control, checks its 25 represented levels and compares its 196 classes. It then compares both saved order-15 streams up to permutation and reruns both factor tests on all 17,000 records of the second stream.
* `sh alternative/repeat.sh full` also regenerates all order-15 records with the second program. This compares the three [part logs](logs/), the concatenated residual list and the final aggregates with the stored records.
* `sh alternative/repeat.sh parallel` performs the same computation using three processes. Every process sees the same ordered sequence of two-row prefixes. The zero-based index modulo three decides which process expands each such prefix.

Only a completed run of `full` or `parallel` includes regeneration. The [bounds script](safety.py) checks the 128-bit product and 64-bit update limits. Histograms use four bits per label, enough for at most fourteen neighbors. Labels range from 0 through 6, so three bits per earlier entry suffice for a prefix. The [assembly check](assemble.py) verifies the counts at every level and the exact set of square magnitudes before comparing classes. The implementation uses no external graph-isomorphism package.
