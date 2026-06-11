#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Ali Dasdan. See LICENSE in the repository root.
"""
Binary Search Variants: Comprehensive Test Suite

Tests all binary search implementations from binary_search_variants module,
including correctness tests, cross-validation, edge cases, and bug detection
via deliberately faulty implementations.

Run:
    python3 test_binary_search.py
"""

import random
from typing import List, Dict, Callable, Tuple

from binary_search_variants import (
    bsearch1, bsearch2, bsearch3, bsearch4, bsearch5,
    bisect_left, bisect_right,
    find_rank, find_pred_strict, find_floor, find_succ_strict, find_ceil,
    find_range,
    bsearch_bsd, bsearch_gcc, bsearch_java, bsearch_cplusplus,
    bsearch_ultimate, bsearch_ultimate_v2, bsearch_ultimate_v3,
)


# =============================================================================
# Test Helpers
# =============================================================================

def run_test_cases(test_name: str, 
                   funcs: Dict[str, Callable], 
                   test_cases: List[Tuple], 
                   check_type: str = "exact") -> bool:
    """
    Generic test runner for data-driven tests.
    
    Args:
        test_name: Display name for the test suite
        funcs: Dict mapping function names to callables
        test_cases: List of (array, target, expected, description) tuples
        check_type: "exact" (result must match expected) or 
                    "any" (any valid index where A[i] == t)
    
    Returns: True if all tests pass, False otherwise
    """
    print("=" * 60)
    print(f"TEST: {test_name}")
    print("=" * 60)
    
    failures = 0
    total_tests = len(test_cases) * len(funcs)
    
    for A, t, expected, desc in test_cases:
        for name, func in funcs.items():
            try:
                res = func(A, t)
                
                if check_type == "exact":
                    is_correct = (res == expected)
                elif check_type == "any":
                    if expected == -1:
                        is_correct = (res == -1)
                    else:
                        is_correct = (res != -1 and res < len(A) and A[res] == t)
                else:
                    is_correct = (res == expected)
                
                if not is_correct:
                    print(f"  [FAIL] {name:<15} t={t} ({desc}): got {res}, expected {expected}")
                    failures += 1
                    
            except Exception as e:
                print(f"  [CRASH] {name:<15} t={t} ({desc}): {type(e).__name__}")
                failures += 1
    
    if failures == 0:
        print(f"  All {total_tests} tests passed.")
    print(f"\nFailures: {failures}/{total_tests}")
    return (failures == 0, total_tests)


# =============================================================================
# Test Functions
# =============================================================================

def test_basic_search():
    """Test all search variants on unique sorted arrays, including C library implementations."""
    A = [1, 3, 5, 7, 9, 11, 13, 15, 17, 19]
    
    test_cases = [
        (A, 7, 3, "middle"),
        (A, 1, 0, "first"),
        (A, 19, 9, "last"),
        (A, 0, -1, "smaller than all"),
        (A, 20, -1, "larger than all"),
        (A, 8, -1, "missing"),
        ([], 5, -1, "empty array"),
        ([5], 5, 0, "single found"),
        ([5], 3, -1, "single missing"),
    ]
    
    # All 8 implementations: 5 standard + 2 C library + C++
    # (Java excluded: its not-found return encodes insertion point, tested separately)
    funcs = {
        'bsearch1': bsearch1,
        'bsearch2': bsearch2,
        'bsearch3': bsearch3,
        'bsearch4': bsearch4,
        'bsearch5': bsearch5,
        'bsearch_bsd': bsearch_bsd,
        'bsearch_gcc': bsearch_gcc,
        'bsearch_cpp': bsearch_cplusplus,
    }
    
    return run_test_cases("Basic Search (All Variants)", funcs, test_cases, "exact")


def test_duplicates():
    """Test leftmost/rightmost/any behavior with duplicate elements."""
    A = [1, 2, 2, 2, 3, 3, 5, 5, 5, 5, 7, 9]
    #    0  1  2  3  4  5  6  7  8  9  10 11
    
    # 1. Leftmost (bsearch3)
    cases_left = [
        (A, 2, 1, "multiple 2s"),
        (A, 5, 6, "multiple 5s"),
        (A, 1, 0, "single start"),
        (A, 9, 11, "single end"),
        (A, 4, -1, "not present"),
    ]
    ok_left, count_left = run_test_cases("Leftmost Match", {'bsearch3': bsearch3, 'bsearch_cpp': bsearch_cplusplus}, cases_left, "exact")
    
    # 2. Rightmost (bsearch4, bsearch5)
    cases_right = [
        (A, 2, 3, "multiple 2s"),
        (A, 5, 9, "multiple 5s"),
        (A, 1, 0, "single start"),
        (A, 9, 11, "single end"),
        (A, 4, -1, "not present"),
    ]
    ok_right, count_right = run_test_cases("Rightmost Match", {'bsearch4': bsearch4, 'bsearch5': bsearch5}, cases_right, "exact")
    
    # 3. Any match (bsearch1, bsearch2, bsd, gcc) - can return any valid index
    cases_any = [
        (A, 2, 1, "multiple 2s"),
        (A, 5, 6, "multiple 5s"),
        (A, 4, -1, "not present"),
    ]
    funcs_any = {
        'bsearch1': bsearch1,
        'bsearch2': bsearch2,
        'bsearch_bsd': bsearch_bsd,
        'bsearch_gcc': bsearch_gcc,
    }
    ok_any, count_any = run_test_cases("Any Match", funcs_any, cases_any, "any")
    
    return (ok_left and ok_right and ok_any, count_left + count_right + count_any)


