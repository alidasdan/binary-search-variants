// SPDX-License-Identifier: MIT
// Copyright (c) 2026 Ali Dasdan. See LICENSE in the repository root.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include "binary_search_variants.h"

// =============================================================================
// Utilities
// =============================================================================

// High-resolution timer
double get_time() {
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return ts.tv_sec + ts.tv_nsec * 1e-9;
}

// Shuffle array
void shuffle(int *array, int n) {
    for (int i = n - 1; i > 0; i--) {
        int j = rand() % (i + 1);
        int t = array[i]; array[i] = array[j]; array[j] = t;
    }
}

// Array Generators
int* make_unique_array(int n) {
    int *arr = malloc(n * sizeof(int));
    for (int i = 0; i < n; i++) arr[i] = i * 2; // 0, 2, 4, ...
    return arr;
}

int* make_duplicate_array(int n) {
    int *arr = malloc(n * sizeof(int));
    int v = 0;
    int count = 0;
    while (count < n) {
        int copies = (v / 100) + 1; // More dups for larger values
        int chunk = (copies < n - count) ? copies : (n - count);
        for (int i = 0; i < chunk; i++) arr[count++] = v;
        v++;
    }
    return arr;
}

// =============================================================================
// Benchmarking Engine
// =============================================================================

typedef struct {
    const char *name;
    double elapsed;
    double us_per;
    double mops;
} BenchResult;

// Function pointer types
typedef int (*IntFunc)(const int*, int, int);
typedef UltimateResult (*UltFunc)(const int*, int, int);

// Helper to run a benchmark for "int return" variants
BenchResult run_int_bench(const char* name, IntFunc func, 
                          const int* A, int n, const int* targets, int n_targs) {
    // Warmup
    for (int i = 0; i < (n_targs < 100 ? n_targs : 100); i++) func(A, n, targets[i]);

    double start = get_time();
    volatile long long checksum = 0; // Prevent optimization
    for (int i = 0; i < n_targs; i++) {
        int res = func(A, n, targets[i]);
        if (res >= 0) checksum += res;
    }
    double end = get_time();
    
    double elapsed = end - start;
    return (BenchResult){name, elapsed, (elapsed/n_targs)*1e6, (n_targs/elapsed)/1e6};
}

// Helper to run a benchmark for "UltimateResult return" variants
BenchResult run_ult_bench(const char* name, UltFunc func, 
                          const int* A, int n, const int* targets, int n_targs) {
    // Warmup
    for (int i = 0; i < (n_targs < 100 ? n_targs : 100); i++) func(A, n, targets[i]);

    double start = get_time();
    volatile long long checksum = 0;
    for (int i = 0; i < n_targs; i++) {
        UltimateResult r = func(A, n, targets[i]);
        if (r.left != -1) checksum += r.left;
    }
    double end = get_time();
    
    double elapsed = end - start;
    return (BenchResult){name, elapsed, (elapsed/n_targs)*1e6, (n_targs/elapsed)/1e6};
}

// Print header
void print_header(const char* title, int n, int searches) {
    printf("\n========================================================================\n");
    printf("  %s\n", title);
    printf("  Array size: %d  |  Searches: %d\n", n, searches);
    printf("========================================================================\n");
    printf("  %-32s  %10s  %10s  %8s\n", "Variant", "Total (s)", "us/search", "Mops/s");
    printf("  --------------------------------  ----------  ----------  --------\n");
}

// =============================================================================
// Scenarios
// =============================================================================

void bench_found_targets(int n) {
    int *A = make_unique_array(n);
    int *targets = malloc(n * sizeof(int));
    memcpy(targets, A, n * sizeof(int));
    shuffle(targets, n);

    print_header("ALL FOUND -- Unique keys", n, n);

    run_int_bench("bsearch1  [l,r) 3-way", bsearch1, A, n, targets, n);
    BenchResult r2 = run_int_bench("bsearch2  [l,r] 3-way", bsearch2, A, n, targets, n); // capture just for printing example
    printf("  %-32s  %10.4f  %10.3f  %8.3f\n", r2.name, r2.elapsed, r2.us_per, r2.mops);
    
    // We print manually to match the loop style or just call helper
    // For brevity, calling helper immediately and printing inside wrapper is cleaner, 
    // but the python script accumulates results. Let's stick to printing inside main loop logic below.
    // Re-doing the structure to be cleaner:
}

