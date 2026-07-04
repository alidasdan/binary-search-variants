# Binary Search Variants

Companion code for the paper
**"Binary Search Variants: A Comprehensive Analysis — Invariants, Boundary Conventions, and Implementation Pitfalls"**
by Ali Dasdan, [arXiv:2606.12970](https://arxiv.org/abs/2606.12970).

## Abstract

Binary search is deceptively simple in concept yet notoriously difficult to
implement correctly. This paper presents a unified treatment of binary search:
five core variants, six derived query functions, and four standard library
implementations (BSD, glibc, Java, C++ STL), each with consistent notation, loop
invariants, and analysis. We introduce `bsearch_ultimate`, a combined search
that subsumes all variants in a single call. Every algorithm is provided as
synchronized Python code, Dafny formal proof, and pseudocode. All
implementations are validated by over 9,500 tests and 21 Dafny formal
verifications; additional six deliberately faulty implementations demonstrate
common bug categories and Dafny's ability to detect them. We also provide
memorable rules linking boundary choices to loop conditions and update
formulas.

## Repository Layout

```
.
├── README.md
├── LICENSE                              MIT license
├── .gitignore
├── proofs/                              Canonical Python + Dafny source
│   ├── binary_search_variants.py          Python implementation + built-in
│   │                                      9,566-case test driver
│   ├── binary_search_variants.dfy         Dafny implementation + formal proofs
│   ├── binary_search_variants_py.out      Recorded output of the Python tests
│   ├── binary_search_variants_dfy.out     Raw Dafny verification log
│   ├── binary_search_variants_dfy_processed.out
│   │                                      Per-symbol pass/fail summary
│   └── process_dafny_output.py            Builds the summary above
├── python/                              Python correctness + performance harness
│   ├── binary_search_variants.py          Symlink → ../proofs/binary_search_variants.py
│   ├── test_binary_search.py              Correctness test runner (9,566 cases)
│   ├── perf_binary_search.py              Performance benchmark runner
│   ├── test.out                           Output of the last test run
│   ├── perf.out                           Output of the last performance run
│   │                                      (N = 1,000,000 array, 1,000,000 queries)
│   └── Makefile                           `make run-test`, `make run-perf`
└── c/                                   C correctness + performance harness
    ├── binary_search_variants.c/.h        Library
    ├── test_binary_search.c               Correctness test runner (9,566 cases,
    │                                          mirrors the Python suite)
    ├── perf_binary_search.c               Performance benchmark runner
    ├── test.out                           Output of the last test run
    ├── perf.out                           Output of the last performance run
    │                                      (N = 1,000,000 array, 1,000,000 queries;
    │                                      reproduces paper Table 4)
    └── Makefile                           `make`, `make run-test`, `make run-perf`
```

The `proofs/` directory holds the **canonical** sources cited in the paper.
`python/binary_search_variants.py` is a symlink to the canonical Python file,
so there is exactly one Python implementation to maintain. The `python/` and
`c/` directories each carry their own correctness tests, performance
benchmark, and the recorded `test.out` / `perf.out` from the most recent
run so results are visible without rebuilding.

## Requirements

- **Python:** 3.8 or later
- **C:** any C99 compiler; the `Makefile` defaults to
  `gcc -O3 -Wall -Wextra -std=c99`
- **Dafny:** 4.x. Install from <https://dafny.org> or via your package manager
  (e.g. `brew install dafny` on macOS).

## How to Run the Tests

### Python — correctness

```bash
cd python
make run-test
# or:  python3 test_binary_search.py
```

Expected final line:

```
ALL 9566 TESTS PASSED!
```

The canonical driver in `proofs/binary_search_variants.py` runs the same
9,566-case suite when invoked directly:

```bash
cd proofs
python3 binary_search_variants.py
```

### Python — performance

```bash
cd python
make run-perf
# or:  python3 perf_binary_search.py            # full benchmark
#      python3 perf_binary_search.py --quick    # short smoke run
```

### C — correctness and performance

```bash
cd c
make            # builds test_binary_search.x and perf_binary_search.x
make run-test   # runs the correctness tests, writes test.out
make run-perf   # runs the microbenchmark, writes perf.out
make clean      # removes *.o and *.x
```

The default benchmark uses `N = 1,000,000` array size and `1,000,000` queries
— the same configuration used for Table 4 of the paper.

## How to Verify the Dafny Proofs

```bash
cd proofs
dafny verify --progress Batch binary_search_variants.dfy \
    | tee binary_search_variants_dfy.out
python3 process_dafny_output.py binary_search_variants_dfy.out \
    > binary_search_variants_dfy_processed.out
```

Expected result: **25 symbols verified, 6 symbols fail as designed.** The six
intentional failures are the deliberately faulty implementations and the
unfixed integer-overflow demonstration:

- `bsearch1_faulty_v1`
- `bsearch2_faulty_v1`
- `bsearch3_faulty_v1`
- `bsearch3_faulty_early_return`
- `bsearch5_faulty_v1`
- `bsearch_overflow_bug`

The paper summarises this as **"21 verified implementations + 6 faulty
implementations correctly rejected"** — the 25 above include four supporting
predicates and lemmas (`Sorted`, `RangeSet`, `RangeSetProperties`,
`SetDifferenceCardinality`) on top of the 21 implementations.

## How to Cite

```bibtex
@misc{dasdan2026bsearch,
  author        = {Ali Dasdan},
  title         = {Binary Search Variants: A Comprehensive Analysis ---
                   Invariants, Boundary Conventions, and Implementation Pitfalls},
  year          = {2026},
  eprint        = {2606.12970},
  archivePrefix = {arXiv},
  primaryClass  = {cs.DS},
  note          = {Companion code and Dafny proofs at
                   \url{https://github.com/alidasdan/binary-search-variants}}
}
```

## License

MIT — see [LICENSE](LICENSE).