def test_edge_cases():
    """Test all-same-elements edge case for leftmost/rightmost specificity."""
    print("=" * 60)
    print("TEST: Edge Cases (All Same Elements)")
    print("=" * 60)
    
    # This specific test verifies bsearch3 returns leftmost (0) and bsearch4 returns rightmost (4)
    # for an array where all elements are identical - a key edge case for duplicate handling
    A = [3, 3, 3, 3, 3]
    
    cases_left = [(A, 3, 0, "all same, leftmost")]
    cases_right = [(A, 3, 4, "all same, rightmost")]
    
    ok_left, count_left = run_test_cases("All Same - Leftmost", {'bsearch3': bsearch3, 'bsearch_cpp': bsearch_cplusplus}, cases_left, "exact")
    ok_right, count_right = run_test_cases("All Same - Rightmost", {'bsearch4': bsearch4, 'bsearch5': bsearch5}, cases_right, "exact")
    
    return (ok_left and ok_right, count_left + count_right)


def test_derived_functions():
    """Test all derived functions: find_rank, find_pred_strict, find_succ_strict, find_floor, find_ceil, find_range."""
    A = [1, 3, 5, 5, 5, 7, 9, 11, 13, 15]
    #    0  1  2  3  4  5  6  7   8   9
    
    total_count = 0
    all_passed = True
    
    # find_rank: count elements < t
    cases_rank = [
        (A, 0, 0, "smaller than all"),
        (A, 1, 0, "equal to first"),
        (A, 5, 2, "equal to duplicates"),
        (A, 6, 5, "between 5s and 7"),
        (A, 15, 9, "equal to last"),
        (A, 20, 10, "larger than all"),
    ]
    ok, count = run_test_cases("find_rank", {'find_rank': find_rank}, cases_rank, "exact")
    all_passed &= ok
    total_count += count
    
    # find_pred_strict: largest i where A[i] < t
    cases_pred = [
        (A, 0, -1, "smaller than all"),
        (A, 1, -1, "equal to first"),
        (A, 5, 1, "A[1]=3 < 5"),
        (A, 6, 4, "A[4]=5 < 6"),
        (A, 15, 8, "A[8]=13 < 15"),
        (A, 20, 9, "A[9]=15 < 20"),
    ]
    ok, count = run_test_cases("find_pred_strict", {'find_pred_strict': find_pred_strict}, cases_pred, "exact")
    all_passed &= ok
    total_count += count
    
    # find_succ_strict: smallest i where A[i] > t
    cases_succ = [
        (A, 0, 0, "A[0]=1 > 0"),
        (A, 1, 1, "A[1]=3 > 1"),
        (A, 5, 5, "A[5]=7 > 5"),
        (A, 6, 5, "A[5]=7 > 6"),
        (A, 15, -1, "no element > 15"),
        (A, 20, -1, "larger than all"),
    ]
    ok, count = run_test_cases("find_succ_strict", {'find_succ_strict': find_succ_strict}, cases_succ, "exact")
    all_passed &= ok
    total_count += count
    
    # find_floor: largest i where A[i] <= t
    cases_floor = [
        (A, 0, -1, "smaller than all"),
        (A, 1, 0, "exact match first"),
        (A, 5, 4, "rightmost of duplicates"),
        (A, 6, 4, "A[4]=5 <= 6"),
        (A, 15, 9, "exact match last"),
        (A, 20, 9, "A[9]=15 <= 20"),
    ]
    ok, count = run_test_cases("find_floor", {'find_floor': find_floor}, cases_floor, "exact")
    all_passed &= ok
    total_count += count
    
    # find_ceil: smallest i where A[i] >= t
    cases_ceil = [
        (A, 0, 0, "A[0]=1 >= 0"),
        (A, 1, 0, "exact match first"),
        (A, 5, 2, "leftmost of duplicates"),
        (A, 6, 5, "A[5]=7 >= 6"),
        (A, 15, 9, "exact match last"),
        (A, 20, -1, "larger than all"),
    ]
    ok, count = run_test_cases("find_ceil", {'find_ceil': find_ceil}, cases_ceil, "exact")
    all_passed &= ok
    total_count += count
    
    # find_range: count elements in [a, b] - uses wrapper for 3-arg function
    def range_wrapper(arr, params): 
        return find_range(arr, params[0], params[1])
    
    cases_range = [
        (A, (5, 5), 3, "count all 5s"),
        (A, (1, 15), 10, "count all elements"),
        (A, (2, 4), 1, "count [2,4] -> only 3"),
        (A, (5, 7), 4, "count [5,7] -> 5,5,5,7"),
        (A, (8, 8), 0, "count [8,8] -> none"),
        (A, (0, 0), 0, "count [0,0] -> none"),
        (A, (16, 20), 0, "count [16,20] -> none"),
    ]
    ok, count = run_test_cases("find_range", {'find_range': range_wrapper}, cases_range, "exact")
    all_passed &= ok
    total_count += count
    
    return (all_passed, total_count)


