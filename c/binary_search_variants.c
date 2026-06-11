// SPDX-License-Identifier: MIT
// Copyright (c) 2026 Ali Dasdan. See LICENSE in the repository root.
#include "binary_search_variants.h"
#include <math.h>

// =============================================================================
// CATEGORY 1: 3-WAY COMPARISON (Equality Check Inside Loop)
// =============================================================================

int bsearch1(const int *A, int n, int t) {
    int l = 0;
    int r = n;
    while (l < r) {
        int m = l + (r - l) / 2;
        if (A[m] == t) return m;
        else if (A[m] < t) l = m + 1;
        else r = m;
    }
    return -1;
}

int bsearch2(const int *A, int n, int t) {
    int l = 0;
    int r = n - 1;
    while (l <= r) {
        int m = l + (r - l) / 2;
        if (A[m] == t) return m;
        else if (A[m] < t) l = m + 1;
        else r = m - 1;
    }
    return -1;
}

// =============================================================================
// CATEGORY 2: 2-WAY COMPARISON (Equality Check Deferred)
// =============================================================================

int bsearch3(const int *A, int n, int t) {
    int l = 0;
    int r = n;
    while (l < r) {
        int m = l + (r - l) / 2;
        if (A[m] < t) l = m + 1;
        else r = m;
    }
    if (l < n && A[l] == t) return l;
    return -1;
}

int bsearch4(const int *A, int n, int t) {
    int l = 0;
    int r = n;
    while (l < r) {
        int m = l + (r - l) / 2;
        if (A[m] > t) r = m;
        else l = m + 1;
    }
    if (r > 0 && A[r - 1] == t) return r - 1;
    return -1;
}

int bsearch5(const int *A, int n, int t) {
    if (n == 0) return -1;
    int l = 0;
    int r = n - 1;
    while (l < r) {
        int m = l + (r - l + 1) / 2; // Ceiling
        if (A[m] > t) r = m - 1;
        else l = m;
    }
    if (l <= r && A[l] == t) return l;
    return -1;
}

// =============================================================================
// Derived Functions & Bisect
// =============================================================================

int bisect_left(const int *A, int n, int t) {
    int l = 0;
    int r = n;
    while (l < r) {
        int m = l + (r - l) / 2;
        if (A[m] < t) l = m + 1;
        else r = m;
    }
    return l;
}

int bisect_right(const int *A, int n, int t) {
    int l = 0;
    int r = n;
    while (l < r) {
        int m = l + (r - l) / 2;
        if (t < A[m]) r = m;
        else l = m + 1;
    }
    return l;
}

int find_rank(const int *A, int n, int t) {
    return bisect_left(A, n, t);
}

int find_pred_strict(const int *A, int n, int t) {
    int i = bisect_left(A, n, t);
    return (i > 0) ? i - 1 : -1;
}

int find_floor(const int *A, int n, int t) {
    int i = bisect_right(A, n, t);
    return (i > 0) ? i - 1 : -1;
}

int find_succ_strict(const int *A, int n, int t) {
    int i = bisect_right(A, n, t);
    return (i < n) ? i : -1;
}

int find_ceil(const int *A, int n, int t) {
    int i = bisect_left(A, n, t);
    return (i < n) ? i : -1;
}

int find_range(const int *A, int n, int a, int b) {
    // Clamp to 0 for the degenerate case a > b (empty interval), where the
    // raw difference bisect_right(b) - bisect_left(a) could be negative.
    int d = bisect_right(A, n, b) - bisect_left(A, n, a);
    return (d > 0) ? d : 0;
}

// =============================================================================
// Standard Library Equivalents
// =============================================================================

int bsearch_bsd(const int *A, int n, int t) {
    int l = 0;
    int lim = n;
    while (lim != 0) {
        int m = l + (lim >> 1);
        if (A[m] == t) return m;
        if (A[m] < t) {
            l = m + 1;
            lim--;
        }
        lim >>= 1;
    }
    return -1;
}

// Mirrors the GNU C Library's bsearch (bits/stdlib-bsearch.h): half-open
// [l, r) interval with 3-way comparison. Note: GCC's own libiberty bsearch.c
// is the BSD-derived limit-based variant (see bsearch_bsd above); the
// identifier bsearch_gcc is kept for consistency with the paper.
int bsearch_gcc(const int *A, int n, int t) {
    int l = 0;
    int r = n;
    while (l < r) {
        int m = l + (r - l) / 2;
        if (A[m] < t) l = m + 1;
        else if (A[m] > t) r = m;
        else return m;
    }
    return -1;
}

int bsearch_java(const int *A, int n, int t) {
    int l = 0;
    int r = n - 1;
    while (l <= r) {
        // Java uses unsigned right shift >>> 1. In C, if l+r is positive, >> 1 is same.
        // We use the safe C idiom here.
        int m = l + (r - l) / 2;
        if (A[m] < t) l = m + 1;
        else if (A[m] > t) r = m - 1;
        else return m;
    }
    return -(l + 1);
}

int bsearch_cplusplus(const int *A, int n, int t) {
    int l = 0;
    int count = n;
    while (count > 0) {
        int step = count / 2;
        int m = l + step;
        if (A[m] < t) {
            l = m + 1;
            count -= step + 1;
        } else {
            count = step;
        }
    }
    if (l < n && A[l] == t) return l;
    return -1;
}

