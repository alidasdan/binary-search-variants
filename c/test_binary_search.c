// SPDX-License-Identifier: MIT
// Copyright (c) 2026 Ali Dasdan. See LICENSE in the repository root.
//
// Test suite for the C implementations, mirroring the Python suite
// (python/test_binary_search.py) category-for-category and count-for-count:
//
//   1. Basic Search (72)            6. Leftmost/Rightmost Consistency (50)
//   2. Duplicates (32)              7. Random Stress (800)
//   3. Edge Cases (4)               8. Java binarySearch (95)
//   4. Derived Functions (37)       9. Ultimate bsearch (8455)
//   5. Bisect Functions (12)       10. Faulty Bug Detection (9)
//
// Total: 9,566 tests. Random sections use fixed seeds for reproducibility
// (the seeds match the Python suite's; the generated data differs because
// the RNGs differ, but each run of this suite is deterministic).

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "binary_search_variants.h"

// =============================================================================
// Helpers
// =============================================================================

typedef int (*SearchFunc)(const int *, int, int);
typedef UltimateResult (*UltSearchFunc)(const int *, int, int);

typedef struct {
    int passed; // boolean
    int count;  // number of tests executed
} SectionResult;

static void banner(const char *title) {
    printf("============================================================\n");
    printf("TEST: %s\n", title);
    printf("============================================================\n");
}

static int cmp_int(const void *a, const void *b) {
    int x = *(const int *)a, y = *(const int *)b;
    return (x > y) - (x < y);
}

static int contains(const int *A, int n, int t) {
    for (int i = 0; i < n; i++)
        if (A[i] == t) return 1;
    return 0;
}

// =============================================================================
// Shared test arrays
// =============================================================================

static int A_basic[]  = {1, 3, 5, 7, 9, 11, 13, 15, 17, 19};        // n=10
static int A_dup[]    = {1, 2, 2, 2, 3, 3, 5, 5, 5, 5, 7, 9};       // n=12
static int A_same[]   = {3, 3, 3, 3, 3};                            // n=5
static int A_single[] = {5};                                        // n=1
static int A_derived[] = {1, 3, 5, 5, 5, 7, 9, 11, 13, 15};         // n=10
static int A_dummy[1] = {0}; // stand-in base pointer for n=0 cases

// =============================================================================
// 1. Basic Search: 9 cases x 8 variants = 72 tests
// =============================================================================

static SectionResult test_basic_search(void) {
    banner("Basic Search (All Variants)");
    SearchFunc funcs[] = {bsearch1, bsearch2, bsearch3, bsearch4, bsearch5,
                          bsearch_bsd, bsearch_gcc, bsearch_cplusplus};
    const char *names[] = {"bsearch1", "bsearch2", "bsearch3", "bsearch4",
                           "bsearch5", "bsearch_bsd", "bsearch_gcc",
                           "bsearch_cpp"};
    struct { const int *A; int n; int t; int exp; const char *desc; } cases[] = {
        {A_basic, 10, 7,  3,  "middle"},
        {A_basic, 10, 1,  0,  "first"},
        {A_basic, 10, 19, 9,  "last"},
        {A_basic, 10, 0,  -1, "smaller than all"},
        {A_basic, 10, 20, -1, "larger than all"},
        {A_basic, 10, 8,  -1, "missing"},
        {A_dummy, 0,  5,  -1, "empty array"},
        {A_single, 1, 5,  0,  "single found"},
        {A_single, 1, 3,  -1, "single missing"},
    };
    int n_cases = (int)(sizeof(cases) / sizeof(cases[0]));
    int failures = 0, total = 0;
    for (int f = 0; f < 8; f++) {
        for (int i = 0; i < n_cases; i++) {
            total++;
            int res = funcs[f](cases[i].A, cases[i].n, cases[i].t);
            if (res != cases[i].exp) {
                printf("  [FAIL] %s: t=%d (%s) -> got %d, expected %d\n",
                       names[f], cases[i].t, cases[i].desc, res, cases[i].exp);
                failures++;
            }
        }
    }
    if (failures == 0) printf("  All %d tests passed.\n", total);
    printf("\nFailures: %d/%d\n\n", failures, total);
    return (SectionResult){failures == 0, total};
}

// =============================================================================
// 2. Duplicates: 10 leftmost + 10 rightmost + 12 any = 32 tests
// =============================================================================