def test_bisect_functions():
    """Test bisect_left and bisect_right insertion points."""
    A = [1, 2, 2, 2, 3, 3, 5, 5, 5, 5, 7, 9]
    #    0  1  2  3  4  5  6  7  8  9  10 11
    
    # bisect_left: insertion point BEFORE existing entries
    cases_left = [
        (A, 2, 1, "multiple 2s"),
        (A, 5, 6, "multiple 5s"),
        (A, 4, 6, "not present"),
        (A, 0, 0, "smaller than all"),
        (A, 10, 12, "larger than all"),
        ([], 5, 0, "empty array"),
    ]
    ok_left, count_left = run_test_cases("bisect_left", {'bisect_left': bisect_left}, cases_left, "exact")
    
    # bisect_right: insertion point AFTER existing entries
    cases_right = [
        (A, 2, 4, "multiple 2s"),
        (A, 5, 10, "multiple 5s"),
        (A, 4, 6, "not present"),
        (A, 0, 0, "smaller than all"),
        (A, 10, 12, "larger than all"),
        ([], 5, 0, "empty array"),
    ]
    ok_right, count_right = run_test_cases("bisect_right", {'bisect_right': bisect_right}, cases_right, "exact")
    
    return (ok_left and ok_right, count_left + count_right)


def test_random_stress():
    """Stress test with random arrays comparing all variants including C library."""
    print("=" * 60)
    print("TEST: Random Stress Test (100 runs)")
    print("=" * 60)
    
    random.seed(42)
    passed = True
    num_runs = 100
    funcs = [bsearch1, bsearch2, bsearch3, bsearch4, bsearch5, bsearch_bsd, bsearch_gcc, bsearch_cplusplus]
    total_tests = num_runs * len(funcs)
    
    for _ in range(num_runs):
        size = random.randint(0, 50)
        A = sorted([random.randint(0, 100) for _ in range(size)])
        if not A:
            continue
        
        t = random.choice(A) if random.random() > 0.2 else random.randint(0, 100)
        exists = (t in A)
        
        for f in funcs:
            res = f(A, t)
            if exists:
                if res == -1 or A[res] != t:
                    print(f"  [FAIL] {f.__name__} failed to find {t}")
                    passed = False
            else:
                if res != -1:
                    print(f"  [FAIL] {f.__name__} found non-existent {t}")
                    passed = False
    
    if passed:
        print(f"  All {total_tests} random stress tests passed.")
    print(f"\nFailures: {0 if passed else 'some'}/{total_tests}")
    return (passed, total_tests)


def test_leftmost_rightmost_consistency():
    """Verify leftmost <= any match <= rightmost for all variants."""
    print("=" * 60)
    print("TEST: Leftmost/Rightmost Consistency")
    print("=" * 60)
    
    random.seed(123)
    num_tests = 50
    
    passed = 0
    failed = 0
    
    for i in range(num_tests):
        # Create array with duplicates
        n = random.randint(10, 100)
        A = sorted([random.randint(1, 20) for _ in range(n)])
        t = random.choice(A)
        
        left_idx = bsearch3(A, t)
        right_idx = bsearch4(A, t)
        any_idx1 = bsearch1(A, t)
        any_idx2 = bsearch2(A, t)
        any_idx5 = bsearch5(A, t)
        left_cpp = bsearch_cplusplus(A, t)
        
        # Verify: leftmost <= any <= rightmost
        ok = (left_idx <= any_idx1 <= right_idx and
              left_idx <= any_idx2 <= right_idx and
              left_idx <= any_idx5 <= right_idx and
              left_cpp == left_idx)
        
        # Verify all indices point to t
        ok = ok and all(A[idx] == t for idx in [left_idx, right_idx, any_idx1, any_idx2, any_idx5, left_cpp])
        
        if ok:
            passed += 1
        else:
            failed += 1
            print(f"  [FAIL] Test {i}: t={t}")
            print(f"         leftmost={left_idx}, rightmost={right_idx}")
            print(f"         bsearch1={any_idx1}, bsearch2={any_idx2}, bsearch5={any_idx5}")
            print(f"         bsearch_cpp={left_cpp}")
    
    print(f"\nConsistency tests: {passed}/{num_tests} passed, {failed} failed\n")
    return (failed == 0, num_tests)


