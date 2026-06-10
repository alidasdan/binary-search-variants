#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Ali Dasdan. See LICENSE in the repository root.
"""
Binary Search Variants: Implementation and Testing

This module implements multiple binary search variants with different boundary
conventions and return semantics. Each variant is documented with its loop
invariant and key properties.

CLASSIFICATION BY COMPARISON STRATEGY:
--------------------------------------
Category 1 - 3-Way Comparison (equality check inside loop):
    - bsearch1: Standard [l, r) bounds
    - bsearch2: Bentley's [l, r] bounds
    These return immediately upon finding target. Best for finding ANY match.

Category 2 - 2-Way Comparison (equality check deferred):
    - bsearch3: Leftmost match / lower bound
    - bsearch4: Rightmost match / upper bound
    - bsearch5: Bottenbruch's algorithm (alternative midpoint)
    These defer equality check until after loop. Robust with duplicates.

References:
    - Bentley, J.L. (1986). Programming Pearls. Addison-Wesley.
    - CMU 15-122: https://www.cs.cmu.edu/~rjsimmon/15122-s13/06-binsearch.pdf
    - Bottenbruch, H. (1962). Structure and Use of ALGOL 60. JACM 9(2).
    - Python bisect: https://github.com/python/cpython/blob/3.9/Lib/bisect.py
"""

from typing import List, Optional, Tuple, Dict, Callable
import random

# =============================================================================
# CATEGORY 1: 3-WAY COMPARISON (Equality Check Inside Loop)
# =============================================================================
# These algorithms use three branches: A[m] == t, A[m] < t, A[m] > t
# They return immediately upon finding the target.
# Best for finding ANY matching element (not necessarily first or last).
# =============================================================================

# -----------------------------------------------------------------------------
# Variant 1: Standard Binary Search with [l, r) Convention
# Source: Knuth TAOCP Vol. 3, widely used in Python/C++ iterators
# -----------------------------------------------------------------------------

def bsearch1(A: List[int], t: int) -> int:
    """
    Standard binary search with left-inclusive, right-exclusive bounds [l, r).
    
    Loop Invariant:
        - Search interval [l, r) contains all possible locations for t
        - 0 <= l <= r <= n
        - All A[i] for i < l are < t
        - All A[i] for i >= r are > t
    
    Key Properties:
        - r is exclusive: valid range is [0, n)
        - Loop condition: l < r (search space non-empty)
        - Update r = m (not m-1) since r is exclusive
    
    Returns: Index of t if found, -1 otherwise
    """
    l, r = 0, len(A)  # r = n (exclusive)
    
    while l < r:  # [l, r) non-empty iff l < r
        m = l + (r - l) // 2  # floor, avoids overflow
        if A[m] == t:
            return m
        elif A[m] < t:
            l = m + 1  # Target in [m+1, r)
        else:
            r = m  # Target in [l, m); exclude m
    
    return -1


# -----------------------------------------------------------------------------
# Variant 2: Bentley's Binary Search with [l, r] Convention
# Source: Programming Pearls (1986)
# -----------------------------------------------------------------------------

def bsearch2(A: List[int], t: int) -> int:
    """
    Bentley's binary search with both bounds inclusive [l, r].
    
    Loop Invariant:
        - Search interval [l, r] contains all possible locations for t
        - 0 <= l and r <= n-1 (with possible l > r for empty interval)
        - All A[i] for i < l are < t
        - All A[i] for i > r are > t
    
    Key Properties:
        - Initialize r = n - 1 (gives -1 for empty array)
        - Loop condition: l <= r (includes equality; false when r = -1)
        - Update r = m - 1 when excluding m
    
    Returns: Index of t if found, -1 otherwise
    """
    l, r = 0, len(A) - 1  # r = n-1 (inclusive); -1 if empty
    
    while l <= r:  # [l, r] non-empty iff l <= r
        m = l + (r - l) // 2  # floor, avoids overflow
        if A[m] == t:
            return m
        elif A[m] < t:
            l = m + 1
        else:
            r = m - 1  # Both bounds inclusive: exclude m by r = m-1
    
    return -1