static SectionResult test_duplicates(void) {
    banner("Duplicates (Leftmost/Rightmost/Any)");
    // A_dup index: 0  1  2  3  4  5  6  7  8  9  10 11
    //       value: 1  2  2  2  3  3  5  5  5  5  7  9
    int failures = 0, total = 0;

    // 1. Leftmost (bsearch3, bsearch_cplusplus): 5 cases x 2 funcs
    struct { int t; int exp; const char *desc; } cl[] = {
        {2, 1, "multiple 2s"}, {5, 6, "multiple 5s"}, {1, 0, "single start"},
        {9, 11, "single end"}, {4, -1, "not present"},
    };
    SearchFunc lf[] = {bsearch3, bsearch_cplusplus};
    const char *lfn[] = {"bsearch3", "bsearch_cpp"};
    for (int f = 0; f < 2; f++)
        for (int i = 0; i < 5; i++) {
            total++;
            int res = lf[f](A_dup, 12, cl[i].t);
            if (res != cl[i].exp) {
                printf("  [FAIL] %s leftmost: t=%d (%s) -> got %d, expected %d\n",
                       lfn[f], cl[i].t, cl[i].desc, res, cl[i].exp);
                failures++;
            }
        }

    // 2. Rightmost (bsearch4, bsearch5): 5 cases x 2 funcs
    struct { int t; int exp; const char *desc; } cr[] = {
        {2, 3, "multiple 2s"}, {5, 9, "multiple 5s"}, {1, 0, "single start"},
        {9, 11, "single end"}, {4, -1, "not present"},
    };
    SearchFunc rf[] = {bsearch4, bsearch5};
    const char *rfn[] = {"bsearch4", "bsearch5"};
    for (int f = 0; f < 2; f++)
        for (int i = 0; i < 5; i++) {
            total++;
            int res = rf[f](A_dup, 12, cr[i].t);
            if (res != cr[i].exp) {
                printf("  [FAIL] %s rightmost: t=%d (%s) -> got %d, expected %d\n",
                       rfn[f], cr[i].t, cr[i].desc, res, cr[i].exp);
                failures++;
            }
        }

    // 3. Any match (bsearch1, bsearch2, bsd, gcc): 3 cases x 4 funcs
    //    Any valid index of t is accepted; -1 required when absent.
    struct { int t; const char *desc; } ca[] = {
        {2, "multiple 2s"}, {5, "multiple 5s"}, {4, "not present"},
    };
    SearchFunc af[] = {bsearch1, bsearch2, bsearch_bsd, bsearch_gcc};
    const char *afn[] = {"bsearch1", "bsearch2", "bsearch_bsd", "bsearch_gcc"};
    for (int f = 0; f < 4; f++)
        for (int i = 0; i < 3; i++) {
            total++;
            int res = af[f](A_dup, 12, ca[i].t);
            int exists = contains(A_dup, 12, ca[i].t);
            int ok = exists ? (res >= 0 && res < 12 && A_dup[res] == ca[i].t)
                            : (res == -1);
            if (!ok) {
                printf("  [FAIL] %s any: t=%d (%s) -> got %d\n",
                       afn[f], ca[i].t, ca[i].desc, res);
                failures++;
            }
        }

    if (failures == 0) printf("  All %d tests passed.\n", total);
    printf("\nFailures: %d/%d\n\n", failures, total);
    return (SectionResult){failures == 0, total};
}

// =============================================================================
// 3. Edge Cases (all same elements): 2 + 2 = 4 tests
// =============================================================================

static SectionResult test_edge_cases(void) {
    banner("Edge Cases (All Same Elements)");
    int failures = 0, total = 0;
    SearchFunc lf[] = {bsearch3, bsearch_cplusplus};
    SearchFunc rf[] = {bsearch4, bsearch5};
    const char *lfn[] = {"bsearch3", "bsearch_cpp"};
    const char *rfn[] = {"bsearch4", "bsearch5"};
    for (int f = 0; f < 2; f++) {
        total++;
        int res = lf[f](A_same, 5, 3);
        if (res != 0) {
            printf("  [FAIL] %s all-same leftmost: got %d, expected 0\n", lfn[f], res);
            failures++;
        }
    }
    for (int f = 0; f < 2; f++) {
        total++;
        int res = rf[f](A_same, 5, 3);
        if (res != 4) {
            printf("  [FAIL] %s all-same rightmost: got %d, expected 4\n", rfn[f], res);
            failures++;
        }
    }
    if (failures == 0) printf("  All %d tests passed.\n", total);
    printf("\nFailures: %d/%d\n\n", failures, total);
    return (SectionResult){failures == 0, total};
}

// =============================================================================
// 4. Derived Functions: 6+6+6+6+6+7 = 37 tests
// =============================================================================