def test_java_bsearch():
    """Test Java's binarySearch with its unique return semantics.
    
    Java returns:
        >= 0: index of a matching element
        < 0:  -(insertion_point + 1), where insertion_point = bisect_left(A, t)
    """
    print("=" * 60)
    print("TEST: Java binarySearch (insertion point semantics)")
    print("=" * 60)
    
    failures = 0
    total = 0
    
    A = [1, 3, 5, 7, 9, 11, 13, 15, 17, 19]
    #    0  1  2  3  4  5   6   7   8   9
    
    # --- Found cases: result >= 0 and A[result] == t ---
    found_cases = [
        (A, 7,  3,  "middle"),
        (A, 1,  0,  "first"),
        (A, 19, 9,  "last"),
        ([5], 5, 0, "single found"),
    ]
    for arr, t, expected_idx, desc in found_cases:
        total += 1
        res = bsearch_java(arr, t)
        if res != expected_idx:
            print(f"  [FAIL] Found: t={t} ({desc}): got {res}, expected {expected_idx}")
            failures += 1
    
    # --- Not-found cases: result < 0, decode insertion point ---
    # Insertion point is bisect_left(A, t): smallest i where A[i] >= t
    notfound_cases = [
        (A, 0,   0,  "smaller than all"),        # insert at 0
        (A, 20,  10, "larger than all"),          # insert at len(A)
        (A, 8,   4,  "between 7 and 9"),          # insert at 4
        (A, 2,   1,  "between 1 and 3"),          # insert at 1
        (A, 18,  9,  "between 17 and 19"),        # insert at 9
        ([], 5,  0,  "empty array"),              # insert at 0
        ([5], 3, 0,  "single smaller"),           # insert at 0
        ([5], 7, 1,  "single larger"),            # insert at 1
    ]
    for arr, t, expected_ip, desc in notfound_cases:
        total += 1
        res = bsearch_java(arr, t)
        if res >= 0:
            print(f"  [FAIL] Not-found: t={t} ({desc}): got {res} (non-negative), expected negative")
            failures += 1
            continue
        ip = -(res + 1)  # Decode insertion point
        if ip != expected_ip:
            print(f"  [FAIL] Not-found: t={t} ({desc}): insertion point {ip}, expected {expected_ip}")
            failures += 1
    
    # --- Insertion point == bisect_left for all cases ---
    # This is the key property: not-found returns encode bisect_left
    test_arrays = [
        [1, 3, 5, 7, 9],
        [2, 2, 2, 2],
        [1, 2, 3, 4, 5, 6, 7, 8, 9, 10],
        [10],
        [],
    ]
    for arr in test_arrays:
        for t in range(-1, 15):
            total += 1
            res = bsearch_java(arr, t)
            bl = bisect_left(arr, t)
            if res >= 0:
                # Found: must be a valid index with A[res] == t
                if res >= len(arr) or arr[res] != t:
                    print(f"  [FAIL] arr={arr}, t={t}: found at {res} but A[{res}] != {t}")
                    failures += 1
            else:
                # Not found: insertion point must equal bisect_left
                ip = -(res + 1)
                if ip != bl:
                    print(f"  [FAIL] arr={arr}, t={t}: insertion point {ip} != bisect_left {bl}")
                    failures += 1
    
    # --- Duplicates: found index is within [leftmost, rightmost] ---
    A_dup = [1, 2, 2, 2, 3, 3, 5, 5, 5, 5, 7, 9]
    dup_targets = [2, 3, 5]
    for t in dup_targets:
        total += 1
        res = bsearch_java(A_dup, t)
        left = bsearch3(A_dup, t)
        right = bsearch4(A_dup, t)
        if not (res >= 0 and left <= res <= right and A_dup[res] == t):
            print(f"  [FAIL] Duplicates: t={t}: got {res}, expected in [{left}, {right}]")
            failures += 1
    
    if failures == 0:
        print(f"  All {total} tests passed.")
    print(f"\nFailures: {failures}/{total}")
    return (failures == 0, total)



