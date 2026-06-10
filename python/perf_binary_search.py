#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Ali Dasdan. See LICENSE in the repository root.
"""
Binary Search Variants: Performance Benchmarks

Benchmarks all binary search implementations from binary_search_variants
using large sorted arrays with and without duplicates. Every element in the
array is used as a target, plus a sweep of not-found targets.

Run:
    python3 perf_binary_search.py
    python3 perf_binary_search.py --size 1000000      # custom array size
    python3 perf_binary_search.py --quick              # fast run (n=10000)
"""

import argparse
import sys
import time
from typing import List, Tuple, Callable, Any

from binary_search_variants import (
    bsearch1, bsearch2, bsearch3, bsearch4, bsearch5,
    bisect_left, bisect_right,
    bsearch_bsd, bsearch_gcc, bsearch_java, bsearch_cplusplus,
    bsearch_ultimate, bsearch_ultimate_v2, bsearch_ultimate_v3,
)


# =============================================================================
# Variant Registry
# =============================================================================

# Group 1: Single-index return variants (return int)
SINGLE_INDEX_VARIANTS = [
    ("bsearch1  [l,r) 3-way",     bsearch1),
    ("bsearch2  [l,r] 3-way",     bsearch2),
    ("bsearch3  leftmost",         bsearch3),
    ("bsearch4  rightmost",        bsearch4),
    ("bsearch5  Bottenbruch",      bsearch5),
    ("bisect_left",                bisect_left),
    ("bisect_right",               bisect_right),
    ("bsearch_bsd",                bsearch_bsd),
    ("bsearch_gcc",                bsearch_gcc),
    ("bsearch_java",               bsearch_java),
    ("bsearch_cplusplus",          bsearch_cplusplus),
]

# Group 2: Combined return variants (return tuple)
COMBINED_VARIANTS = [
    ("ultimate V1  self-contained", bsearch_ultimate),
    ("ultimate V2  compositional",  bsearch_ultimate_v2),
    ("ultimate V3  count-based",    bsearch_ultimate_v3),
]

ALL_VARIANTS = SINGLE_INDEX_VARIANTS + COMBINED_VARIANTS


# =============================================================================
# Array Generators
# =============================================================================

def make_unique_array(n: int) -> List[int]:
    """Sorted array of n unique integers: [0, 2, 4, ..., 2(n-1)]."""
    return list(range(0, 2 * n, 2))