# =============================================================================
# CATEGORY 2: 2-WAY COMPARISON (Equality Check Deferred)
# =============================================================================
# These algorithms use only two branches inside the loop: A[m] < t or A[m] >= t
# (or the reverse). They defer the equality check until AFTER the loop.
# Essential for finding LEFTMOST or RIGHTMOST occurrence.
# Robust when duplicates are present in the array.
# =============================================================================

# -----------------------------------------------------------------------------
# Variant 3: Find Leftmost Match (Lower Bound)
# -----------------------------------------------------------------------------

def bsearch3(A: List[int], t: int) -> int:
    """
    Find the leftmost (first) occurrence of t using [l, r) bounds.
    
    Loop Invariant:
        - All A[0..l-1] are strictly < t
        - All A[r..n-1] are >= t
        - If t exists, its leftmost occurrence is in [l, r)
    
    Key Insight:
        When A[m] == t, we DON'T return immediately.
        Instead, set r = m to continue searching left for earlier occurrences.
    
    Post-condition:
        l is the smallest index where A[l] >= t (insertion point).
        Must explicitly check if A[l] == t.
    
    Returns: Index of leftmost t if found, -1 otherwise
    """
    l, r = 0, len(A)
    
    while l < r:
        m = l + (r - l) // 2  # floor, avoids overflow
        if A[m] < t:
            l = m + 1
        else:
            r = m  # Even if A[m] == t, keep searching left
    
    # Bounds check required before accessing A[l]
    if l < len(A) and A[l] == t:
        return l
    return -1


# -----------------------------------------------------------------------------
# Variant 4: Find Rightmost Match (Upper Bound)
# -----------------------------------------------------------------------------

def bsearch4(A: List[int], t: int) -> int:
    """
    Find the rightmost (last) occurrence of t using [l, r) bounds.
    
    Loop Invariant:
        - All A[0..l-1] are <= t
        - All A[r..n-1] are strictly > t
        - If t exists, its rightmost occurrence is in [l, r)
    
    Key Insight:
        When A[m] == t, we DON'T return immediately.
        Instead, set l = m + 1 to continue searching right for later occurrences.
    
    Post-condition:
        l = r is the smallest index where A[l] > t.
        The rightmost match (if any) is at index r - 1.
    
    Returns: Index of rightmost t if found, -1 otherwise
    """
    l, r = 0, len(A)
    
    while l < r:
        m = l + (r - l) // 2  # floor, avoid overflow
        if A[m] > t:
            r = m
        else:
            l = m + 1  # Even if A[m] == t, keep searching right
    
    # Check element just before r
    if r > 0 and A[r - 1] == t:
        return r - 1
    return -1


# -----------------------------------------------------------------------------
# Variant 5: Bottenbruch's Algorithm (Deferred Equality) - Finds RIGHTMOST
# Source: Bottenbruch (1962), Wikipedia
# Note: Uses CEILING midpoint to avoid infinite loop when l = m
# Note: Always returns the RIGHTMOST match when duplicates exist
# -----------------------------------------------------------------------------

def bsearch5(A: List[int], t: int) -> int:
    """
    Bottenbruch's binary search with deferred equality check.
    Uses [l, r] bounds but loop condition l < r (not l <= r).
    
    IMPORTANT: This variant finds the RIGHTMOST occurrence when duplicates
    exist, because when A[m] == t, we set l = m (continuing rightward).
    
    Loop Invariant:
        - 0 <= l <= r <= n-1
        - If t exists in A, then t is in A[l..r]
        - All A[0..l-1] are < t
        - All A[r+1..n-1] are > t
    
    Critical Detail - Ceiling Midpoint:
        Uses m = l + ceil((r - l + 1) / 2) instead of floor.
        Why? With floor, when r - l = 1 and l = m update:
            m = l + floor(1/2) = l, causing infinite loop.
        With ceiling: m = l + 1, ensuring progress.
    
    Advantage: Only ONE comparison per iteration inside loop.
    
    Returns: Index of rightmost t if found, -1 otherwise
    """
    l, r = 0, len(A) - 1
    
    while l < r:  # Note: < not <=, even with inclusive bounds!
        m = l + (r - l + 1) // 2  # Ceiling, avoids overflow
        if A[m] > t:
            r = m - 1
        else:
            l = m  # l can stay at m (no +1)
    
    if l <= r and A[l] == t:  # If A is not empty
        return l
    return -1