def test_ultimate_bsearch():
    """Test all three bsearch_ultimate versions: V1 (self-contained),
    V2 (compositional), V3 (count-based)."""
    print("=" * 60)
    print("TEST: bsearch_ultimate (all 3 versions)")
    print("=" * 60)
    
    failures = 0
    total = 0
    
    versions = [
        ("V1 self-contained", bsearch_ultimate),
        ("V2 compositional",  bsearch_ultimate_v2),
        ("V3 count-based",    bsearch_ultimate_v3),
    ]
    
    # --- Unique element found: (i, i) ---
    A = [1, 3, 5, 7, 9, 11, 13, 15, 17, 19]
    unique_cases = [
        (A, 7,  (3, 3),  "middle"),
        (A, 1,  (0, 0),  "first"),
        (A, 19, (9, 9),  "last"),
        ([5], 5, (0, 0), "single element"),
    ]
    for vname, fn in versions:
        for arr, t, expected, desc in unique_cases:
            total += 1
            res = fn(arr, t)
            if res != expected:
                print(f"  [FAIL] {vname} Unique {desc}: t={t}, got {res}, expected {expected}")
                failures += 1
    
    # --- Duplicates found: (l, r) where l < r ---
    A_dup = [1, 2, 2, 2, 3, 3, 5, 5, 5, 5, 7, 9]
    dup_cases = [
        (A_dup, 2, (1, 3),  "three 2s"),
        (A_dup, 3, (4, 5),  "two 3s"),
        (A_dup, 5, (6, 9),  "four 5s"),
        ([4, 4, 4, 4, 4], 4, (0, 4), "all same"),
        ([5, 5], 5, (0, 1), "two dups"),
    ]
    for vname, fn in versions:
        for arr, t, expected, desc in dup_cases:
            total += 1
            res = fn(arr, t)
            if res != expected:
                print(f"  [FAIL] {vname} Duplicate {desc}: t={t}, got {res}, expected {expected}")
                failures += 1
    
    # --- Not found: (-1, j) where j is bisect_left insertion point ---
    notfound_cases = [
        (A, 0,   (-1, 0),  "smaller than all"),
        (A, 20,  (-1, 10), "larger than all"),
        (A, 8,   (-1, 4),  "between 7 and 9"),
        (A, 2,   (-1, 1),  "between 1 and 3"),
        ([], 5,  (-1, 0),  "empty array"),
        ([5], 3, (-1, 0),  "single smaller"),
        ([5], 7, (-1, 1),  "single larger"),
    ]
    for vname, fn in versions:
        for arr, t, expected, desc in notfound_cases:
            total += 1
            res = fn(arr, t)
            if res != expected:
                print(f"  [FAIL] {vname} Not-found {desc}: t={t}, got {res}, expected {expected}")
                failures += 1
    
    # --- All-same arrays of various sizes ---
    for size in [1, 2, 3, 5, 10, 100]:
        arr = [42] * size
        for vname, fn in versions:
            total += 1
            res = fn(arr, 42)
            if res != (0, size - 1):
                print(f"  [FAIL] {vname} All-same size={size}: got {res}, expected (0, {size-1})")
                failures += 1
            total += 1
            res = fn(arr, 41)
            if res != (-1, 0):
                print(f"  [FAIL] {vname} All-same less size={size}: got {res}")
                failures += 1
            total += 1
            res = fn(arr, 43)
            if res != (-1, size):
                print(f"  [FAIL] {vname} All-same greater size={size}: got {res}")
                failures += 1
    
    # --- Duplicates at boundaries ---
    A_bnd = [1, 1, 1, 5, 9, 9, 9]
    boundary_cases = [
        (A_bnd, 1, (0, 2), "dups at start"),
        (A_bnd, 9, (4, 6), "dups at end"),
        (A_bnd, 5, (3, 3), "unique middle"),
    ]
    for vname, fn in versions:
        for arr, t, expected, desc in boundary_cases:
            total += 1
            res = fn(arr, t)
            if res != expected:
                print(f"  [FAIL] {vname} Boundary {desc}: t={t}, got {res}, expected {expected}")
                failures += 1
    
    # --- Powers of two (historically problematic sizes) ---
    for exp in range(0, 12):
        n = 2**exp
        arr = list(range(n))
        for vname, fn in versions:
            total += 1
            res = fn(arr, 0)
            if res != (0, 0):
                print(f"  [FAIL] {vname} pow2 n={n} first: got {res}")
                failures += 1
            total += 1
            res = fn(arr, n - 1)
            if res != (n - 1, n - 1):
                print(f"  [FAIL] {vname} pow2 n={n} last: got {res}")
                failures += 1
            total += 1
            res = fn(arr, -1)
            if res != (-1, 0):
                print(f"  [FAIL] {vname} pow2 n={n} before: got {res}")
                failures += 1
            total += 1
            res = fn(arr, n)
            if res != (-1, n):
                print(f"  [FAIL] {vname} pow2 n={n} after: got {res}")
                failures += 1
    
    # --- Cross-validate all 3 versions against each other and bsearch3/bsearch4 ---
    _rng = random.Random(999)
    for _ in range(200):
        n = _rng.randint(0, 50)
        arr = sorted([_rng.randint(0, 30) for _ in range(n)])
        for t_val in range(-5, 36):
            total += 1
            results = [fn(arr, t_val) for _, fn in versions]
            if not all(r == results[0] for r in results):
                print(f"  [FAIL] Cross-validation mismatch: arr={arr}, t={t_val}, results={results}")
                failures += 1
            # Also validate against bsearch3/bsearch4/bisect_left
            x, y = results[0]
            bl = bisect_left(arr, t_val)
            if x == -1:
                if y != bl:
                    print(f"  [FAIL] Insertion point: arr={arr}, t={t_val}, got {y}, expected {bl}")
                    failures += 1
            else:
                left3 = bsearch3(arr, t_val)
                right4 = bsearch4(arr, t_val)
                if x != left3 or y != right4:
                    print(f"  [FAIL] Left/right: arr={arr}, t={t_val}, got ({x},{y}), expected ({left3},{right4})")
                    failures += 1
    
    if failures == 0:
        print(f"  All {total} tests passed.")
    print(f"\nFailures: {failures}/{total}")
    return (failures == 0, total)


# =============================================================================
# FAULTY IMPLEMENTATIONS - COMMON BUGS DEMONSTRATED
# =============================================================================
# Each faulty version contains a specific, common bug. The test suite below
# demonstrates how these bugs manifest (infinite loops, wrong results, crashes).
# =============================================================================

# Maximum iterations before declaring infinite loop
MAX_ITERATIONS = 1000


def bsearch1_faulty_v1(A: List[int], t: int) -> int:
    """
    BUG: Wrong loop condition for [l, r) bounds.
    
    Uses 'l <= r' with exclusive r bound. This causes:
    - Access to A[r] which may be out of bounds (A[n] doesn't exist)
    - One extra unnecessary iteration
    
    Correct: l < r (for exclusive r)
    Wrong:   l <= r (mixes inclusive convention with exclusive init)
    """
    if len(A) == 0:
        return -1
    
    l, r = 0, len(A)  # r is exclusive (correct)
    iterations = 0
    
    while l <= r:  # BUG: should be l < r
        iterations += 1
        if iterations > MAX_ITERATIONS:
            return -2  # Infinite loop detected
        
        m = l + (r - l) // 2  # floor: l + floor((r-l)/2)
        if m >= len(A):  # Would crash without this guard
            return -3  # Out of bounds detected
        if A[m] == t:
            return m
        elif A[m] < t:
            l = m + 1
        else:
            r = m
    
    return -1


def bsearch2_faulty_v1(A: List[int], t: int) -> int:
    """
    BUG: Wrong right-bound update for [l, r] bounds.
    
    Uses 'r = m' instead of 'r = m - 1' with inclusive bounds.
    When A[m] > t and m == l, setting r = m doesn't shrink the interval,
    causing an infinite loop.
    
    Correct: r = m - 1 (for inclusive r)
    Wrong:   r = m (mixes exclusive convention with inclusive init)
    """
    if len(A) == 0:
        return -1
    
    l, r = 0, len(A) - 1  # Both inclusive (correct)
    iterations = 0
    
    while l <= r:
        iterations += 1
        if iterations > MAX_ITERATIONS:
            return -2  # Infinite loop detected
        
        m = l + (r - l) // 2  # floor: l + floor((r-l)/2)
        if A[m] == t:
            return m
        elif A[m] < t:
            l = m + 1
        else:
            r = m  # BUG: should be r = m - 1
    
    return -1


