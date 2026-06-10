// SPDX-License-Identifier: MIT
// Copyright (c) 2026 Ali Dasdan. See LICENSE in the repository root.
#ifndef BINARY_SEARCH_VARIANTS_H
#define BINARY_SEARCH_VARIANTS_H

#include <stddef.h>

// Result structure for bsearch_ultimate variants
// Corresponds to Python tuple (left, right)
typedef struct {
    int left;
    int right;
} UltimateResult;

// --- Category 1: 3-Way Comparison ---
int bsearch1(const int *A, int n, int t);
int bsearch2(const int *A, int n, int t);

// --- Category 2: 2-Way Comparison ---
int bsearch3(const int *A, int n, int t);
int bsearch4(const int *A, int n, int t);
int bsearch5(const int *A, int n, int t);

// --- Derived Functions ---
int bisect_left(const int *A, int n, int t);
int bisect_right(const int *A, int n, int t);
int find_rank(const int *A, int n, int t);
int find_pred_strict(const int *A, int n, int t);
int find_floor(const int *A, int n, int t);
int find_succ_strict(const int *A, int n, int t);
int find_ceil(const int *A, int n, int t);
int find_range(const int *A, int n, int a, int b);

// --- Standard Library Equivalents ---
int bsearch_bsd(const int *A, int n, int t);
int bsearch_gcc(const int *A, int n, int t);
int bsearch_java(const int *A, int n, int t);
int bsearch_cplusplus(const int *A, int n, int t);

// --- Ultimate Variants ---
UltimateResult bsearch_ultimate(const int *A, int n, int t);
UltimateResult bsearch_ultimate_v2(const int *A, int n, int t);
UltimateResult bsearch_ultimate_v3(const int *A, int n, int t);

// --- Faulty Implementations (for bug detection tests) ---
// These return specific error codes:
// -1: Not found (normal)
// -2: Infinite loop detected
// -3: Out of bounds access detected
int bsearch1_faulty_v1(const int *A, int n, int t);
int bsearch2_faulty_v1(const int *A, int n, int t);
int bsearch2_faulty_v2(const int *A, int n, int t);
int bsearch3_faulty_v1(const int *A, int n, int t);
int bsearch3_faulty_v2(const int *A, int n, int t);
int bsearch4_faulty_v1(const int *A, int n, int t);
int bsearch5_faulty_v1(const int *A, int n, int t);

#endif