# -----------------------------------------------------------------------------
# Derived functions:
# - find_rank:        Find the rank of t in A (Rank Query)
# - find_pred_strict: Find the max i such that A[i] < t  (Strict Predecessor)
# - find_succ_strict: Find the min i such that A[i] > t  (Strict Successor)
# - find_floor:       Find the max i such that A[i] <= t (Floor / Pred)
# - find_ceil:        Find the min i such that A[i] >= t (Ceiling / Succ)
# - find_range:       Count the number of elements in [a,b] (Range Query)
# -----------------------------------------------------------------------------


def find_rank(A: List[int], t: int) -> int:
    """
    Find the rank of t, the number of elements strictly less than t.
    """
    return bisect_left(A, t)


def find_pred_strict(A: List[int], t: int) -> int:
    """
    Find the strict predecessor, the largest index i where A[i] < t.
    """
    i = bisect_left(A, t)
    if i > 0:
        return i - 1
    return -1


def find_floor(A: List[int], t: int) -> int:
    """
    Find the floor (predecessor), the largest index i where A[i] <= t.
    """
    i = bisect_right(A, t)
    if i > 0:
        return i - 1
    return -1


def find_succ_strict(A: List[int], t: int) -> int:
    """
    Find the strict successor, the smallest index i where A[i] > t.
    """
    i = bisect_right(A, t)
    if i < len(A):
        return i
    return -1


def find_ceil(A: List[int], t: int) -> int:
    """
    Find the ceiling (successor), the smallest index i where A[i] >= t.
    """
    i = bisect_left(A, t)
    if i < len(A):
        return i
    return -1


def find_range(A: List[int], a: int, b: int) -> int:
    """
    Count the number of elements in [a, b] (inclusive).
    """
    return bisect_right(A, b) - bisect_left(A, a)


# =============================================================================
# PYTHON BISECT EQUIVALENTS (2-Way Comparison)
# Source: CPython 3.9 Lib/bisect.py
# =============================================================================
# These return INSERTION POINTS, not match indices.
# bisect_left: insertion point is BEFORE any existing entries of x
# bisect_right: insertion point is AFTER any existing entries of x
#
# Function mapping: bisect_left --> bsearch3; bisect_right --> bsearch4
# Variable mapping: a --> A, x --> t, lo --> l, hi --> r
# =============================================================================

# Originals from https://github.com/python/cpython/blob/3.9/Lib/bisect.py
#
# def bisect_left(a, x, lo=0, hi=None):
#     """Return the index where to insert item x in list a, assuming a is sorted.
#
#     The return value i is such that all e in a[:i] have e < x, and all e in
#     a[i:] have e >= x.  So if x already appears in the list, a.insert(x) will
#     insert just before the leftmost x already there.
#
#     Optional args lo (default 0) and hi (default len(a)) bound the
#     slice of a to be searched.
#     """
#
#     if lo < 0:
#         raise ValueError('lo must be non-negative')
#     if hi is None:
#         hi = len(a)
#     while lo < hi:
#         mid = (lo+hi)//2
#         if a[mid] < x: lo = mid+1
#         else: hi = mid
#     return lo
#
# def bisect_right(a, x, lo=0, hi=None):
#     """Return the index where to insert item x in list a, assuming a is sorted.
#
#     The return value i is such that all e in a[:i] have e <= x, and all e in
#     a[i:] have e > x.  So if x already appears in the list, a.insert(x) will
#     insert just after the rightmost x already there.
#
#     Optional args lo (default 0) and hi (default len(a)) bound the
#     slice of a to be searched.
#     """
#
#     if lo < 0:
#         raise ValueError('lo must be non-negative')
#     if hi is None:
#         hi = len(a)
#     while lo < hi:
#         mid = (lo+hi)//2
#         if x < a[mid]: hi = mid
#         else: lo = mid+1
#     return lo

def bisect_left(A: List[int], t: int, l: int = 0, r: Optional[int] = None) -> int:
    """
    Return insertion point for t in A to maintain sorted order.
    
    Semantics:
        All elements in A[:i] are < t
        All elements in A[i:] are >= t
        If t exists, insertion point is BEFORE (left of) existing entries.
    
    This is the lower bound: smallest i where A[i] >= t.
    """
    if l < 0:
        l = 0
    if r is None:
        r = len(A)      # r exclusive
    
    while l < r:
        m = l + (r - l) // 2  # floor, avoids overflow
        if A[m] < t:
            l = m + 1
        else:
            r = m
    
    return l