static SectionResult test_derived_functions(void) {
    banner("Derived Functions");
    // A_derived index: 0  1  2  3  4  5  6  7   8   9
    //           value: 1  3  5  5  5  7  9  11  13  15
    int failures = 0, total = 0;
    const int *A = A_derived;
    int n = 10;

    typedef struct { int t; int exp; const char *desc; } DerivedCase;
    DerivedCase
    c_rank[] = {
        {0, 0, "smaller than all"}, {1, 0, "equal to first"},
        {5, 2, "equal to duplicates"}, {6, 5, "between 5s and 7"},
        {15, 9, "equal to last"}, {20, 10, "larger than all"},
    },
    c_pred[] = {
        {0, -1, "smaller than all"}, {1, -1, "equal to first"},
        {5, 1, "A[1]=3 < 5"}, {6, 4, "A[4]=5 < 6"},
        {15, 8, "A[8]=13 < 15"}, {20, 9, "A[9]=15 < 20"},
    },
    c_succ[] = {
        {0, 0, "A[0]=1 > 0"}, {1, 1, "A[1]=3 > 1"},
        {5, 5, "A[5]=7 > 5"}, {6, 5, "A[5]=7 > 6"},
        {15, -1, "no element > 15"}, {20, -1, "larger than all"},
    },
    c_floor[] = {
        {0, -1, "smaller than all"}, {1, 0, "exact match first"},
        {5, 4, "rightmost of duplicates"}, {6, 4, "A[4]=5 <= 6"},
        {15, 9, "exact match last"}, {20, 9, "A[9]=15 <= 20"},
    },
    c_ceil[] = {
        {0, 0, "A[0]=1 >= 0"}, {1, 0, "exact match first"},
        {5, 2, "leftmost of duplicates"}, {6, 5, "A[5]=7 >= 6"},
        {15, 9, "exact match last"}, {20, -1, "larger than all"},
    };

    struct { const char *name; SearchFunc fn; const DerivedCase *cases; }
    groups[] = {
        {"find_rank",        find_rank,        c_rank},
        {"find_pred_strict", find_pred_strict, c_pred},
        {"find_succ_strict", find_succ_strict, c_succ},
        {"find_floor",       find_floor,       c_floor},
        {"find_ceil",        find_ceil,        c_ceil},
    };
    for (int g = 0; g < 5; g++)
        for (int i = 0; i < 6; i++) {
            total++;
            int res = groups[g].fn(A, n, groups[g].cases[i].t);
            if (res != groups[g].cases[i].exp) {
                printf("  [FAIL] %s: t=%d (%s) -> got %d, expected %d\n",
                       groups[g].name, groups[g].cases[i].t,
                       groups[g].cases[i].desc, res, groups[g].cases[i].exp);
                failures++;
            }
        }

    // find_range: 7 cases
    struct { int a, b, exp; const char *desc; } c_range[] = {
        {5, 5, 3,  "count all 5s"},
        {1, 15, 10, "count all elements"},
        {2, 4, 1,  "count [2,4] -> only 3"},
        {5, 7, 4,  "count [5,7] -> 5,5,5,7"},
        {8, 8, 0,  "count [8,8] -> none"},
        {0, 0, 0,  "count [0,0] -> none"},
        {16, 20, 0, "count [16,20] -> none"},
    };
    for (int i = 0; i < 7; i++) {
        total++;
        int res = find_range(A, n, c_range[i].a, c_range[i].b);
        if (res != c_range[i].exp) {
            printf("  [FAIL] find_range: [%d,%d] (%s) -> got %d, expected %d\n",
                   c_range[i].a, c_range[i].b, c_range[i].desc, res, c_range[i].exp);
            failures++;
        }
    }

    if (failures == 0) printf("  All %d tests passed.\n", total);
    printf("\nFailures: %d/%d\n\n", failures, total);
    return (SectionResult){failures == 0, total};
}

// =============================================================================
// 5. Bisect Functions: 6 + 6 = 12 tests
// =============================================================================

static SectionResult test_bisect_functions(void) {
    banner("Bisect Functions");
    int failures = 0, total = 0;
    struct { const int *A; int n; int t; int exp; const char *desc; }
    cl[] = {
        {A_dup, 12, 2, 1,  "multiple 2s"},
        {A_dup, 12, 5, 6,  "multiple 5s"},
        {A_dup, 12, 4, 6,  "not present"},
        {A_dup, 12, 0, 0,  "smaller than all"},
        {A_dup, 12, 10, 12, "larger than all"},
        {A_dummy, 0, 5, 0, "empty array"},
    },
    cr[] = {
        {A_dup, 12, 2, 4,  "multiple 2s"},
        {A_dup, 12, 5, 10, "multiple 5s"},
        {A_dup, 12, 4, 6,  "not present"},
        {A_dup, 12, 0, 0,  "smaller than all"},
        {A_dup, 12, 10, 12, "larger than all"},
        {A_dummy, 0, 5, 0, "empty array"},
    };
    for (int i = 0; i < 6; i++) {
        total++;
        int res = bisect_left(cl[i].A, cl[i].n, cl[i].t);
        if (res != cl[i].exp) {
            printf("  [FAIL] bisect_left: t=%d (%s) -> got %d, expected %d\n",
                   cl[i].t, cl[i].desc, res, cl[i].exp);
            failures++;
        }
    }
    for (int i = 0; i < 6; i++) {
        total++;
        int res = bisect_right(cr[i].A, cr[i].n, cr[i].t);
        if (res != cr[i].exp) {
            printf("  [FAIL] bisect_right: t=%d (%s) -> got %d, expected %d\n",
                   cr[i].t, cr[i].desc, res, cr[i].exp);
            failures++;
        }
    }
    if (failures == 0) printf("  All %d tests passed.\n", total);
    printf("\nFailures: %d/%d\n\n", failures, total);
    return (SectionResult){failures == 0, total};
}