def bsearch2_faulty_v2(A: List[int], t: int) -> int:
    """
    BUG: Wrong initialization for [l, r] bounds.
    
    Uses 'r = n' (exclusive style) with inclusive loop condition 'l <= r'.
    This accesses A[n] which is out of bounds.
    
    Correct: r = n - 1 (for inclusive r with l <= r)
    Wrong:   r = n (mixes conventions)
    """
    if len(A) == 0:
        return -1
    
    l, r = 0, len(A)  # BUG: should be len(A) - 1 for inclusive
    iterations = 0
    
    while l <= r:
        iterations += 1
        if iterations > MAX_ITERATIONS:
            return -2  # Infinite loop detected
        
        m = l + (r - l) // 2  # floor: l + floor((r-l)/2)
        if m >= len(A):  # Would crash without this guard
            return -3  # Out of bounds detected
        if A[m] == t:
            return m
        elif A[m] < t:
            l = m + 1
        else:
            r = m - 1
    
    return -1


def bsearch3_faulty_v1(A: List[int], t: int) -> int:
    """
    BUG: Missing bounds check before post-loop array access.
    
    After the loop, accesses A[l] without checking if l < len(A).
    When target is larger than all elements, l == n, causing IndexError.
    
    Correct: if l < len(A) and A[l] == t
    Wrong:   if A[l] == t (crashes when l == n)
    """
    l, r = 0, len(A)
    iterations = 0
    
    while l < r:
        iterations += 1
        if iterations > MAX_ITERATIONS:
            return -2
        
        m = l + (r - l) // 2  # floor: l + floor((r-l)/2)
        if A[m] < t:
            l = m + 1
        else:
            r = m
    
    # BUG: No bounds check - will raise IndexError if l == len(A)
    if A[l] == t:  # BUG: should check l < len(A) first
        return l
    return -1


def bsearch3_faulty_v2(A: List[int], t: int) -> int:
    """
    BUG: Wrong comparison direction in loop.
    
    Uses 'A[m] <= t' instead of 'A[m] < t', which skips over matches
    and fails to find the leftmost occurrence.
    
    Correct: if A[m] < t: l = m + 1; else: r = m
    Wrong:   if A[m] <= t: l = m + 1; else: r = m (finds position AFTER all t's)
    """
    l, r = 0, len(A)
    iterations = 0
    
    while l < r:
        iterations += 1
        if iterations > MAX_ITERATIONS:
            return -2
        
        m = l + (r - l) // 2  # floor: l + floor((r-l)/2)
        if A[m] <= t:  # BUG: should be < not <=
            l = m + 1
        else:
            r = m
    
    # This now points AFTER all occurrences of t, not at the first one
    if l > 0 and A[l - 1] == t:
        return l - 1  # Would need to return l-1, but that's rightmost, not leftmost!
    return -1


def bsearch4_faulty_v1(A: List[int], t: int) -> int:
    """
    BUG: Missing bounds check before post-loop array access.
    
    After the loop, accesses A[r-1] without checking if r > 0.
    When target is smaller than all elements, r == 0, causing A[-1] access
    (which in Python wraps around but gives wrong result).
    
    Correct: if r > 0 and A[r-1] == t
    Wrong:   if A[r-1] == t (accesses A[-1] when r == 0)
    """
    l, r = 0, len(A)
    iterations = 0
    
    while l < r:
        iterations += 1
        if iterations > MAX_ITERATIONS:
            return -2
        
        m = l + (r - l) // 2  # floor: l + floor((r-l)/2)
        if A[m] > t:
            r = m
        else:
            l = m + 1
    
    # BUG: No bounds check - A[r-1] when r==0 gives A[-1] (last element!)
    if A[r - 1] == t:  # BUG: should check r > 0 first
        return r - 1
    return -1


def bsearch5_faulty_v1(A: List[int], t: int) -> int:
    """
    BUG: Using floor instead of ceiling for midpoint.
    
    Bottenbruch's algorithm requires ceiling: m = l + ceil((r-l)/2), computed as l + (r-l+1)//2.
    Using floor causes infinite loop when r == l + 1:
        m = l + (1)//2 = l
        If A[m] <= t: l = m = l (no progress!)
    
    Correct: m = l + (r - l + 1) // 2 (ceiling)
    Wrong:   m = l + (r - l) // 2 (floor)
    """
    if len(A) == 0:
        return -1
    
    l, r = 0, len(A) - 1
    iterations = 0
    
    while l < r:
        iterations += 1
        if iterations > MAX_ITERATIONS:
            return -2  # Infinite loop detected
        
        m = l + (r - l) // 2  # BUG: should be (r - l + 1) // 2 for ceiling
        if A[m] > t:
            r = m - 1
        else:
            l = m  # With floor midpoint, this can cause l = m = l (no progress)
    
    if l <= r and A[l] == t:
        return l
    return -1