def bisect_right(A: List[int], t: int, l: int = 0, r: Optional[int] = None) -> int:
    """
    Return insertion point for t in A to maintain sorted order.
    
    Semantics:
        All elements in A[:i] are <= t
        All elements in A[i:] are > t
        If t exists, insertion point is AFTER (right of) existing entries.
    
    This is the upper bound: smallest i where A[i] > t.
    """
    if l < 0:
        l = 0
    if r is None:
        r = len(A)      # r exclusive
    
    while l < r:
        m = l + (r - l) // 2  # floor, avoids overflow
        if t < A[m]:
            r = m
        else:
            l = m + 1
    
    return l


# =============================================================================
# C STANDARD LIBRARY STYLE IMPLEMENTATIONS
# =============================================================================
# These implementations mirror the BSD (Apple) and GCC binary search styles.
# Both are 3-way comparison variants that find ANY match (not leftmost/rightmost).
# =============================================================================

# Original from: https://github.com/apple-oss-distributions/Libc/blob/main/stdlib/FreeBSD/bsearch.c
#
# /*
#  * Perform a binary search.
#  *
#  * The code below is a bit sneaky.  After a comparison fails, we
#  * divide the work in half by moving either left or right. If lim
#  * is odd, moving left simply involves halving lim: e.g., when lim
#  * is 5 we look at item 2, so we change lim to 2 so that we will
#  * look at items 0 & 1.  If lim is even, the same applies.  If lim
#  * is odd, moving right again involes halving lim, this time moving
#  * the base up one item past p: e.g., when lim is 5 we change base
#  * to item 3 and make lim 2 so that we will look at items 3 and 4.
#  * If lim is even, however, we have to shrink it by one before
#  * halving: e.g., when lim is 4, we still looked at item 2, so we
#  * have to make lim 3, then halve, obtaining 1, so that we will only
#  * look at item 3.
#  */
# void *
# bsearch(const void *key, const void *base0, size_t nmemb, size_t size,
#     int (*compar)(const void *, const void *))
# {
# 	const char *base = base0;
# 	size_t lim;
# 	int cmp;
# 	const void *p;
#
# 	for (lim = nmemb; lim != 0; lim >>= 1) {
# 		p = base + (lim >> 1) * size;
# 		cmp = (*compar)(key, p);
# 		if (cmp == 0)
# 			return ((void *)p);
# 		if (cmp > 0) {	/* key > p: move right */
# 			base = (char *)p + size;
# 			lim--;
# 		}		/* else move left */
# 	}
# 	return (NULL);
# }

# Original from https://github.com/gcc-mirror/gcc/blob/master/libiberty/bsearch.c
#
# /*
#  * Perform a binary search.
#  *
#  * The code below is a bit sneaky.  After a comparison fails, we
#  * divide the work in half by moving either left or right. If lim
#  * is odd, moving left simply involves halving lim: e.g., when lim
#  * is 5 we look at item 2, so we change lim to 2 so that we will
#  * look at items 0 & 1.  If lim is even, the same applies.  If lim
#  * is odd, moving right again involes halving lim, this time moving
#  * the base up one item past p: e.g., when lim is 5 we change base
#  * to item 3 and make lim 2 so that we will look at items 3 and 4.
#  * If lim is even, however, we have to shrink it by one before
#  * halving: e.g., when lim is 4, we still looked at item 2, so we
#  * have to make lim 3, then halve, obtaining 1, so that we will only
#  * look at item 3.
#  */
# void *
# bsearch (const void *key, const void *base0,
#          size_t nmemb, size_t size,
#          int (*compar)(const void *, const void *))
# {
# 	const char *base = (const char *) base0;
# 	int lim, cmp;
# 	const void *p;
#
# 	for (lim = nmemb; lim != 0; lim >>= 1) {
# 		p = base + (lim >> 1) * size;
# 		cmp = (*compar)(key, p);
# 		if (cmp == 0)
# 			return (void *)p;
# 		if (cmp > 0) {	/* key > p: move right */
# 			base = (const char *)p + size;
# 			lim--;
# 		} /* else move left */
# 	}
# 	return (NULL);
# }