// =============================================================================
// 6. Leftmost/Rightmost Consistency: 50 random tests (seed 123)
// =============================================================================

static SectionResult test_leftmost_rightmost_consistency(void) {
    banner("Leftmost/Rightmost Consistency");
    srand(123);
    int num_tests = 50;
    int passed = 0, failed = 0;
    int buf[100];

    for (int i = 0; i < num_tests; i++) {
        int n = 10 + rand() % 91; // 10..100
        for (int j = 0; j < n; j++) buf[j] = 1 + rand() % 20; // 1..20
        qsort(buf, (size_t)n, sizeof(int), cmp_int);
        int t = buf[rand() % n]; // always present

        int left_idx  = bsearch3(buf, n, t);
        int right_idx = bsearch4(buf, n, t);
        int any1 = bsearch1(buf, n, t);
        int any2 = bsearch2(buf, n, t);
        int any5 = bsearch5(buf, n, t);
        int left_cpp = bsearch_cplusplus(buf, n, t);

        int ok = (left_idx <= any1 && any1 <= right_idx &&
                  left_idx <= any2 && any2 <= right_idx &&
                  left_idx <= any5 && any5 <= right_idx &&
                  left_cpp == left_idx);
        int idxs[] = {left_idx, right_idx, any1, any2, any5, left_cpp};
        for (int k = 0; k < 6 && ok; k++)
            ok = (idxs[k] >= 0 && idxs[k] < n && buf[idxs[k]] == t);

        if (ok) passed++;
        else {
            failed++;
            printf("  [FAIL] Test %d: t=%d leftmost=%d rightmost=%d "
                   "b1=%d b2=%d b5=%d cpp=%d\n",
                   i, t, left_idx, right_idx, any1, any2, any5, left_cpp);
        }
    }
    printf("\nConsistency tests: %d/%d passed, %d failed\n\n",
           passed, num_tests, failed);
    return (SectionResult){failed == 0, num_tests};
}

// =============================================================================
// 7. Random Stress: 100 runs x 8 variants = 800 tests (seed 42)
// =============================================================================

static SectionResult test_random_stress(void) {
    banner("Random Stress Test (100 runs)");
    srand(42);
    int num_runs = 100;
    SearchFunc funcs[] = {bsearch1, bsearch2, bsearch3, bsearch4, bsearch5,
                          bsearch_bsd, bsearch_gcc, bsearch_cplusplus};
    const char *names[] = {"bsearch1", "bsearch2", "bsearch3", "bsearch4",
                           "bsearch5", "bsearch_bsd", "bsearch_gcc",
                           "bsearch_cpp"};
    int n_funcs = 8;
    int total_tests = num_runs * n_funcs;
    int passed = 1;
    int buf[50];

    for (int run = 0; run < num_runs; run++) {
        int n = rand() % 51; // 0..50
        for (int j = 0; j < n; j++) buf[j] = rand() % 101; // 0..100
        qsort(buf, (size_t)n, sizeof(int), cmp_int);
        if (n == 0) continue;

        int t = (rand() % 100 < 80) ? buf[rand() % n] : rand() % 101;
        int exists = contains(buf, n, t);

        for (int f = 0; f < n_funcs; f++) {
            int res = funcs[f](buf, n, t);
            if (exists) {
                if (res == -1 || res < 0 || res >= n || buf[res] != t) {
                    printf("  [FAIL] %s failed to find %d\n", names[f], t);
                    passed = 0;
                }
            } else {
                if (res != -1) {
                    printf("  [FAIL] %s found non-existent %d\n", names[f], t);
                    passed = 0;
                }
            }
        }
    }
    if (passed) printf("  All %d random stress tests passed.\n", total_tests);
    printf("\nFailures: %s/%d\n\n", passed ? "0" : "some", total_tests);
    return (SectionResult){passed, total_tests};
}

// =============================================================================
// 8. Java binarySearch: 4 + 8 + 80 + 3 = 95 tests
// =============================================================================

