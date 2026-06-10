// SPDX-License-Identifier: MIT
// Copyright (c) 2026 Ali Dasdan. See LICENSE in the repository root.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "binary_search_variants.h"

// Test Case Structure
typedef struct {
    int *array;
    int n;
    int target;
    int expected;
    const char *desc;
} TestCase;

typedef struct {
    int *array;
    int n;
    int target;
    int exp_left;
    int exp_right; // or insertion point if left == -1
    const char *desc;
} UltimateTestCase;

// Function Pointer Types
typedef int (*SearchFunc)(const int*, int, int);
typedef UltimateResult (*UltSearchFunc)(const int*, int, int);

// Helper to run standard tests
int run_standard_tests(const char *name, SearchFunc func, TestCase *cases, int count) {
    int fails = 0;
    for (int i = 0; i < count; i++) {
        int res = func(cases[i].array, cases[i].n, cases[i].target);
        int ok = (res == cases[i].expected);
        // Special handling for "Any match" where expected might be an index range logic
        // But for these specific test cases, we construct arrays where exact match is expected
        // unless it's the "duplicates" test which we handle separately.
        
        if (!ok) {
            printf("  [FAIL] %s: t=%d (%s) -> got %d, expected %d\n", 
                   name, cases[i].target, cases[i].desc, res, cases[i].expected);
            fails++;
        }
    }
    return fails;
}

// Arrays for testing
int A_basic[] = {1, 3, 5, 7, 9, 11, 13, 15, 17, 19};
int A_dup[]   = {1, 2, 2, 2, 3, 3, 5, 5, 5, 5, 7, 9}; // 12 elements
int A_edge[]  = {3, 3, 3, 3, 3};
int A_single[] = {5};
int A_empty[] = {};

void test_basic() {
    printf("TEST: Basic Search\n");
    TestCase cases[] = {
        {A_basic, 10, 7, 3, "middle"},
        {A_basic, 10, 1, 0, "first"},
        {A_basic, 10, 19, 9, "last"},
        {A_basic, 10, 0, -1, "smaller"},
        {A_basic, 10, 20, -1, "larger"},
        {A_empty, 0, 5, -1, "empty"},
        {A_single, 1, 5, 0, "single found"},
        {A_single, 1, 3, -1, "single missing"}
    };
    int n_cases = 8;
    
    SearchFunc funcs[] = {bsearch1, bsearch2, bsearch3, bsearch4, bsearch5, 
                          bsearch_bsd, bsearch_gcc, bsearch_cplusplus};
    const char* names[] = {"bsearch1", "bsearch2", "bsearch3", "bsearch4", "bsearch5",
                           "bsearch_bsd", "bsearch_gcc", "bsearch_cplusplus"};
    
    int fails = 0;
    for(int i=0; i<8; i++) {
        fails += run_standard_tests(names[i], funcs[i], cases, n_cases);
    }
    printf("  %s\n", fails == 0 ? "PASS" : "FAIL");
}

void test_duplicates() {
    printf("TEST: Duplicates (Left/Right)\n");
    int fails = 0;
    
    // Leftmost (bsearch3, bsearch_cpp, bisect_left)
    // 2 at index 1, 5 at index 6
    if (bsearch3(A_dup, 12, 2) != 1) fails++;
    if (bsearch3(A_dup, 12, 5) != 6) fails++;
    if (bsearch_cplusplus(A_dup, 12, 2) != 1) fails++;
    
    // Rightmost (bsearch4, bsearch5)
    // 2 at index 3, 5 at index 9
    if (bsearch4(A_dup, 12, 2) != 3) fails++;
    if (bsearch4(A_dup, 12, 5) != 9) fails++;
    if (bsearch5(A_dup, 12, 2) != 3) fails++;
    
    // Edge (All Same)
    // Leftmost of 3s in {3,3,3,3,3} is 0
    if (bsearch3(A_edge, 5, 3) != 0) fails++;
    // Rightmost is 4
    if (bsearch4(A_edge, 5, 3) != 4) fails++;
    
    printf("  %s\n", fails == 0 ? "PASS" : "FAIL");
}

void test_ultimate() {
    printf("TEST: Ultimate Search\n");
    UltimateTestCase cases[] = {
        {A_basic, 10, 7, 3, 3, "unique mid"},
        {A_basic, 10, 1, 0, 0, "unique first"},
        {A_dup, 12, 2, 1, 3, "dup range 2"},
        {A_dup, 12, 5, 6, 9, "dup range 5"},
        {A_basic, 10, 0, -1, 0, "not found (0)"}, // insert at 0
        {A_basic, 10, 8, -1, 4, "not found (4)"}  // insert at 4
    };
    int n_cases = 6;
    
    UltSearchFunc funcs[] = {bsearch_ultimate, bsearch_ultimate_v2, bsearch_ultimate_v3};
    const char* names[] = {"UltV1", "UltV2", "UltV3"};
    
    int fails = 0;
    for(int i=0; i<3; i++) {
        for(int j=0; j<n_cases; j++) {
            UltimateResult r = funcs[i](cases[j].array, cases[j].n, cases[j].target);
            int ok = (r.left == cases[j].exp_left && r.right == cases[j].exp_right);
            if (!ok) {
                printf("  [FAIL] %s %s: got (%d, %d) want (%d, %d)\n", 
                       names[i], cases[j].desc, r.left, r.right, cases[j].exp_left, cases[j].exp_right);
                fails++;
            }
        }
    }
    printf("  %s\n", fails == 0 ? "PASS" : "FAIL");
}

void test_faulty() {
    printf("TEST: Faulty Implementations\n");
    int detected = 0;
    int A[] = {1, 3, 5, 7, 9};
    int n = 5;
    
    // bsearch1_faulty_v1: OOB
    if (bsearch1_faulty_v1(A, n, 10) == -3) detected++;
    else printf("  [MISSED] bsearch1_faulty_v1 OOB\n");
    
    // bsearch2_faulty_v1: Infinite loop
    if (bsearch2_faulty_v1(A, n, 2) == -2) detected++;
    else printf("  [MISSED] bsearch2_faulty_v1 infinite\n");
    
    // bsearch3_faulty_v1: OOB
    if (bsearch3_faulty_v1(A, n, 10) == -3) detected++;
    else printf("  [MISSED] bsearch3_faulty_v1 OOB\n");
    
    // bsearch5_faulty_v1: Infinite loop
    if (bsearch5_faulty_v1(A, n, 4) == -2) detected++;
    else printf("  [MISSED] bsearch5_faulty_v1 infinite\n");
    
    printf("  Bugs detected: %d/4\n", detected);
}

int main() {
    test_basic();
    test_duplicates();
    test_ultimate();
    test_faulty();
    return 0;
}