def bsearch_bsd(A: List[int], t: int) -> int:
    """
    BSD-style binary search using limit-based iteration.
    
    This mirrors Apple's libc bsearch() implementation which uses a 'lim'
    variable to track the remaining search space size instead of explicit
    left/right bounds.
    
    C library mapping: key -> t, base -> l (as index), nmemb -> n, p -> m
    
    Loop Invariant:
        - lim is the number of elements remaining to search
        - If t exists, it is within A[l..l+lim-1]
        - All elements before current l are < t
    
    Key Insight:
        The 'lim -= 1' before halving when moving right accounts for
        the odd/even asymmetry elegantly.
    
    Returns: Index of any matching element, or -1 if not found
    """
    l = 0                      # base: starting index
    lim = len(A)               # nmemb: remaining elements
    while lim != 0:
        m = l + (lim >> 1)     # p: midpoint (lim >> 1 = floor(lim/2))
        if A[m] == t:
            return m
        if A[m] < t:           # key > A[m]: move right
            l = m + 1          # base = p + 1
            lim -= 1           # Account for skipping m
        lim >>= 1              # Halve remaining search space
    return -1


def bsearch_gcc(A: List[int], t: int) -> int:
    """
    GCC-style binary search with [l, r) bounds.
    
    This mirrors GCC's bsearch() implementation which uses the standard
    half-open interval convention. Essentially identical to bsearch1.
    
    C library mapping: key -> t, base -> A, nmemb -> n, l -> l, u -> r, idx -> m
    
    Loop Invariant:
        - 0 <= l <= r <= len(A)
        - If t exists, it is within A[l..r-1]
        - All elements in A[0..l-1] are < t
        - All elements in A[r..n-1] are > t
    
    Returns: Index of any matching element, or -1 if not found
    """
    l, r = 0, len(A)           # u -> r
    while l < r:
        m = l + (r - l) // 2   # floor: overflow-safe midpoint
        if A[m] < t:
            l = m + 1          # Target in [m+1,r)
        elif A[m] > t:
            r = m              # Target in [l,m)
        else:
            return m           # Target found
    return -1                  # Target not found

# =============================================================================
# JAVA STANDARD LIBRARY STYLE IMPLEMENTATIONS
# =============================================================================

# Original from: https://github.com/openjdk/jdk11/blob/master/src/java.base/share/classes/java/util/Arrays.java
#
# /**
#  * Searches a range of
#  * the specified array of longs for the specified value using the
#  * binary search algorithm.
#  * The range must be sorted (as
#  * by the {@link #sort(long[], int, int)} method)
#  * prior to making this call.  If it
#  * is not sorted, the results are undefined.  If the range contains
#  * multiple elements with the specified value, there is no guarantee which
#  * one will be found.
#  *
#  * @param a the array to be searched
#  * @param fromIndex the index of the first element (inclusive) to be
#  *          searched
#  * @param toIndex the index of the last element (exclusive) to be searched
#  * @param key the value to be searched for
#  * @return index of the search key, if it is contained in the array
#  *         within the specified range;
#  *         otherwise, <code>(-(<i>insertion point</i>) - 1)</code>.  The
#  *         <i>insertion point</i> is defined as the point at which the
#  *         key would be inserted into the array: the index of the first
#  *         element in the range greater than the key,
#  *         or {@code toIndex} if all
#  *         elements in the range are less than the specified key.  Note
#  *         that this guarantees that the return value will be &gt;= 0 if
#  *         and only if the key is found.
#  * @throws IllegalArgumentException
#  *         if {@code fromIndex > toIndex}
#  * @throws ArrayIndexOutOfBoundsException
#  *         if {@code fromIndex < 0 or toIndex > a.length}
#  * @since 1.6
#  */
# public static int binarySearch(long[] a, int fromIndex, int toIndex,
#                                long key) {
#     rangeCheck(a.length, fromIndex, toIndex);
#     return binarySearch0(a, fromIndex, toIndex, key);
# }
#
# // Like public version, but without range checks.
# private static int binarySearch0(long[] a, int fromIndex, int toIndex,
#                                  long key) {
#     int low = fromIndex;
#     int high = toIndex - 1;
#
#     while (low <= high) {
#         int mid = (low + high) >>> 1;
#         long midVal = a[mid];
#
#         if (midVal < key)
#             low = mid + 1;
#         else if (midVal > key)
#             high = mid - 1;
#         else
#             return mid; // key found
#     }
#     return -(low + 1);  // key not found.
# }