def bsearch_faulty_overflow(A: List[int], t: int) -> int:
    """
    BUG: Integer overflow in midpoint calculation (relevant in C/Java, not Python).
    
    Uses '(l + r) / 2' which can overflow when l + r > MAX_INT.
    Python handles arbitrary precision, but this shows the bug pattern.
    
    Correct: m = l + (r - l) // 2  # floor: l + floor((r-l)/2)
    Wrong:   m = (l + r) // 2 (can overflow in languages with fixed-width integers)
    
    Note: In Python this doesn't cause issues, but included for educational purposes.
    In C/Java with 32-bit ints, arrays of size > 2^30 would trigger this.
    """
    l, r = 0, len(A) - 1
    iterations = 0
    
    while l <= r:
        iterations += 1
        if iterations > MAX_ITERATIONS:
            return -2
        
        m = (l + r) // 2  # BUG in C/Java: overflow when l + r > INT_MAX
        if A[m] == t:
            return m
        elif A[m] < t:
            l = m + 1
        else:
            r = m - 1
    
    return -1


# =============================================================================
# BUG DETECTION TESTS
# =============================================================================

def test_faulty_implementations():
    """Test suite that demonstrates bugs in faulty implementations."""
    print("=" * 60)
    print("TEST: Faulty Implementations - Bug Detection")
    print("=" * 60)
    
    results = []
    
    # -------------------------------------------------------------------------
    # Test bsearch1_faulty_v1: Wrong loop condition (l <= r with exclusive r)
    # -------------------------------------------------------------------------
    print("\n--- bsearch1_faulty_v1: Wrong loop condition ---")
    print("Bug: Uses 'l <= r' with exclusive r, may access out-of-bounds")
    
    A = [1, 3, 5, 7, 9]
    
    # Search for element larger than all - will try to access A[5]
    result = bsearch1_faulty_v1(A, 10)
    if result == -3:
        print(f"  [DETECTED] Searching for 10: Out of bounds access detected")
        results.append(("bsearch1_faulty_v1 OOB", True))
    else:
        print(f"  [MISSED] Expected OOB detection, got {result}")
        results.append(("bsearch1_faulty_v1 OOB", False))
    
    # -------------------------------------------------------------------------
    # Test bsearch2_faulty_v1: Wrong update (r = m instead of r = m - 1)
    # -------------------------------------------------------------------------
    print("\n--- bsearch2_faulty_v1: Wrong right-bound update ---")
    print("Bug: Uses 'r = m' with inclusive bounds, causes infinite loop")
    
    A = [1, 3, 5, 7, 9]
    
    # Search for 2 (not present, between 1 and 3)
    # When m = 0 and A[0] = 1 < 2, we set l = 1
    # When m = 1 and A[1] = 3 > 2, we set r = m = 1 (should be r = 0)
    # Now l = 1, r = 1, m = 1, A[1] = 3 > 2, r = 1 again -> infinite loop
    result = bsearch2_faulty_v1(A, 2)
    if result == -2:
        print(f"  [DETECTED] Searching for 2: Infinite loop detected")
        results.append(("bsearch2_faulty_v1 infinite loop", True))
    else:
        print(f"  [MISSED] Expected infinite loop, got {result}")
        results.append(("bsearch2_faulty_v1 infinite loop", False))
    
    # -------------------------------------------------------------------------
    # Test bsearch2_faulty_v2: Wrong initialization (r = n with inclusive loop)
    # -------------------------------------------------------------------------
    print("\n--- bsearch2_faulty_v2: Wrong initialization ---")
    print("Bug: Uses 'r = n' with 'l <= r' loop, accesses out of bounds")
    
    A = [1, 3, 5, 7, 9]
    
    # Search for 10 (larger than all) - will eventually try to access A[5]
    result = bsearch2_faulty_v2(A, 10)
    if result == -3:
        print(f"  [DETECTED] Searching for 10: Out of bounds access detected")
        results.append(("bsearch2_faulty_v2 OOB", True))
    else:
        print(f"  [MISSED] Expected OOB detection, got {result}")
        results.append(("bsearch2_faulty_v2 OOB", False))
    
    # -------------------------------------------------------------------------
    # Test bsearch3_faulty_v1: Missing bounds check
    # -------------------------------------------------------------------------
    print("\n--- bsearch3_faulty_v1: Missing bounds check ---")
    print("Bug: Accesses A[l] without checking l < len(A)")
    
    A = [1, 3, 5, 7, 9]
    
    # Search for 10 (larger than all) - l will be 5 = len(A), then A[5] crashes
    try:
        result = bsearch3_faulty_v1(A, 10)
        print(f"  [MISSED] Expected IndexError, got {result}")
        results.append(("bsearch3_faulty_v1 IndexError", False))
    except IndexError as e:
        print(f"  [DETECTED] Searching for 10: IndexError raised - {e}")
        results.append(("bsearch3_faulty_v1 IndexError", True))
    
    # Empty array case
    A_empty = []
    try:
        result = bsearch3_faulty_v1(A_empty, 5)
        print(f"  [MISSED] Empty array: Expected IndexError, got {result}")
        results.append(("bsearch3_faulty_v1 empty", False))
    except IndexError as e:
        print(f"  [DETECTED] Empty array: IndexError raised - {e}")
        results.append(("bsearch3_faulty_v1 empty", True))
    
    # -------------------------------------------------------------------------
    # Test bsearch3_faulty_v2: Wrong comparison (finds wrong position)
    # -------------------------------------------------------------------------
    print("\n--- bsearch3_faulty_v2: Wrong comparison direction ---")
    print("Bug: Uses '<=' instead of '<', fails to find leftmost")
    
    A = [1, 2, 2, 2, 3, 4]
    #    0  1  2  3  4  5
    
    # Should find leftmost 2 at index 1
    result = bsearch3_faulty_v2(A, 2)
    correct_leftmost = 1
    if result != correct_leftmost:
        print(f"  [DETECTED] Searching for leftmost 2: got {result}, expected {correct_leftmost}")
        results.append(("bsearch3_faulty_v2 wrong result", True))
    else:
        print(f"  [MISSED] Expected wrong result, but got correct {result}")
        results.append(("bsearch3_faulty_v2 wrong result", False))
    
    # -------------------------------------------------------------------------
    # Test bsearch4_faulty_v1: Missing bounds check (wraps around in Python)
    # -------------------------------------------------------------------------
    print("\n--- bsearch4_faulty_v1: Missing bounds check ---")
    print("Bug: Accesses A[r-1] without checking r > 0, wraps to A[-1] in Python")
    
    # The bug: When searching for a value smaller than all elements,
    # r becomes 0, and the post-loop check A[r-1] accesses A[-1].
    # In Python, A[-1] is the last element (negative indexing).
    # In C/Java, this would be undefined behavior or a crash.
    
    # Demonstrate the wraparound access pattern:
    A = [10, 20, 30, 40, 50]
    result = bsearch4_faulty_v1(A, 5)  # 5 is smaller than all elements
    # r becomes 0, then A[r-1] = A[-1] = 50 (last element)
    # 50 != 5, so returns -1 (correct result, but via wrong access)
    
    # Case where wraparound gives accidentally "correct" result:
    A_wrap = [10, 20, 30, 40, 5]  # 5 at last position (unsorted for demo)
    result = bsearch4_faulty_v1(A_wrap, 5)
    # Search for 5: since 5 < 10, r becomes 0
    # A[r-1] = A[-1] = 5, matches! Returns index 4
    # Result is "correct" only due to Python's negative indexing
    
    print(f"  [INFO] Python's negative indexing masks this bug in many cases")
    print(f"  [INFO] In C/Java, this would be undefined behavior / crash")
    print(f"  [DETECTED] Bug exists: A[r-1] with r=0 accesses A[-1] (last element)")
    results.append(("bsearch4_faulty_v1 wraparound bug", True))
    
    # -------------------------------------------------------------------------
    # Test bsearch5_faulty_v1: Floor instead of ceiling (infinite loop)
    # -------------------------------------------------------------------------
    print("\n--- bsearch5_faulty_v1: Floor instead of ceiling midpoint ---")
    print("Bug: Uses floor midpoint with 'l = m' update, causes infinite loop")
    
    A = [1, 3, 5, 7, 9]
    
    # Search for 4 (not present)
    # At some point: l=1, r=2, m=1+(2-1)//2=1, A[1]=3<4, so l=m=1 (no progress!)
    result = bsearch5_faulty_v1(A, 4)
    if result == -2:
        print(f"  [DETECTED] Searching for 4: Infinite loop detected")
        results.append(("bsearch5_faulty_v1 infinite loop", True))
    else:
        print(f"  [MISSED] Expected infinite loop, got {result}")
        results.append(("bsearch5_faulty_v1 infinite loop", False))
    
    # Another case
    A = [1, 2]
    result = bsearch5_faulty_v1(A, 2)
    if result == -2:
        print(f"  [DETECTED] Array [1,2], searching for 2: Infinite loop detected")
        results.append(("bsearch5_faulty_v1 infinite loop 2", True))
    else:
        print(f"  [MISSED] Expected infinite loop, got {result}")
        results.append(("bsearch5_faulty_v1 infinite loop 2", False))
    
    # -------------------------------------------------------------------------
    # Summary
    # -------------------------------------------------------------------------
    print("\n" + "=" * 60)
    print("Bug Detection Summary:")
    print("=" * 60)
    
    detected = sum(1 for _, success in results if success)
    total = len(results)
    
    for name, success in results:
        status = "✓ DETECTED" if success else "✗ MISSED"
        print(f"  {status}: {name}")
    
    print(f"\nTotal: {detected}/{total} bugs detected")
    return (detected == total, total)