def make_duplicate_array(n: int) -> List[int]:
    """Sorted array of n integers with controlled duplicates.
    Each value v appears ceil(v/100)+1 times to create a mix of
    unique and heavily duplicated regions."""
    arr = []
    v = 0
    while len(arr) < n:
        copies = (v // 100) + 1  # More dups for larger values
        copies = min(copies, n - len(arr))
        arr.extend([v] * copies)
        v += 1
    return arr[:n]


# =============================================================================
# Benchmarking Engine
# =============================================================================

def benchmark_variant(func: Callable, A: List[int], targets: List[int],
                      warmup: int = 0) -> float:
    """Time a variant searching for every target in the list.
    Returns total elapsed seconds."""
    # Warmup (let Python JIT / caches settle)
    for t in targets[:warmup]:
        func(A, t)
    
    start = time.perf_counter()
    for t in targets:
        func(A, t)
    end = time.perf_counter()
    return end - start


def run_benchmark(title: str, A: List[int], targets: List[int],
                  variants: list, warmup: int = 100) -> list:
    """Run all variants on the given array and targets. Returns results."""
    n = len(A)
    num_searches = len(targets)
    
    print(f"\n{'='*72}")
    print(f"  {title}")
    print(f"  Array size: {n:,}  |  Searches: {num_searches:,}")
    print(f"{'='*72}")
    print(f"  {'Variant':<32}  {'Total (s)':>10}  {'μs/search':>10}  {'Mops/s':>8}")
    print(f"  {'-'*32}  {'-'*10}  {'-'*10}  {'-'*8}")
    
    results = []
    for name, func in variants:
        elapsed = benchmark_variant(func, A, targets, warmup=warmup)
        us_per = (elapsed / num_searches) * 1e6
        mops = num_searches / elapsed / 1e6
        print(f"  {name:<32}  {elapsed:>10.4f}  {us_per:>10.3f}  {mops:>8.3f}")
        results.append((name, elapsed, us_per, mops))
    
    # Summary: fastest and slowest
    results.sort(key=lambda r: r[1])
    fastest = results[0]
    slowest = results[-1]
    print(f"\n  Fastest: {fastest[0]}  ({fastest[2]:.3f} μs/search)")
    print(f"  Slowest: {slowest[0]}  ({slowest[2]:.3f} μs/search)")
    print(f"  Ratio:   {slowest[1]/fastest[1]:.2f}x")
    
    return results


# =============================================================================
# Benchmark Scenarios
# =============================================================================

def bench_found_targets(n: int):
    """Benchmark: search for every element in the array (all found)."""
    # --- Unique array ---
    A = make_unique_array(n)
    targets = list(A)  # Search for every element
    
    run_benchmark(
        f"ALL FOUND — Unique keys (n={n:,})",
        A, targets, ALL_VARIANTS
    )
    
    # --- Duplicate array ---
    A_dup = make_duplicate_array(n)
    targets_dup = list(A_dup)  # Search for every element (includes dups)
    
    run_benchmark(
        f"ALL FOUND — With duplicates (n={n:,})",
        A_dup, targets_dup, ALL_VARIANTS
    )


def bench_not_found_targets(n: int):
    """Benchmark: search for targets that are NOT in the array."""
    A = make_unique_array(n)  # Even numbers: 0, 2, 4, ...
    # Odd numbers are never in the array
    targets = list(range(1, 2 * n, 2))
    
    run_benchmark(
        f"ALL NOT-FOUND — Unique keys (n={n:,})",
        A, targets, ALL_VARIANTS
    )


def bench_mixed_targets(n: int):
    """Benchmark: 50% found, 50% not-found."""
    A = make_unique_array(n)
    found = list(A[::2])          # Every other element (found)
    not_found = list(range(1, 2 * n, 4))[:len(found)]  # Odd numbers (not found)
    targets = []
    for f, nf in zip(found, not_found):
        targets.append(f)
        targets.append(nf)
    
    run_benchmark(
        f"MIXED 50/50 found/not-found — Unique keys (n={n:,})",
        A, targets, ALL_VARIANTS
    )


def bench_ultimate_only(n: int):
    """Focused comparison of the three bsearch_ultimate versions."""
    A_uniq = make_unique_array(n)
    A_dup = make_duplicate_array(n)
    
    targets_uniq = list(A_uniq)
    targets_dup = list(A_dup)
    
    run_benchmark(
        f"ULTIMATE COMPARISON — Unique keys (n={n:,})",
        A_uniq, targets_uniq, COMBINED_VARIANTS
    )
    
    run_benchmark(
        f"ULTIMATE COMPARISON — With duplicates (n={n:,})",
        A_dup, targets_dup, COMBINED_VARIANTS
    )


# =============================================================================
# Correctness Spot-Check (sanity before benchmarking)
# =============================================================================

def sanity_check():
    """Quick correctness check to ensure nothing is broken before timing."""
    A = [1, 2, 2, 3, 5, 5, 5, 8, 13]
    
    # Functions that return insertion points (always in [0, n])
    insertion_point_funcs = {bisect_left, bisect_right}
    
    errors = 0
    for name, func in ALL_VARIANTS:
        try:
            r = func(A, 5)
            if isinstance(r, tuple):
                # bsearch_ultimate: (left, right) where left >= 0 when found
                x, y = r
                if not (x >= 0 and 0 <= x <= y < len(A) and A[x] == 5 and A[y] == 5):
                    print(f"  SANITY FAIL: {name} returned {r}")
                    errors += 1
            elif func in insertion_point_funcs:
                # bisect_left/right return insertion points
                if not (0 <= r <= len(A)):
                    print(f"  SANITY FAIL: {name} returned {r}")
                    errors += 1
            else:
                # Standard index return: r >= 0 and A[r] == 5
                if r < 0 or r >= len(A) or A[r] != 5:
                    print(f"  SANITY FAIL: {name} returned {r}")
                    errors += 1
        except Exception as e:
            print(f"  SANITY FAIL: {name} raised {e}")
            errors += 1
    
    if errors:
        print(f"\n  {errors} sanity check failures! Aborting.")
        sys.exit(1)
    print("  Sanity check passed — all variants operational.\n")


# =============================================================================
# Main
# =============================================================================

def main():
    parser = argparse.ArgumentParser(
        description="Benchmark binary search variants on large arrays."
    )
    parser.add_argument(
        "--size", "-n", type=int, default=1000_000,
        help="Array size for benchmarks (default: 1000000)"
    )
    parser.add_argument(
        "--quick", "-q", action="store_true",
        help="Quick run with n=10000"
    )
    parser.add_argument(
        "--ultimate-only", "-u", action="store_true",
        help="Only benchmark the three bsearch_ultimate versions"
    )
    args = parser.parse_args()
    
    n = 10_000 if args.quick else args.size
    
    print("=" * 72)
    print("  BINARY SEARCH VARIANTS — PERFORMANCE BENCHMARKS")
    print(f"  Array size: {n:,}  |  Python {sys.version.split()[0]}")
    print("=" * 72)
    
    sanity_check()
    
    if args.ultimate_only:
        bench_ultimate_only(n)
    else:
        bench_found_targets(n)
        bench_not_found_targets(n)
        bench_mixed_targets(n)
        bench_ultimate_only(n)
    
    print(f"\n{'='*72}")
    print("  NOTES")
    print(f"{'='*72}")
    print("  • Python interpreter overhead dominates; algorithmic differences")
    print("    are more visible in compiled languages (C/C++/Rust).")
    print("  • 3-way variants (bsearch1/2) may return early on match;")
    print("    2-way variants (bsearch3/4/5) always do full log(n) iterations.")
    print("  • bsearch_ultimate does 1-2 binary searches per call;")
    print("    single-index variants do exactly one.")
    print("  • V1 (self-contained) skips Phase 2 for unique keys via O(1) peek.")
    print("  • V2 (compositional) always runs full bisect_left + bisect_right.")
    print("  • V3 (count-based) uses the C++ STL iteration pattern.")
    print(f"{'='*72}\n")


if __name__ == "__main__":
    main()