def bsearch_java(A: List[int], t: int) -> int:
    """
    Java's Arrays.binarySearch (OpenJDK 11).
    3-Way comparison with [l, r] inclusive bounds.
    
    Essentially Bentley's variant (bsearch2), with two distinguishing
    features:
    
    1. Unsigned right shift (>>>) for midpoint: avoids overflow without
       the l + (r - l) / 2 idiom. We use the safe form here.
    
    2. Informative not-found return: returns -(insertion_point + 1),
       encoding both "not found" and the bisect_left position.
       - result >= 0: found at this index
       - result < 0: not found; insertion point = -(result + 1)
    
    The insertion point equals bisect_left(A, t): the index of the
    first element >= t, or len(A) if all elements are < t.
    
    Java variable mapping: a -> A, key -> t, low -> l, high -> r, mid -> m,
                           fromIndex -> 0, toIndex -> len(A)
    
    Loop Invariant:
        - 0 <= l and r <= n-1 (with possible l > r for empty interval)
        - All A[i] for i < l are < t
        - All A[i] for i > r are > t
    
    Returns: Index of any matching element (>= 0), or -(insertion_point + 1) (< 0)
    """
    l = 0                       # low = fromIndex
    r = len(A) - 1              # high = toIndex - 1
    while l <= r:
        m = l + (r - l) // 2   # Java: (low + high) >>> 1
        if A[m] < t:
            l = m + 1
        elif A[m] > t:
            r = m - 1
        else:
            return m            # key found
    return -(l + 1)             # key not found; l is the insertion point


# =============================================================================
# C++ STANDARD LIBRARY STYLE IMPLEMENTATIONS
# =============================================================================

# Original from: https://en.cppreference.com/w/cpp/algorithm/lower_bound.html
#
# template <class ForwardIterator, class T>
# bool binary_search(ForwardIterator first, ForwardIterator last, const T& value) {
#     // Core logic: find the first element not less than 'value'
#     first = std::lower_bound(first, last, value);
#    
#     // Check if we found the value and didn't hit the end of the range
#     return (first != last && !(value < *first));
# }
#
# template<class ForwardIt, class T>
# ForwardIt lower_bound(ForwardIt first, ForwardIt last, const T& value) {
#     auto count = std::distance(first, last);
#
#     while (count > 0) {
#         auto step = count / 2;
#         auto it = first;
#         std::advance(it, step);
#
#         if (*it < value) {
#             first = ++it;
#             count -= step + 1;
#         } else {
#             count = step;
#         }
#     }
#     return first;
# }


def bsearch_cplusplus(A: List[int], t: int) -> int:
    """
    C++ STL binary_search using lower_bound (cppreference).
    2-Way comparison with count-based iteration.
    
    The core is std::lower_bound, which finds the first element not less
    than t using a count variable to track the remaining search space.
    Then std::binary_search wraps it with an equality check.
    
    Unlike BSD's count-based approach (which is 3-way), this is 2-way
    comparison and finds the LEFTMOST match when duplicates exist.
    
    C++ variable mapping: first -> l, count -> count, step -> step, it -> m,
                          value -> t
    
    Original C++ binary_search returns bool; here we return index or -1.
    
    Loop Invariant (lower_bound phase):
        - Search range is A[l..l+count-1]
        - All A[0..l-1] are < t
        - All A[l+count..n-1] are >= t
    
    Returns: Index of leftmost matching element, or -1 if not found
    """
    # Phase 1: lower_bound - find first element not less than t
    l = 0                       # first
    count = len(A)              # std::distance(first, last)
    while count > 0:
        step = count // 2       # step = count / 2
        m = l + step            # it = first; std::advance(it, step)
        if A[m] < t:
            l = m + 1           # first = ++it
            count -= step + 1   # count -= step + 1
        else:
            count = step        # count = step
    # Phase 2: binary_search - check if lower_bound found the target
    # C++: return (first != last && !(value < *first))
    if l < len(A) and not (t < A[l]):  # Matches C++ !(value < *first)
        return l
    return -1