static SectionResult test_java_bsearch(void) {
    banner("Java binarySearch (insertion point semantics)");
    int failures = 0, total = 0;
    const int *A = A_basic;
    int n = 10;

    // --- Found cases: result >= 0 and A[result] == t ---
    struct { const int *A; int n; int t; int exp; const char *desc; } fc[] = {
        {A, n, 7, 3, "middle"},
        {A, n, 1, 0, "first"},
        {A, n, 19, 9, "last"},
        {A_single, 1, 5, 0, "single found"},
    };
    for (int i = 0; i < 4; i++) {
        total++;
        int res = bsearch_java(fc[i].A, fc[i].n, fc[i].t);
        if (res != fc[i].exp) {
            printf("  [FAIL] Found: t=%d (%s): got %d, expected %d\n",
                   fc[i].t, fc[i].desc, res, fc[i].exp);
            failures++;
        }
    }

    // --- Not-found cases: result < 0, decode insertion point ---
    struct { const int *A; int n; int t; int exp_ip; const char *desc; } nf[] = {
        {A, n, 0, 0,  "smaller than all"},
        {A, n, 20, 10, "larger than all"},
        {A, n, 8, 4,  "between 7 and 9"},
        {A, n, 2, 1,  "between 1 and 3"},
        {A, n, 18, 9, "between 17 and 19"},
        {A_dummy, 0, 5, 0, "empty array"},
        {A_single, 1, 3, 0, "single smaller"},
        {A_single, 1, 7, 1, "single larger"},
    };
    for (int i = 0; i < 8; i++) {
        total++;
        int res = bsearch_java(nf[i].A, nf[i].n, nf[i].t);
        if (res >= 0) {
            printf("  [FAIL] Not-found: t=%d (%s): got %d (non-negative)\n",
                   nf[i].t, nf[i].desc, res);
            failures++;
            continue;
        }
        int ip = -(res + 1);
        if (ip != nf[i].exp_ip) {
            printf("  [FAIL] Not-found: t=%d (%s): insertion point %d, expected %d\n",
                   nf[i].t, nf[i].desc, ip, nf[i].exp_ip);
            failures++;
        }
    }

    // --- Insertion point == bisect_left for all cases: 5 arrays x 16 targets ---
    int ta1[] = {1, 3, 5, 7, 9};
    int ta2[] = {2, 2, 2, 2};
    int ta3[] = {1, 2, 3, 4, 5, 6, 7, 8, 9, 10};
    int ta4[] = {10};
    struct { const int *A; int n; } tarrs[] = {
        {ta1, 5}, {ta2, 4}, {ta3, 10}, {ta4, 1}, {A_dummy, 0},
    };
    for (int a = 0; a < 5; a++) {
        for (int t = -1; t < 15; t++) {
            total++;
            int res = bsearch_java(tarrs[a].A, tarrs[a].n, t);
            int bl = bisect_left(tarrs[a].A, tarrs[a].n, t);
            if (res >= 0) {
                if (res >= tarrs[a].n || tarrs[a].A[res] != t) {
                    printf("  [FAIL] arr#%d, t=%d: found at %d but A[%d] != %d\n",
                           a, t, res, res, t);
                    failures++;
                }
            } else {
                int ip = -(res + 1);
                if (ip != bl) {
                    printf("  [FAIL] arr#%d, t=%d: insertion point %d != bisect_left %d\n",
                           a, t, ip, bl);
                    failures++;
                }
            }
        }
    }

    // --- Duplicates: found index within [leftmost, rightmost] ---
    int dup_targets[] = {2, 3, 5};
    for (int i = 0; i < 3; i++) {
        total++;
        int t = dup_targets[i];
        int res = bsearch_java(A_dup, 12, t);
        int left = bsearch3(A_dup, 12, t);
        int right = bsearch4(A_dup, 12, t);
        if (!(res >= 0 && left <= res && res <= right && A_dup[res] == t)) {
            printf("  [FAIL] Duplicates: t=%d: got %d, expected in [%d, %d]\n",
                   t, res, left, right);
            failures++;
        }
    }

    if (failures == 0) printf("  All %d tests passed.\n", total);
    printf("\nFailures: %d/%d\n\n", failures, total);
    return (SectionResult){failures == 0, total};
}

// =============================================================================
// 9. Ultimate bsearch (all 3 versions): 8455 tests
// =============================================================================