// Generic Runner that takes lists of variants
void run_suite(const char* title, int* A, int n, int* targets, int n_targs, int mode) {
    // mode 0: ALL, mode 1: ULTIMATE ONLY
    print_header(title, n, n_targs);

    BenchResult results[20];
    int count = 0;

    // Define variants
    // SINGLE INDEX
    if (mode == 0) {
        results[count++] = run_int_bench("bsearch1  [l,r) 3-way", bsearch1, A, n, targets, n_targs);
        results[count++] = run_int_bench("bsearch2  [l,r] 3-way", bsearch2, A, n, targets, n_targs);
        results[count++] = run_int_bench("bsearch3  leftmost", bsearch3, A, n, targets, n_targs);
        results[count++] = run_int_bench("bsearch4  rightmost", bsearch4, A, n, targets, n_targs);
        results[count++] = run_int_bench("bsearch5  Bottenbruch", bsearch5, A, n, targets, n_targs);
        results[count++] = run_int_bench("bisect_left", bisect_left, A, n, targets, n_targs);
        results[count++] = run_int_bench("bisect_right", bisect_right, A, n, targets, n_targs);
        results[count++] = run_int_bench("bsearch_bsd", bsearch_bsd, A, n, targets, n_targs);
        results[count++] = run_int_bench("bsearch_gcc", bsearch_gcc, A, n, targets, n_targs);
        results[count++] = run_int_bench("bsearch_java", bsearch_java, A, n, targets, n_targs);
        results[count++] = run_int_bench("bsearch_cplusplus", bsearch_cplusplus, A, n, targets, n_targs);
    }

    // ULTIMATE variants (Tuple return)
    results[count++] = run_ult_bench("ultimate V1  self-contained", bsearch_ultimate, A, n, targets, n_targs);
    results[count++] = run_ult_bench("ultimate V2  compositional", bsearch_ultimate_v2, A, n, targets, n_targs);
    results[count++] = run_ult_bench("ultimate V3  count-based", bsearch_ultimate_v3, A, n, targets, n_targs);

    // Print
    for (int i = 0; i < count; i++) {
        printf("  %-32s  %10.4f  %10.3f  %8.3f\n", 
               results[i].name, results[i].elapsed, results[i].us_per, results[i].mops);
    }

    // Find min/max
    double min_time = results[0].elapsed;
    double max_time = results[0].elapsed;
    const char* min_name = results[0].name;
    const char* max_name = results[0].name;

    for (int i = 1; i < count; i++) {
        if (results[i].elapsed < min_time) {
            min_time = results[i].elapsed;
            min_name = results[i].name;
        }
        if (results[i].elapsed > max_time) {
            max_time = results[i].elapsed;
            max_name = results[i].name;
        }
    }

    printf("\n  Fastest: %s  (%.3f us/search)\n", min_name, (min_time/n_targs)*1e6);
    printf("  Slowest: %s  (%.3f us/search)\n", max_name, (max_time/n_targs)*1e6);
    printf("  Ratio:   %.2fx\n", max_time/min_time);
}

int main(int argc, char** argv) {
    int N = 1000000;
    if (argc > 1) N = atoi(argv[1]);
    
    printf("========================================================================\n");
    printf("  BINARY SEARCH VARIANTS -- PERFORMANCE BENCHMARKS (C Implementation)\n");
    printf("  Array size: %d\n", N);
    printf("========================================================================\n");

    srand(time(NULL));

    // 1. ALL FOUND - Unique
    int *A_uniq = make_unique_array(N);
    int *T_uniq = malloc(N * sizeof(int));
    memcpy(T_uniq, A_uniq, N * sizeof(int));
    shuffle(T_uniq, N);
    
    run_suite("ALL FOUND -- Unique keys", A_uniq, N, T_uniq, N, 0);

    // 2. ALL FOUND - With Duplicates
    int *A_dup = make_duplicate_array(N);
    int *T_dup = malloc(N * sizeof(int));
    memcpy(T_dup, A_dup, N * sizeof(int));
    shuffle(T_dup, N);

    run_suite("ALL FOUND -- With duplicates", A_dup, N, T_dup, N, 0);

    // 3. ALL NOT-FOUND - Unique
    // A_uniq has 0, 2, 4... so targets 1, 3, 5... are not found
    int *T_notfound = malloc(N * sizeof(int));
    for(int i=0; i<N; i++) T_notfound[i] = i*2 + 1;
    // Don't shuffle to keep memory access pattern distinct? Python script didn't shuffle not-found.
    // But let's stick to list(range(...)) behavior which is ordered.
    
    run_suite("ALL NOT-FOUND -- Unique keys", A_uniq, N, T_notfound, N, 0);

    // 4. MIXED 50/50 - Unique
    int *T_mixed = malloc(N * sizeof(int));
    for(int i=0; i<N; i+=2) {
        T_mixed[i] = A_uniq[i];       // Found (0, 4, 8...)
        T_mixed[i+1] = A_uniq[i] + 1; // Not found (1, 5, 9...)
    }
    // Note: A_uniq[i] gets every 2nd element (0, 4, 8). 
    // Python code: found = A[::2], not_found = range(1, 2*n, 4).
    // Let's replicate exact Python logic:
    // A = [0, 2, 4, 6, 8, 10...]
    // found = [0, 4, 8...]
    // not_found = [1, 5, 9...]
    // interleaved: 0, 1, 4, 5, 8, 9...
    int nf_val = 1;
    for(int i=0; i<N/2; i++) {
        T_mixed[2*i] = A_uniq[2*i];
        T_mixed[2*i+1] = nf_val;
        nf_val += 4;
    }
    run_suite("MIXED 50/50 found/not-found -- Unique keys", A_uniq, N, T_mixed, N, 0);

    // 5. ULTIMATE COMPARISON - Unique
    run_suite("ULTIMATE COMPARISON -- Unique keys", A_uniq, N, T_uniq, N, 1);

    // 6. ULTIMATE COMPARISON - Duplicates
    run_suite("ULTIMATE COMPARISON -- With duplicates", A_dup, N, T_dup, N, 1);

    free(A_uniq); free(T_uniq); free(T_notfound); free(T_mixed);
    free(A_dup); free(T_dup);

    return 0;
}