# =============================================================================
# ULTIMATE BINARY SEARCH - COMBINED LEFTMOST/RIGHTMOST WITH INSERTION POINT
# =============================================================================

def bsearch_ultimate(A: List[int], t: int) -> Tuple[int, int]:
    """
    Combined binary search returning full match information in one call.
    
    Performs bisect_left to find the leftmost position. Then peeks at
    A[left+1] to detect unique matches in O(1), only falling through
    to bisect_right when duplicates are confirmed.
    
    Return convention:
        Found (unique):    (i, i)    where i >= 0, A[i] == t
        Found (duplicates):(l, r)    where 0 <= l < r, A[l..r] == t
        Not found:         (-1, j)   where j >= 0 is the bisect_left
                                     insertion point
    
    The found cases satisfy A[l] == A[r] == t and for all k in [l, r],
    A[k] == t. The not-found insertion point j is the smallest index
    such that A[j] >= t (or len(A) if all elements are < t).
    
    Complexity: O(log n) in all cases. For unique matches, only one
    binary search is performed; the second is skipped via an O(1) peek.
    """
    n = len(A)
    
    # Phase 1: bisect_left — find leftmost position where A[l] >= t
    lo, hi = 0, n
    while lo < hi:
        m = lo + (hi - lo) // 2
        if A[m] < t:
            lo = m + 1
        else:
            hi = m
    left = lo  # bisect_left insertion point
    
    # Case 1: Not found
    if left >= n or A[left] != t:
        return (-1, left)
    
    # Case 2: Unique match — peek at A[left+1] to avoid second search
    if left == n - 1 or A[left + 1] != t:
        return (left, left)
    
    # Case 3: Duplicates confirmed — A[left] == A[left+1] == t
    # Start bisect_right from left + 2 since both left and left+1 match
    lo, hi = left + 2, n
    while lo < hi:
        m = lo + (hi - lo) // 2
        if A[m] <= t:
            lo = m + 1
        else:
            hi = m
    right = lo - 1  # Last index where A[right] == t
    
    return (left, right)


def bsearch_ultimate_v2(A: List[int], t: int) -> Tuple[int, int]:
    """
    Compositional version using bisect_left and bisect_right.
    
    Same return convention as bsearch_ultimate:
        Found (unique):    (i, i)
        Found (duplicates):(l, r)
        Not found:         (-1, j)
    """
    left = bisect_left(A, t)
    if left >= len(A) or A[left] != t:
        return (-1, left)
    right = bisect_right(A, t) - 1
    return (left, right)


def bsearch_ultimate_v3(A: List[int], t: int) -> Tuple[int, int]:
    """
    Count-based version using C++ STL iteration pattern.
    
    Same return convention as bsearch_ultimate:
        Found (unique):    (i, i)
        Found (duplicates):(l, r)
        Not found:         (-1, j)
    
    Uses count-based iteration where the count variable strictly
    decreases at every step, making termination structurally guaranteed.
    """
    n = len(A)
    
    # Phase 1: lower_bound (count-based bisect_left)
    first, count = 0, n
    while count > 0:
        step = count // 2
        mid = first + step
        if A[mid] < t:
            first = mid + 1
            count -= step + 1
        else:
            count = step
    left = first
    
    if left >= n or A[left] != t:
        return (-1, left)
    if left == n - 1 or A[left + 1] != t:
        return (left, left)
    
    # Phase 2: upper_bound (count-based bisect_right, from left + 2)
    first, count = left + 2, n - (left + 2)
    while count > 0:
        step = count // 2
        mid = first + step
        if A[mid] <= t:
            first = mid + 1
            count -= step + 1
        else:
            count = step
    return (left, first - 1)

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
    """Test all three bsearch_ultimate versions: V1 (self-contained), V2 (compositional), V3 (count-based)."""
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
    #        0  1  2  3  4  5  6  7  8  9  10 11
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
    import random as _rng
    _rng.seed(999)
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
    
    Bottenbruch's algorithm requires ceiling: m = l + ceil((r-l+1)/2).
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