// =============================================================================
// Ultimate Variants
// =============================================================================

UltimateResult bsearch_ultimate(const int *A, int n, int t) {
    int lo = 0, hi = n;
    while (lo < hi) {
        int m = lo + (hi - lo) / 2;
        if (A[m] < t) lo = m + 1;
        else hi = m;
    }
    int left = lo;
    
    if (left >= n || A[left] != t) {
        return (UltimateResult){-1, left};
    }
    
    if (left == n - 1 || A[left + 1] != t) {
        return (UltimateResult){left, left};
    }
    
    lo = left + 2; 
    hi = n;
    while (lo < hi) {
        int m = lo + (hi - lo) / 2;
        if (A[m] <= t) lo = m + 1;
        else hi = m;
    }
    return (UltimateResult){left, lo - 1};
}

UltimateResult bsearch_ultimate_v2(const int *A, int n, int t) {
    int left = bisect_left(A, n, t);
    if (left >= n || A[left] != t) {
        return (UltimateResult){-1, left};
    }
    int right = bisect_right(A, n, t) - 1;
    return (UltimateResult){left, right};
}

UltimateResult bsearch_ultimate_v3(const int *A, int n, int t) {
    int first = 0, count = n;
    while (count > 0) {
        int step = count / 2;
        int mid = first + step;
        if (A[mid] < t) {
            first = mid + 1;
            count -= step + 1;
        } else {
            count = step;
        }
    }
    int left = first;
    
    if (left >= n || A[left] != t) {
        return (UltimateResult){-1, left};
    }
    if (left == n - 1 || A[left + 1] != t) {
        return (UltimateResult){left, left};
    }
    
    first = left + 2;
    count = n - (left + 2);
    while (count > 0) {
        int step = count / 2;
        int mid = first + step;
        if (A[mid] <= t) {
            first = mid + 1;
            count -= step + 1;
        } else {
            count = step;
        }
    }
    return (UltimateResult){left, first - 1};
}

// =============================================================================
// Faulty Implementations
// =============================================================================
#define MAX_ITERATIONS 1000

int bsearch1_faulty_v1(const int *A, int n, int t) {
    if (n == 0) return -1;
    int l = 0, r = n; 
    int iter = 0;
    while (l <= r) { // BUG: should be l < r
        if (++iter > MAX_ITERATIONS) return -2;
        int m = l + (r - l) / 2;
        if (m >= n) return -3; // OOB detection
        if (A[m] == t) return m;
        else if (A[m] < t) l = m + 1;
        else r = m;
    }
    return -1;
}

int bsearch2_faulty_v1(const int *A, int n, int t) {
    if (n == 0) return -1;
    int l = 0, r = n - 1;
    int iter = 0;
    while (l <= r) {
        if (++iter > MAX_ITERATIONS) return -2;
        int m = l + (r - l) / 2;
        if (A[m] == t) return m;
        else if (A[m] < t) l = m + 1;
        else r = m; // BUG: should be m - 1
    }
    return -1;
}

int bsearch2_faulty_v2(const int *A, int n, int t) {
    if (n == 0) return -1;
    int l = 0, r = n; // BUG: should be n-1
    int iter = 0;
    while (l <= r) {
        if (++iter > MAX_ITERATIONS) return -2;
        int m = l + (r - l) / 2;
        if (m >= n) return -3;
        if (A[m] == t) return m;
        else if (A[m] < t) l = m + 1;
        else r = m - 1;
    }
    return -1;
}

int bsearch3_faulty_v1(const int *A, int n, int t) {
    int l = 0, r = n;
    int iter = 0;
    while (l < r) {
        if (++iter > MAX_ITERATIONS) return -2;
        int m = l + (r - l) / 2;
        if (A[m] < t) l = m + 1;
        else r = m;
    }
    // BUG: Missing l < n check
    // In C, accessing A[n] is undefined behavior. 
    // We simulate the crash/error check for testing purposes.
    if (l >= n) return -3; // OOB detected manually here
    if (A[l] == t) return l;
    return -1;
}

int bsearch3_faulty_v2(const int *A, int n, int t) {
    int l = 0, r = n;
    int iter = 0;
    while (l < r) {
        if (++iter > MAX_ITERATIONS) return -2;
        int m = l + (r - l) / 2;
        if (A[m] <= t) // BUG: should be <
            l = m + 1;
        else
            r = m;
    }
    if (l > 0 && A[l - 1] == t) return l - 1;
    return -1;
}

int bsearch4_faulty_v1(const int *A, int n, int t) {
    int l = 0, r = n;
    int iter = 0;
    while (l < r) {
        if (++iter > MAX_ITERATIONS) return -2;
        int m = l + (r - l) / 2;
        if (A[m] > t) r = m;
        else l = m + 1;
    }
    // BUG: Missing r > 0 check. A[-1] invalid in C.
    if (r <= 0) return -3; 
    if (A[r - 1] == t) return r - 1;
    return -1;
}

int bsearch5_faulty_v1(const int *A, int n, int t) {
    if (n == 0) return -1;
    int l = 0, r = n - 1;
    int iter = 0;
    while (l < r) {
        if (++iter > MAX_ITERATIONS) return -2;
        int m = l + (r - l) / 2; // BUG: Floor instead of ceiling
        if (A[m] > t) r = m - 1;
        else l = m; 
    }
    if (l <= r && A[l] == t) return l;
    return -1;
}