static SectionResult test_ultimate_bsearch(void) {
    banner("bsearch_ultimate (all 3 versions)");
    int failures = 0, total = 0;
    UltSearchFunc versions[] = {bsearch_ultimate, bsearch_ultimate_v2,
                                bsearch_ultimate_v3};
    const char *vnames[] = {"V1 self-contained", "V2 compositional",
                            "V3 count-based"};

    // --- Unique element found: (i, i) --- 4 cases x 3 versions = 12
    struct { const int *A; int n; int t; int el, er; const char *desc; } uc[] = {
        {A_basic, 10, 7,  3, 3, "middle"},
        {A_basic, 10, 1,  0, 0, "first"},
        {A_basic, 10, 19, 9, 9, "last"},
        {A_single, 1, 5,  0, 0, "single element"},
    };
    for (int v = 0; v < 3; v++)
        for (int i = 0; i < 4; i++) {
            total++;
            UltimateResult r = versions[v](uc[i].A, uc[i].n, uc[i].t);
            if (r.left != uc[i].el || r.right != uc[i].er) {
                printf("  [FAIL] %s Unique %s: t=%d, got (%d,%d), expected (%d,%d)\n",
                       vnames[v], uc[i].desc, uc[i].t, r.left, r.right,
                       uc[i].el, uc[i].er);
                failures++;
            }
        }

    // --- Duplicates found: (l, r), l < r --- 5 cases x 3 versions = 15
    int all4[] = {4, 4, 4, 4, 4};
    int two5[] = {5, 5};
    struct { const int *A; int n; int t; int el, er; const char *desc; } dc[] = {
        {A_dup, 12, 2, 1, 3, "three 2s"},
        {A_dup, 12, 3, 4, 5, "two 3s"},
        {A_dup, 12, 5, 6, 9, "four 5s"},
        {all4, 5, 4, 0, 4, "all same"},
        {two5, 2, 5, 0, 1, "two dups"},
    };
    for (int v = 0; v < 3; v++)
        for (int i = 0; i < 5; i++) {
            total++;
            UltimateResult r = versions[v](dc[i].A, dc[i].n, dc[i].t);
            if (r.left != dc[i].el || r.right != dc[i].er) {
                printf("  [FAIL] %s Duplicate %s: t=%d, got (%d,%d), expected (%d,%d)\n",
                       vnames[v], dc[i].desc, dc[i].t, r.left, r.right,
                       dc[i].el, dc[i].er);
                failures++;
            }
        }

    // --- Not found: (-1, j), j = bisect_left --- 7 cases x 3 versions = 21
    struct { const int *A; int n; int t; int el, er; const char *desc; } nc[] = {
        {A_basic, 10, 0,  -1, 0,  "smaller than all"},
        {A_basic, 10, 20, -1, 10, "larger than all"},
        {A_basic, 10, 8,  -1, 4,  "between 7 and 9"},
        {A_basic, 10, 2,  -1, 1,  "between 1 and 3"},
        {A_dummy, 0,  5,  -1, 0,  "empty array"},
        {A_single, 1, 3,  -1, 0,  "single smaller"},
        {A_single, 1, 7,  -1, 1,  "single larger"},
    };
    for (int v = 0; v < 3; v++)
        for (int i = 0; i < 7; i++) {
            total++;
            UltimateResult r = versions[v](nc[i].A, nc[i].n, nc[i].t);
            if (r.left != nc[i].el || r.right != nc[i].er) {
                printf("  [FAIL] %s Not-found %s: t=%d, got (%d,%d), expected (%d,%d)\n",
                       vnames[v], nc[i].desc, nc[i].t, r.left, r.right,
                       nc[i].el, nc[i].er);
                failures++;
            }
        }

    // --- All-same arrays: 6 sizes x 3 versions x 3 checks = 54 ---
    int same_sizes[] = {1, 2, 3, 5, 10, 100};
    int same_buf[100];
    for (int s = 0; s < 6; s++) {
        int sz = same_sizes[s];
        for (int j = 0; j < sz; j++) same_buf[j] = 42;
        for (int v = 0; v < 3; v++) {
            UltimateResult r;
            total++;
            r = versions[v](same_buf, sz, 42);
            if (r.left != 0 || r.right != sz - 1) {
                printf("  [FAIL] %s All-same size=%d: got (%d,%d), expected (0,%d)\n",
                       vnames[v], sz, r.left, r.right, sz - 1);
                failures++;
            }
            total++;
            r = versions[v](same_buf, sz, 41);
            if (r.left != -1 || r.right != 0) {
                printf("  [FAIL] %s All-same less size=%d: got (%d,%d)\n",
                       vnames[v], sz, r.left, r.right);
                failures++;
            }
            total++;
            r = versions[v](same_buf, sz, 43);
            if (r.left != -1 || r.right != sz) {
                printf("  [FAIL] %s All-same greater size=%d: got (%d,%d)\n",
                       vnames[v], sz, r.left, r.right);
                failures++;
            }
        }
    }

    // --- Duplicates at boundaries: 3 cases x 3 versions = 9 ---
    int A_bnd[] = {1, 1, 1, 5, 9, 9, 9};
    struct { int t; int el, er; const char *desc; } bc[] = {
        {1, 0, 2, "dups at start"},
        {9, 4, 6, "dups at end"},
        {5, 3, 3, "unique middle"},
    };
    for (int v = 0; v < 3; v++)
        for (int i = 0; i < 3; i++) {
            total++;
            UltimateResult r = versions[v](A_bnd, 7, bc[i].t);
            if (r.left != bc[i].el || r.right != bc[i].er) {
                printf("  [FAIL] %s Boundary %s: t=%d, got (%d,%d), expected (%d,%d)\n",
                       vnames[v], bc[i].desc, bc[i].t, r.left, r.right,
                       bc[i].el, bc[i].er);
                failures++;
            }
        }

    // --- Powers of two: 12 exponents x 3 versions x 4 checks = 144 ---
    static int pow_buf[2048];
    for (int e = 0; e < 12; e++) {
        int n = 1 << e;
        for (int j = 0; j < n; j++) pow_buf[j] = j;
        for (int v = 0; v < 3; v++) {
            UltimateResult r;
            total++;
            r = versions[v](pow_buf, n, 0);
            if (r.left != 0 || r.right != 0) {
                printf("  [FAIL] %s pow2 n=%d first: got (%d,%d)\n",
                       vnames[v], n, r.left, r.right);
                failures++;
            }
            total++;
            r = versions[v](pow_buf, n, n - 1);
            if (r.left != n - 1 || r.right != n - 1) {
                printf("  [FAIL] %s pow2 n=%d last: got (%d,%d)\n",
                       vnames[v], n, r.left, r.right);
                failures++;
            }
            total++;
            r = versions[v](pow_buf, n, -1);
            if (r.left != -1 || r.right != 0) {
                printf("  [FAIL] %s pow2 n=%d before: got (%d,%d)\n",
                       vnames[v], n, r.left, r.right);
                failures++;
            }
            total++;
            r = versions[v](pow_buf, n, n);
            if (r.left != -1 || r.right != n) {
                printf("  [FAIL] %s pow2 n=%d after: got (%d,%d)\n",
                       vnames[v], n, r.left, r.right);
                failures++;
            }
        }
    }

    // --- Cross-validation: 200 random arrays x 41 targets = 8200 (seed 999) ---
    srand(999);
    int xbuf[50];
    for (int run = 0; run < 200; run++) {
        int n = rand() % 51; // 0..50
        for (int j = 0; j < n; j++) xbuf[j] = rand() % 31; // 0..30
        qsort(xbuf, (size_t)n, sizeof(int), cmp_int);
        for (int t = -5; t < 36; t++) {
            total++;
            UltimateResult r0 = versions[0](xbuf, n, t);
            UltimateResult r1 = versions[1](xbuf, n, t);
            UltimateResult r2 = versions[2](xbuf, n, t);
            if (r0.left != r1.left || r0.right != r1.right ||
                r0.left != r2.left || r0.right != r2.right) {
                printf("  [FAIL] Cross-validation mismatch: n=%d, t=%d: "
                       "(%d,%d) (%d,%d) (%d,%d)\n", n, t,
                       r0.left, r0.right, r1.left, r1.right, r2.left, r2.right);
                failures++;
            }
            int bl = bisect_left(xbuf, n, t);
            if (r0.left == -1) {
                if (r0.right != bl) {
                    printf("  [FAIL] Insertion point: n=%d, t=%d: got %d, expected %d\n",
                           n, t, r0.right, bl);
                    failures++;
                }
            } else {
                int left3 = bsearch3(xbuf, n, t);
                int right4 = bsearch4(xbuf, n, t);
                if (r0.left != left3 || r0.right != right4) {
                    printf("  [FAIL] Left/right: n=%d, t=%d: got (%d,%d), "
                           "expected (%d,%d)\n", n, t, r0.left, r0.right,
                           left3, right4);
                    failures++;
                }
            }
        }
    }

    if (failures == 0) printf("  All %d tests passed.\n", total);
    printf("\nFailures: %d/%d\n\n", failures, total);
    return (SectionResult){failures == 0, total};
}

