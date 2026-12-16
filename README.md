# Three determinant spectra of binary matrices

[Paper and complete tables](spectra.pdf) · [Proof of coverage](PROOF.md) · [Second search](alternative/README.md) · [Verification results](transcript/final-summary.log)

The positive numbers below are absolute determinants of square zero-one matrices. The same numbers arise from sign matrices of order one larger after dividing by two to the power of the binary order. A row swap changes the sign, and zero is always attainable.

| Binary order | Sign order | Positive values | First absent | Maximum | Signed count with zero | Witnesses |
|---:|---:|---:|---:|---:|---:|---|
| [11](data/binary11.txt) | 12 | 811 | 739 | 1,458 | 1,623 | [811 matrices](data/positive12.txt) |
| [13](data/binary13.txt) | 14 | 7,182 | 6,739 | 9,477 | 14,365 | [7,182 matrices](data/positive14.txt) |
| [14](data/binary14.txt) | 15 | 22,267 | 21,278 | 25,515 | 44,535 | [22,267 matrices](data/positive15.txt) |

[Brent, Orrick, Osborn and Zimmermann, §8](https://arxiv.org/pdf/1112.4160#page=20) recorded these spectra as conjectural, citing Orrick and Solomon. The first gaps and signed counts were already listed as lower bounds in [OEIS A013588](https://oeis.org/A013588) and [A089472](https://oeis.org/A089472). The contribution claimed here is exhaustive exclusion. Historical priority is unconfirmed.

## Look up a determinant

Use Python 3.10 or later. The order in these commands is the **binary** order. The first command prints a matrix with determinant −6,871, verified by exact elimination. The second explains the gap at 21,278. The last prints all absolute values in disjoint intervals.

    python3 -EB checks/lookup.py 13 --value -6871
    python3 -EB checks/lookup.py 14 --value 21278
    python3 -EB checks/lookup.py 11 --list

A positive record gives the magnitude followed by row bitmasks. Bit zero denotes the first column. The files named positive use the **sign** order. Each can be checked without an exhaustive search. Absence relies on the coverage argument and the completed computation. The lookup reads the saved results.

## How the negative cases were checked

The main search visited 1,622,708,618 terminal nodes. Every one of the [19,638 residual records](transcript/final-summary.log) failed both [exact recovery](checks/recover.cpp) and a [modular factor test](referee/METHOD.md). For each run the two methods use the same list of candidates. They cannot detect a missing record.

For sign order 15 a [different ordering and implementation](alternative/degrees.cpp) visited 1,515,579,131 terminal nodes. The programs generated different numbers of representatives. The [comparison](alternative/logs/full-comparison.log) gives the same 5,912 classes under simultaneous row and column permutation. The second implementation uses the same parity normalization and Schur bound. A complete rerun of the primary search at each of the three orders reproduced the stored class logs, ordered residuals and final factor reports byte for byte. The second order-15 search was also reproduced. The two smaller target orders have one main implementation.

## Reproduce the results

Run from the repository root with assertions enabled, Python 3.10 or later, a POSIX shell and a C++20 compiler with signed and unsigned 128-bit integer support. The scripts were tested with Clang. The full searches can take over an hour. Building the PDF separately requires pdfLaTeX.

| Command | What it checks |
|---|---|
| `python3 -EB checks/witness.py` | Every stored binary matrix by modular elimination. The Hadamard bound guarantees recovery of the absolute value. |
| `python3 -EB checks/intervals.py` | Every entry of the three text lists and the typeset appendix source. |
| `sh audit.sh` | Two arithmetic checks for the witnesses, both factorization tests on both streams, small controls, the exact match up to permutation and aggregate counts. Uses the saved large searches. |
| `sh replay.sh 12 14 15` | The [even](checks/cell.cpp) and [odd](checks/odd.cpp) searches, all ordered residuals and exact factor diagnostics, compared byte for byte. |
| `sh alternative/repeat.sh full` | Regenerates the alternative order-15 search and compares it with the main stream. Use `parallel` in place of `full` for three concurrent parts. |
| `sh build.sh` | Rebuilds the paper from [spectra.tex](spectra.tex). |

The arguments, code, literature review and text were developed with AI assistance. This research preprint has yet to undergo external peer review.