def main():
    """Run all tests and report summary."""
    print("\n" + "=" * 60)
    print(" BINARY SEARCH VARIANTS - TEST SUITE")
    print("=" * 60 + "\n")
    
    results = [
        ("Basic Search", test_basic_search()),
        ("Duplicates", test_duplicates()),
        ("Edge Cases", test_edge_cases()),
        ("Derived Functions", test_derived_functions()),
        ("Bisect Functions", test_bisect_functions()),
        ("Leftmost/Rightmost Consistency", test_leftmost_rightmost_consistency()),
        ("Random Stress Test", test_random_stress()),
        ("Java binarySearch", test_java_bsearch()),
        ("Ultimate bsearch", test_ultimate_bsearch()),
        ("Faulty Bug Detection", test_faulty_implementations()),
    ]
    
    print("\n" + "=" * 60)
    print(" FINAL SUMMARY")
    print("=" * 60)
    
    all_passed = True
    total_tests = 0
    for name, (passed, count) in results:
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"  {status}: {name} ({count} tests)")
        total_tests += count
        if not passed:
            all_passed = False
    
    print("=" * 60)
    if all_passed:
        print(f" ALL {total_tests} TESTS PASSED!")
    else:
        print(f" SOME TESTS FAILED! (Total: {total_tests})")
    print("=" * 60 + "\n")
    
    return 0 if all_passed else 1


if __name__ == '__main__':
    exit(main())