// =============================================================================
// 10. Faulty Bug Detection: 9 tests (mirrors the Python suite's 9 detections)
// =============================================================================
//
// In the Python suite, out-of-bounds bugs surface as IndexError or as
// Python's negative-index wraparound. In C the same accesses are undefined
// behavior, so the faulty implementations guard them and return sentinel
// codes instead: -2 = infinite loop detected, -3 = out-of-bounds access
// detected. Each test below corresponds 1:1 to a Python detection.

static SectionResult test_faulty_implementations(void) {
    banner("Faulty Implementations - Bug Detection");
    int A[] = {1, 3, 5, 7, 9};
    int n = 5;
    int A32[] = {1, 2, 2, 2, 3, 4};
    int Asmall[] = {10, 20, 30, 40, 50};
    int A12[] = {1, 2};

    typedef struct { const char *name; int got; int want; } FaultyCheck;
    FaultyCheck checks[9];

    // 1. bsearch1_faulty_v1: l <= r with exclusive r -> OOB on t larger than all
    checks[0] = (FaultyCheck){"bsearch1_faulty_v1 OOB",
                              bsearch1_faulty_v1(A, n, 10), -3};
    // 2. bsearch2_faulty_v1: r = m with inclusive bounds -> infinite loop
    checks[1] = (FaultyCheck){"bsearch2_faulty_v1 infinite loop",
                              bsearch2_faulty_v1(A, n, 2), -2};
    // 3. bsearch2_faulty_v2: r = n with l <= r loop -> OOB
    checks[2] = (FaultyCheck){"bsearch2_faulty_v2 OOB",
                              bsearch2_faulty_v2(A, n, 10), -3};
    // 4. bsearch3_faulty_v1: missing l < n check -> OOB (IndexError in Python)
    checks[3] = (FaultyCheck){"bsearch3_faulty_v1 OOB",
                              bsearch3_faulty_v1(A, n, 10), -3};
    // 5. bsearch3_faulty_v1 on empty array -> OOB (IndexError in Python)
    checks[4] = (FaultyCheck){"bsearch3_faulty_v1 empty",
                              bsearch3_faulty_v1(A_dummy, 0, 5), -3};
    // 6. bsearch3_faulty_v2: <= instead of < -> wrong (non-leftmost) result.
    //    Bug detected when the result differs from the correct leftmost (1).
    checks[5] = (FaultyCheck){"bsearch3_faulty_v2 wrong result",
                              (bsearch3_faulty_v2(A32, 6, 2) != 1) ? 1 : 0, 1};
    // 7. bsearch4_faulty_v1: missing r > 0 check -> A[-1] access
    //    (Python's negative indexing masks this; C guards and returns -3)
    checks[6] = (FaultyCheck){"bsearch4_faulty_v1 invalid A[-1]",
                              bsearch4_faulty_v1(Asmall, 5, 5), -3};
    // 8. bsearch5_faulty_v1: floor instead of ceiling -> infinite loop
    checks[7] = (FaultyCheck){"bsearch5_faulty_v1 infinite loop",
                              bsearch5_faulty_v1(A, n, 4), -2};
    // 9. bsearch5_faulty_v1 on [1,2], t=2 -> infinite loop
    checks[8] = (FaultyCheck){"bsearch5_faulty_v1 infinite loop 2",
                              bsearch5_faulty_v1(A12, 2, 2), -2};

    int detected = 0;
    for (int i = 0; i < 9; i++) {
        int ok = (checks[i].got == checks[i].want);
        printf("  %s: %s\n", ok ? "[DETECTED]" : "[MISSED]", checks[i].name);
        if (ok) detected++;
    }
    printf("\nTotal: %d/9 bugs detected\n\n", detected);
    return (SectionResult){detected == 9, 9};
}

// =============================================================================
// Main
// =============================================================================

int main(void) {
    printf("\n============================================================\n");
    printf(" BINARY SEARCH VARIANTS - TEST SUITE (C)\n");
    printf("============================================================\n\n");

    // Run sequentially (initializer-list evaluation order is indeterminately
    // sequenced in C, and the sections print as they run).
    typedef struct { const char *name; SectionResult r; } NamedResult;
    NamedResult results[10];
    results[0] = (NamedResult){"Basic Search",                   test_basic_search()};
    results[1] = (NamedResult){"Duplicates",                     test_duplicates()};
    results[2] = (NamedResult){"Edge Cases",                     test_edge_cases()};
    results[3] = (NamedResult){"Derived Functions",              test_derived_functions()};
    results[4] = (NamedResult){"Bisect Functions",               test_bisect_functions()};
    results[5] = (NamedResult){"Leftmost/Rightmost Consistency", test_leftmost_rightmost_consistency()};
    results[6] = (NamedResult){"Random Stress Test",             test_random_stress()};
    results[7] = (NamedResult){"Java binarySearch",              test_java_bsearch()};
    results[8] = (NamedResult){"Ultimate bsearch",               test_ultimate_bsearch()};
    results[9] = (NamedResult){"Faulty Bug Detection",           test_faulty_implementations()};
    int n_sections = 10;

    printf("\n============================================================\n");
    printf(" FINAL SUMMARY\n");
    printf("============================================================\n");
    int all_passed = 1;
    int total_tests = 0;
    for (int i = 0; i < n_sections; i++) {
        printf("  %s: %s (%d tests)\n",
               results[i].r.passed ? "\u2713 PASS" : "\u2717 FAIL",
               results[i].name, results[i].r.count);
        total_tests += results[i].r.count;
        if (!results[i].r.passed) all_passed = 0;
    }
    printf("============================================================\n");
    if (all_passed)
        printf(" ALL %d TESTS PASSED!\n", total_tests);
    else
        printf(" SOME TESTS FAILED! (Total: %d)\n", total_tests);
    printf("============================================================\n\n");

    return all_passed ? 0 : 1;
}
