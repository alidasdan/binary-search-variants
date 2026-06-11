// SPDX-License-Identifier: MIT
// Copyright (c) 2026 Ali Dasdan. See LICENSE in the repository root.
// =============================================================================
// Binary Search Variants - Formal Verification with Dafny
// =============================================================================
// This file contains Dafny implementations that exactly match the Python
// versions in binary_search_variants.py, using the same variable names
// and algorithm structure.
//
// VERIFICATION SUMMARY:
//   - All 5 main search variants (bsearch1-5) are formally verified
//   - All derived query functions (find_rank, find_pred/succ, find_floor/ceil, find_range)
//   - Both bisect functions (bisect_left, bisect_right) with cardinality proofs
//   - Standard library implementations: C (BSD, glibc), Java, C++
//   - Combined search (bsearch_ultimate) in 3 versions: self-contained,
//     compositional, and count-based — all sharing identical postconditions
//   - 6 faulty implementations that Dafny correctly rejects
//   - Integer overflow bug demonstration and fix
//
// Run verification with:
//   dafny verify binary_search_variants_final.dfy
// =============================================================================

// -----------------------------------------------------------------------------
// CONSTANTS
// -----------------------------------------------------------------------------
// 32-bit signed integer maximum for overflow checking.
// Used to demonstrate the classic overflow bug in midpoint calculation.
const MAX_INT32: int := 2147483647

// -----------------------------------------------------------------------------
// PREDICATE: Sorted Array
// -----------------------------------------------------------------------------
// Defines what it means for an array to be sorted in non-decreasing order.
// This is a precondition for all binary search variants.
predicate Sorted(A: array<int>)
  reads A
{
  forall i, j :: 0 <= i < j < A.Length ==> A[i] <= A[j]
}

// =============================================================================
// HELPER LEMMAS FOR SET CARDINALITY PROOFS
// =============================================================================
// Dafny's verifier needs help connecting index-based reasoning to set
// cardinality. These lemmas bridge that gap.
//
// TRIGGER WARNING FIX:
// Dafny warns about quantifiers like `|set k: int | 0 <= k < n|` because it
// cannot find a good "trigger" for instantiation. The solution is to define
// the set recursively via RangeSet, which Dafny can reason about inductively.
// =============================================================================

// -----------------------------------------------------------------------------
// RangeSet: Recursive definition of {0, 1, ..., n-1}
// -----------------------------------------------------------------------------
// This ghost function defines the set of consecutive integers [0, n) recursively.
// Using a recursive definition instead of a set comprehension avoids trigger
// warnings and allows Dafny to prove cardinality properties by induction.
//
// Examples:
//   RangeSet(0) == {}
//   RangeSet(1) == {0}
//   RangeSet(3) == {0, 1, 2}
ghost function RangeSet(n: int): set<int>
  decreases n
{
  if n <= 0 then {} else RangeSet(n - 1) + {n - 1}
}

// -----------------------------------------------------------------------------
// RangeSetProperties: Proves cardinality and membership for RangeSet
// -----------------------------------------------------------------------------
// This lemma establishes two key properties:
//   1. |RangeSet(n)| == n  (the set has exactly n elements)
//   2. k in RangeSet(n) <==> 0 <= k < n  (membership is equivalent to bounds)
//
// These properties allow us to connect bisect return values (indices) to
// set cardinalities in postconditions like:
//   ensures idx == |set k | 0 <= k < A.Length && A[k] < t|
lemma RangeSetProperties(n: int)
  requires n >= 0
  ensures |RangeSet(n)| == n
  ensures forall k :: k in RangeSet(n) <==> 0 <= k < n
{
  if n == 0 {
    // Base case: RangeSet(0) == {}, |{}| == 0
  } else {
    // Inductive step: RangeSet(n) == RangeSet(n-1) + {n-1}
    // By IH: |RangeSet(n-1)| == n-1
    // Therefore: |RangeSet(n)| == (n-1) + 1 == n
    RangeSetProperties(n - 1);
  }
}

// -----------------------------------------------------------------------------
// SetDifferenceCardinality: |A - B| == |A| - |B| when B ⊆ A
// -----------------------------------------------------------------------------
// This lemma is essential for find_range, which computes:
//   count = bisect_right(b) - bisect_left(a)
//
// We need to prove this equals |{k | a <= A[k] <= b}|, which requires
// showing that set difference preserves the cardinality relationship.
//
// The proof proceeds by induction on |B|:
//   - Base case: B == {} => |A - {}| == |A| == |A| - 0
//   - Inductive: Pick x in B, apply IH to (A - {x}, B - {x})
lemma SetDifferenceCardinality<T>(A: set<T>, B: set<T>)
  requires B <= A  // B is a subset of A
  ensures |A - B| == |A| - |B|
{
  if B == {} {
    // Base case: A - {} == A, and |A| - 0 == |A|
  } else {
    // Inductive step: pick an arbitrary element x from B
    var x :| x in B;
    // Apply IH to smaller sets
    SetDifferenceCardinality(A - {x}, B - {x});
    // Dafny can now conclude |A - B| == |A| - |B|
  }
}

// =============================================================================
// CATEGORY 1: 3-WAY COMPARISON (Equality Check Inside Loop)
// =============================================================================
// These algorithms use three branches: A[m] == t, A[m] < t, A[m] > t
// They return immediately upon finding the target.
// Best for finding ANY matching element (not necessarily first or last).
// =============================================================================

// -----------------------------------------------------------------------------
// Variant 1: Standard Binary Search with [l, r) Convention
// Source: Knuth TAOCP Vol. 3, CMU 15-122, Python/C++ iterator convention
// -----------------------------------------------------------------------------
// Uses left-inclusive, right-exclusive bounds [l, r).
//
// Key Properties:
//   - r is exclusive: valid indices are {l, l+1, ..., r-1}
//   - Loop condition: l < r (search space non-empty)
//   - When A[m] > t: set r = m (not m-1, since r is exclusive)
//   - When A[m] < t: set l = m + 1 (skip past m)
//
// Loop Invariant:
//   - 0 <= l <= r <= n
//   - All elements A[0..l-1] are < t
//   - All elements A[r..n-1] are > t
//
// Returns: Index of t if found, -1 otherwise
method bsearch1(A: array<int>, t: int) returns (idx: int)
  requires Sorted(A)
  requires A.Length <= MAX_INT32
  ensures -1 <= idx < A.Length
  ensures idx != -1 ==> A[idx] == t
  ensures idx == -1 ==> forall k :: 0 <= k < A.Length ==> A[k] != t
{
  var l := 0;
  var r := A.Length;  // r is exclusive

  while l < r
    invariant 0 <= l <= r <= A.Length
    invariant forall k :: 0 <= k < l ==> A[k] < t
    invariant forall k :: r <= k < A.Length ==> A[k] > t
    decreases r - l
  {
    assert l + (r - l) / 2 <= MAX_INT32;  // Overflow check
    var m := l + (r - l) / 2;  // Overflow-safe midpoint
    if A[m] == t {  // Target found
      return m;
    } else if A[m] < t {
      l := m + 1;   // Target in [m+1, r)
    } else {
      r := m;       // Target in [l, m)
    }
  }
  return -1;        // Target not found
}

// -----------------------------------------------------------------------------
// Variant 2: Bentley's Binary Search with [l, r] Convention
// Source: Programming Pearls (1986)
// -----------------------------------------------------------------------------
// Uses both bounds inclusive [l, r].
//
// Key Properties:
//   - Initialize r = n - 1 (inclusive; -1 for empty array)
//   - Loop condition: l <= r (includes equality; empty when l > r)
//   - When A[m] > t: set r = m - 1 (exclude m since r is inclusive)
//   - When A[m] < t: set l = m + 1
//
// Loop Invariant:
//   - 0 <= l and r <= n-1 (with possible l > r for empty interval)
//   - All elements A[0..l-1] are < t
//   - All elements A[r+1..n-1] are > t
//
// Returns: Index of t if found, -1 otherwise
method bsearch2(A: array<int>, t: int) returns (idx: int)
  requires Sorted(A)
  requires A.Length <= MAX_INT32
  ensures -1 <= idx < A.Length
  ensures idx != -1 ==> A[idx] == t
  ensures idx == -1 ==> forall k :: 0 <= k < A.Length ==> A[k] != t
{
  var l := 0;
  var r := A.Length - 1;  // Both bounds inclusive; -1 if empty

  while l <= r
    invariant 0 <= l <= A.Length
    invariant -1 <= r < A.Length
    invariant l <= r + 1
    invariant forall k :: 0 <= k < l ==> A[k] < t
    invariant forall k :: r < k < A.Length ==> A[k] > t
    decreases r - l
  {
    assert l + (r - l) / 2 <= MAX_INT32;  // Overflow check
    var m := l + (r - l) / 2;  // Overflow-safe midpoint
    if A[m] == t {
      return m;
    } else if A[m] < t {
      l := m + 1;
    } else {
      r := m - 1;  // Exclude m: r = m - 1
    }
  }
  return -1;
}

// =============================================================================
// CATEGORY 2: 2-WAY COMPARISON (Equality Check Deferred)
// =============================================================================
// These algorithms use only two branches inside the loop: A[m] < t or A[m] >= t
// (or the reverse). They defer the equality check until AFTER the loop.
// Essential for finding LEFTMOST or RIGHTMOST occurrence.
// Robust when duplicates are present in the array.
// =============================================================================

// -----------------------------------------------------------------------------
// Variant 3: Find Leftmost Match (Lower Bound)
// -----------------------------------------------------------------------------
// Finds the leftmost (first) occurrence of t using [l, r) bounds.
//
// Key Insight:
//   When A[m] == t, we DON'T return immediately.
//   Instead, set r = m to continue searching left for earlier occurrences.
//
// Loop Invariant:
//   - All A[0..l-1] are strictly < t
//   - All A[r..n-1] are >= t
//   - If t exists, its leftmost occurrence is in [l, r)
//
// Post-condition:
//   l is the smallest index where A[l] >= t (insertion point).
//   Must explicitly check if A[l] == t after the loop.
//
// Returns: Index of leftmost t if found, -1 otherwise
method bsearch3(A: array<int>, t: int) returns (idx: int)
  requires Sorted(A)
  requires A.Length <= MAX_INT32
  ensures -1 <= idx < A.Length
  ensures idx != -1 ==> A[idx] == t
  ensures idx != -1 ==> (idx == 0 || A[idx-1] < t)  // Leftmost guarantee
  ensures idx == -1 ==> forall k :: 0 <= k < A.Length ==> A[k] != t
{
  var l := 0;
  var r := A.Length;
  while l < r
    invariant 0 <= l <= r <= A.Length
    invariant forall k :: 0 <= k < l ==> A[k] < t
    invariant forall k :: r <= k < A.Length ==> A[k] >= t
    decreases r - l
  {
    assert l + (r - l) / 2 <= MAX_INT32;  // Overflow check
    var m := l + (r - l) / 2;  // Overflow-safe midpoint
    if A[m] < t {
      l := m + 1;  // Target in [m+1,r)
    } else {     // Even if A[m] == t, keep searching left
      r := m;    // Target in [l,m)  
    }
  }
  // Post-loop: l is insertion point (smallest i where A[i] >= t)
  // Bounds check required before accessing A[l]
  if l < A.Length && A[l] == t {
    return l;    // Target found
  }
  return -1;     // Target not found
}

// -----------------------------------------------------------------------------
// Variant 4: Find Rightmost Match (Upper Bound)
// -----------------------------------------------------------------------------
// Finds the rightmost (last) occurrence of t using [l, r) bounds.
//
// Key Insight:
//   When A[m] == t, we DON'T return immediately.
//   Instead, set l = m + 1 to continue searching right for later occurrences.
//
// Loop Invariant:
//   - All A[0..l-1] are <= t
//   - All A[r..n-1] are strictly > t
//   - If t exists, its rightmost occurrence is in [l, r)
//
// Post-condition:
//   l = r is the smallest index where A[l] > t.
//   The rightmost match (if any) is at index r - 1.
//
// Returns: Index of rightmost t if found, -1 otherwise
method bsearch4(A: array<int>, t: int) returns (idx: int)
  requires Sorted(A)
  requires A.Length <= MAX_INT32
  ensures -1 <= idx < A.Length
  ensures idx != -1 ==> A[idx] == t
  ensures idx != -1 ==> (idx == A.Length - 1 || A[idx+1] > t)  // Rightmost guarantee
  ensures idx == -1 ==> forall k :: 0 <= k < A.Length ==> A[k] != t
{
  var l := 0;
  var r := A.Length;
  while l < r
    invariant 0 <= l <= r <= A.Length
    invariant forall k :: 0 <= k < l ==> A[k] <= t
    invariant forall k :: r <= k < A.Length ==> A[k] > t
    decreases r - l
  {
    assert l + (r - l) / 2 <= MAX_INT32;  // Overflow check
    var m := l + (r - l) / 2;
    if A[m] > t {
      r := m;
    } else {    // Even if A[m] == t, keep searching right
      l := m + 1;  // Target in [m+1,r)
    }
  }
  // Post-loop: r is insertion point (smallest i where A[i] > t)
  // Check element just before r
  if r > 0 && A[r - 1] == t {
    return r - 1;    // Target found
  }
  return -1;    // Target not found
}

// -----------------------------------------------------------------------------
// Variant 5: Bottenbruch's Algorithm (Deferred Equality with Ceiling)
// Source: Bottenbruch (1962), Wikipedia
// -----------------------------------------------------------------------------
// Uses [l, r] bounds but loop condition l < r (not l <= r).
// Always returns the RIGHTMOST match when duplicates exist.
//
// CRITICAL: Uses CEILING midpoint to avoid infinite loop.
//   m = l + ceil((r - l) / 2), computed in integer arithmetic as
//   l + (r - l + 1) / 2 (Dafny's / on non-negative ints is floor division)
//
// Why ceiling is necessary:
//   With floor, when r - l = 1 and we set l = m:
//     m = l + floor(1/2) = l, so l stays at l (no progress!)
//   With ceiling:
//     m = l + ceil(1/2) = l + 1, ensuring progress
//
// Loop Invariant:
//   - 0 <= l <= r <= n-1
//   - If t exists, it is in A[l..r]
//   - All A[0..l-1] are <= t
//   - All A[r+1..n-1] are > t
//
// Advantage: Only ONE comparison per iteration inside loop.
//
// Returns: Index of rightmost t if found, -1 otherwise
method bsearch5(A: array<int>, t: int) returns (idx: int)
  requires Sorted(A)
  requires A.Length <= MAX_INT32
  ensures -1 <= idx < A.Length
  ensures idx != -1 ==> A[idx] == t
  ensures idx == -1 ==> forall k :: 0 <= k < A.Length ==> A[k] != t
{
  if A.Length == 0 {
    return -1;  // Invariant requires l <= r; empty array gives r = -1
  }
  var l := 0;
  var r := A.Length - 1;
  while l < r
    invariant 0 <= l <= r <= A.Length - 1
    invariant (exists k :: 0 <= k < A.Length && A[k] == t) 
              ==> (exists k :: l <= k <= r && A[k] == t)
    invariant forall k :: r < k < A.Length ==> A[k] > t
    invariant forall k :: 0 <= k < l ==> A[k] <= t
    decreases r - l
  {
    assert l + (r - l + 1) / 2 <= MAX_INT32;  // Overflow check (ceiling)
    var m := l + (r - l + 1) / 2;  // CEILING division, not floor!
    if A[m] > t {
      r := m - 1;   // Target in [l,m-1]
    } else {     // l can stay at m (no +1)
      l := m;       // Target in [m,r]
    }
  }
  // Post-loop: l == r if A is not empty
  if l <= r && A[l] == t {
    return l;    // Target found
  }
  return -1;     // Target not found
}

// =============================================================================
// BISECT FUNCTIONS (Insertion Points)
// =============================================================================
// These return INSERTION POINTS, not match indices.
// They are the foundation for all derived query functions.
//
// bisect_left:  insertion point is BEFORE any existing entries of t
// bisect_right: insertion point is AFTER any existing entries of t
//
// These match Python's bisect module with variable mapping:
//   a -> A, x -> t, lo -> l, hi -> r, mid -> m
// =============================================================================

// -----------------------------------------------------------------------------
// bisect_left: Find leftmost insertion point
// -----------------------------------------------------------------------------
// Returns the smallest index i such that A[i] >= t (or A.Length if all < t).
// Equivalent to Python's bisect.bisect_left().
//
// Semantics:
//   - All elements in A[0..i) are < t
//   - All elements in A[i..n) are >= t
//   - If t exists, insertion point is BEFORE (left of) existing entries
//
// The cardinality postcondition proves:
//   idx == |{k | 0 <= k < A.Length && A[k] < t}|
// This is essential for find_rank and find_range.
//
// Returns: Insertion point in [0, A.Length]
method bisect_left(A: array<int>, t: int) returns (idx: int)
  requires Sorted(A)
  requires A.Length <= MAX_INT32
  ensures 0 <= idx <= A.Length
  ensures forall k :: 0 <= k < idx ==> A[k] < t
  ensures forall k :: idx <= k < A.Length ==> A[k] >= t
  ensures idx == |set k | 0 <= k < A.Length && A[k] < t|  // Cardinality proof
{
  var l := 0;
  var r := A.Length;

  while l < r
    invariant 0 <= l <= r <= A.Length
    invariant forall k :: 0 <= k < l ==> A[k] < t
    invariant forall k :: r <= k < A.Length ==> A[k] >= t
    decreases r - l
  {
    assert l + (r - l) / 2 <= MAX_INT32;  // Overflow check
    var m := l + (r - l) / 2;
    if A[m] < t {
      l := m + 1;
    } else {
      r := m;
    }
  }
  
  // Proof block: Connect the index l to set cardinality
  // The set of indices where A[k] < t is exactly {0, 1, ..., l-1}
  var s := set k | 0 <= k < A.Length && A[k] < t;
  assert forall k :: 0 <= k < l ==> k in s;      // All k < l are in s
  assert forall k :: l <= k < A.Length ==> k !in s;  // All k >= l are not in s
  
  // Use RangeSet to prove |s| == l without trigger warnings
  RangeSetProperties(l);
  assert s == RangeSet(l);  // s is exactly {0, 1, ..., l-1}
  
  return l;
}

// -----------------------------------------------------------------------------
// bisect_right: Find rightmost insertion point
// -----------------------------------------------------------------------------
// Returns the smallest index i such that A[i] > t (or A.Length if all <= t).
// Equivalent to Python's bisect.bisect_right().
//
// Semantics:
//   - All elements in A[0..i) are <= t
//   - All elements in A[i..n) are > t
//   - If t exists, insertion point is AFTER (right of) existing entries
//
// The cardinality postcondition proves:
//   idx == |{k | 0 <= k < A.Length && A[k] <= t}|
// This is essential for find_range.
//
// Returns: Insertion point in [0, A.Length]
method bisect_right(A: array<int>, t: int) returns (idx: int)
  requires Sorted(A)
  requires A.Length <= MAX_INT32
  ensures 0 <= idx <= A.Length
  ensures forall k :: 0 <= k < idx ==> A[k] <= t
  ensures forall k :: idx <= k < A.Length ==> A[k] > t
  ensures idx == |set k | 0 <= k < A.Length && A[k] <= t|  // Cardinality proof
{
  var l := 0;
  var r := A.Length;

  while l < r
    invariant 0 <= l <= r <= A.Length
    invariant forall k :: 0 <= k < l ==> A[k] <= t
    invariant forall k :: r <= k < A.Length ==> A[k] > t
    decreases r - l
  {
    assert l + (r - l) / 2 <= MAX_INT32;  // Overflow check
    var m := l + (r - l) / 2;
    if A[m] > t {
      r := m;
    } else {
      l := m + 1;
    }
  }

  // Proof block: Connect the index l to set cardinality
  var s := set k | 0 <= k < A.Length && A[k] <= t;
  assert forall k :: 0 <= k < l ==> k in s;
  assert forall k :: l <= k < A.Length ==> k !in s;

  // Use RangeSet to prove |s| == l without trigger warnings
  RangeSetProperties(l);
  assert s == RangeSet(l);

  return l;
}

// =============================================================================
// DERIVED QUERY FUNCTIONS
// =============================================================================
// These functions build on bisect_left/bisect_right to answer common queries.
// All provide O(log n) query time on sorted arrays.
// =============================================================================

// -----------------------------------------------------------------------------
// find_rank: Count elements strictly less than t
// -----------------------------------------------------------------------------
// The rank of a value t is the number of elements strictly less than t.
// This is exactly what bisect_left returns.
//
// Returns: Count in [0, A.Length]
method find_rank(A: array<int>, t: int) returns (count: int)
  requires Sorted(A)
  requires A.Length <= MAX_INT32
  ensures 0 <= count <= A.Length
  ensures count == |set k | 0 <= k < A.Length && A[k] < t|
{
  count := bisect_left(A, t);
}

// -----------------------------------------------------------------------------
// find_pred_strict: Find strict predecessor (largest element < t)
// -----------------------------------------------------------------------------
// Returns the index of the largest element strictly less than t.
// If rank(t) = r, then the strict predecessor is at index r - 1 (if r > 0).
//
// Returns: Index of largest element < t, or -1 if all elements >= t
method find_pred_strict(A: array<int>, t: int) returns (idx: int)
  requires Sorted(A)
  requires A.Length <= MAX_INT32
  ensures -1 <= idx < A.Length
  ensures idx != -1 ==> A[idx] < t
  ensures idx != -1 ==> (idx == A.Length - 1 || A[idx + 1] >= t)
  ensures idx == -1 ==> forall k :: 0 <= k < A.Length ==> A[k] >= t
{
  var i := bisect_left(A, t);
  if i > 0 {
    return i - 1;
  }
  return -1;
}

// -----------------------------------------------------------------------------
// find_floor: Find floor (largest element <= t)
// -----------------------------------------------------------------------------
// Returns the index of the largest element less than or equal to t.
// This uses bisect_right because we want to include elements equal to t.
//
// Returns: Index of largest element <= t, or -1 if all elements > t
method find_floor(A: array<int>, t: int) returns (idx: int)
  requires Sorted(A)
  requires A.Length <= MAX_INT32
  ensures -1 <= idx < A.Length
  ensures idx != -1 ==> A[idx] <= t
  ensures idx != -1 ==> (idx == A.Length - 1 || A[idx + 1] > t)
  ensures idx == -1 ==> forall k :: 0 <= k < A.Length ==> A[k] > t
{
  var i := bisect_right(A, t);
  if i > 0 {
    return i - 1;
  }
  return -1;
}

// -----------------------------------------------------------------------------
// find_succ_strict: Find strict successor (smallest element > t)
// -----------------------------------------------------------------------------
// Returns the index of the smallest element strictly greater than t.
// This is the element at the insertion point returned by bisect_right.
//
// Returns: Index of smallest element > t, or -1 if all elements <= t
method find_succ_strict(A: array<int>, t: int) returns (idx: int)
  requires Sorted(A)
  requires A.Length <= MAX_INT32
  ensures -1 <= idx < A.Length
  ensures idx != -1 ==> A[idx] > t
  ensures idx != -1 ==> (idx == 0 || A[idx - 1] <= t)
  ensures idx == -1 ==> forall k :: 0 <= k < A.Length ==> A[k] <= t
{
  var i := bisect_right(A, t);
  if i < A.Length {
    return i;
  }
  return -1;
}

// -----------------------------------------------------------------------------
// find_ceil: Find ceiling (smallest element >= t)
// -----------------------------------------------------------------------------
// Returns the index of the smallest element greater than or equal to t.
// This uses bisect_left because we want to include elements equal to t.
//
// Returns: Index of smallest element >= t, or -1 if all elements < t
method find_ceil(A: array<int>, t: int) returns (idx: int)
  requires Sorted(A)
  requires A.Length <= MAX_INT32
  ensures -1 <= idx < A.Length
  ensures idx != -1 ==> A[idx] >= t
  ensures idx != -1 ==> (idx == 0 || A[idx - 1] < t)
  ensures idx == -1 ==> forall k :: 0 <= k < A.Length ==> A[k] < t
{
  var i := bisect_left(A, t);
  if i < A.Length {
    return i;
  }
  return -1;
}

// -----------------------------------------------------------------------------
// find_range: Count elements in closed interval [a, b]
// -----------------------------------------------------------------------------
// Returns the number of elements x where a <= x <= b.
// Combines bisect_left and bisect_right:
//   count = bisect_right(b) - bisect_left(a)
//
// The proof uses SetDifferenceCardinality to show:
//   |{k | a <= A[k] <= b}| == |{k | A[k] <= b}| - |{k | A[k] < a}|
//
// Returns: Count in [0, A.Length]
method find_range(A: array<int>, a: int, b: int) returns (count: int)
  requires Sorted(A)
  requires A.Length <= MAX_INT32
  ensures 0 <= count <= A.Length
  ensures count == |set k | 0 <= k < A.Length && a <= A[k] <= b|
{
  var left := bisect_left(A, a);
  var right := bisect_right(A, b);
  
  // Define the sets for the proof
  var S_range := set k | 0 <= k < A.Length && a <= A[k] <= b;
  var S_left  := set k | 0 <= k < A.Length && A[k] < a;
  var S_right := set k | 0 <= k < A.Length && A[k] <= b;

  // Handle edge case: if left > right, the range is empty
  // This can happen when a > b, or when no elements fall in [a, b]
  if left > right {
      assert forall k :: k in S_range ==> false;
      assert S_range == {};
      return 0;
  }

  count := right - left;

  // Proof block: Show count == |S_range|
  // Step 1: Prove S_left <= S_right (subset relationship)
  assert forall k :: k in S_left ==> k < left;
  assert forall k :: 0 <= k < right ==> k in S_right;
  assert forall k :: k in S_left ==> k in S_right;
  assert S_left <= S_right;
  
  // Step 2: Prove S_range == S_right - S_left
  // An element is in [a, b] iff it's <= b but not < a
  assert S_range == S_right - S_left;
  
  // Step 3: Use SetDifferenceCardinality lemma
  SetDifferenceCardinality(S_right, S_left);
  // Now: |S_range| == |S_right| - |S_left|
  
  // Step 4: Connect set cardinalities to indices using RangeSet
  RangeSetProperties(right);
  RangeSetProperties(left);
  assert S_right == RangeSet(right);  // |S_right| == right
  assert S_left  == RangeSet(left);   // |S_left| == left
  // Therefore: |S_range| == right - left == count
}

// =============================================================================
// C STANDARD LIBRARY STYLE IMPLEMENTATIONS
// =============================================================================

// -----------------------------------------------------------------------------
// glibc-style bsearch with [l, r) bounds
// -----------------------------------------------------------------------------
// Mirrors the GNU C Library's bsearch() (bits/stdlib-bsearch.h), which uses
// the standard half-open interval. (GCC's own libiberty bsearch.c is the
// BSD-derived limit-based variant; identifier bsearch_gcc kept for
// consistency with the paper and Python code.)
// C library variable mapping: key -> t, base -> A, nmemb -> n, l -> l, u -> r
// Essentially identical to bsearch1.
//
// Returns: Index of any matching element, or -1 if not found
method bsearch_gcc(A: array<int>, t: int) returns (idx: int)
  requires Sorted(A)
  requires A.Length <= MAX_INT32
  ensures -1 <= idx < A.Length
  ensures idx != -1 ==> A[idx] == t
  ensures idx == -1 ==> forall k :: 0 <= k < A.Length ==> A[k] != t
{
  var l := 0;
  var r := A.Length;   // r exclusive

  while l < r
    invariant 0 <= l <= r <= A.Length
    invariant forall k :: 0 <= k < l ==> A[k] < t
    invariant forall k :: r <= k < A.Length ==> A[k] > t
    decreases r - l
  {
    assert l + (r - l) / 2 <= MAX_INT32;  // Overflow check
    var m := l + (r - l) / 2;
    if A[m] < t {
      l := m + 1;      // Target in [m+1,r) 
    } else if A[m] > t {
      r := m;          // Target in [l,m)
    } else {
      return m;        // Target found
    }
  }
  return -1;           // Target not found
}

// -----------------------------------------------------------------------------
// BSD-style bsearch with limit-based iteration
// -----------------------------------------------------------------------------
// Mirrors Apple's libc bsearch() implementation which uses a 'lim'
// variable to track the remaining search space size instead of explicit
// left/right bounds.
//
// C library mapping: key -> t, base -> l (as index), nmemb -> n, p -> m
//
// Loop Invariant:
//   - lim is the number of elements remaining to search
//   - If t exists, it is within A[l..l+lim-1]
//   - All elements before current l are < t
//
// Key Insight:
//   The 'lim -= 1' before halving when moving right accounts for
//   the odd/even asymmetry elegantly.
//
// Returns: Index of any matching element, or -1 if not found
method bsearch_bsd(A: array<int>, t: int) returns (idx: int)
  requires Sorted(A)
  requires A.Length <= MAX_INT32
  ensures -1 <= idx < A.Length
  ensures idx != -1 ==> A[idx] == t
  ensures idx == -1 ==> forall k :: 0 <= k < A.Length ==> A[k] != t
{
  var l := 0;           // base: starting index
  var lim := A.Length;  // nmemb: remaining elements

  while lim != 0
    invariant 0 <= l <= A.Length
    invariant 0 <= lim <= A.Length
    invariant l + lim <= A.Length
    invariant forall k :: 0 <= k < l ==> A[k] < t
    invariant forall k :: l + lim <= k < A.Length ==> A[k] > t
    decreases lim
  {
    var m := l + lim / 2;  // p: midpoint (lim / 2 = floor(lim/2))
    if A[m] == t {         // Target found
      return m;
    }
    if A[m] < t {          // key > A[m]: move right
      l := m + 1;          // base = p + 1
      lim := lim - 1;      // Account for skipping m
    }
    lim := lim / 2;        // Halve remaining search space
  }
  return -1;
}

// =============================================================================
// JAVA STANDARD LIBRARY STYLE IMPLEMENTATION
// =============================================================================

// -----------------------------------------------------------------------------
// Java's Arrays.binarySearch (OpenJDK 11)
// -----------------------------------------------------------------------------
// 3-Way comparison with [l, r] inclusive bounds.
// Essentially Bentley's variant (bsearch2).
//
// Distinguishing features of the Java original:
//   - Uses unsigned right shift (>>>) for overflow-safe midpoint:
//     int mid = (low + high) >>> 1
//   - Returns -(insertion_point + 1) when not found, encoding both
//     "not found" and the bisect_left insertion point.
//     Decoding: insertion_point = -(result + 1) = -result - 1
//
// Java variable mapping: a -> A, key -> t, low -> l, high -> r, mid -> m,
//                        fromIndex -> 0, toIndex -> A.Length
//
// Returns: Index of any matching element (>= 0), or -(insertion_point + 1) (< 0)
method bsearch_java(A: array<int>, t: int) returns (idx: int)
  requires Sorted(A)
  requires A.Length <= MAX_INT32
  // Found: non-negative index into a matching element
  ensures idx >= 0 ==> idx < A.Length && A[idx] == t
  // Not found: negative, encoding the bisect_left insertion point
  ensures idx < 0 ==> 0 <= -idx - 1 <= A.Length
  ensures idx < 0 ==> forall k :: 0 <= k < -idx - 1 ==> A[k] < t
  ensures idx < 0 ==> forall k :: -idx - 1 <= k < A.Length ==> A[k] > t
{
  var l := 0;                    // low = fromIndex
  var r := A.Length - 1;         // high = toIndex - 1

  while l <= r
    invariant 0 <= l <= A.Length
    invariant -1 <= r < A.Length
    invariant l <= r + 1
    invariant forall k :: 0 <= k < l ==> A[k] < t
    invariant forall k :: r < k < A.Length ==> A[k] > t
    decreases r - l
  {
    assert l + (r - l) / 2 <= MAX_INT32;  // Overflow check
    var m := l + (r - l) / 2;   // Java: (low + high) >>> 1
    if A[m] < t {
      l := m + 1;
    } else if A[m] > t {
      r := m - 1;
    } else {
      return m;                  // key found
    }
  }
  // At this point: l == r + 1, so A[0..l-1] < t and A[l..n-1] > t
  // l is the bisect_left insertion point; encode as -(l + 1)
  return -(l + 1);
}

// =============================================================================
// C++ STANDARD LIBRARY STYLE IMPLEMENTATION
// =============================================================================

// -----------------------------------------------------------------------------
// C++ STL binary_search using lower_bound (cppreference)
// -----------------------------------------------------------------------------
// 2-Way comparison with count-based iteration.
//
// The core is std::lower_bound, which finds the first element not less
// than t using a count variable to track the remaining search space.
// Then std::binary_search wraps it with an equality check.
//
// Unlike BSD's count-based approach (which is 3-way), this is 2-way
// comparison and finds the LEFTMOST match when duplicates exist.
//
// C++ variable mapping: first -> l, count -> count, step -> step, it -> m,
//                       value -> t
//
// Original C++ binary_search returns bool; here we return index or -1.
//
// Loop Invariant (lower_bound phase):
//   - Search range is A[l..l+count-1]
//   - All A[0..l-1] are < t
//   - All A[l+count..n-1] are >= t
//
// Returns: Index of leftmost matching element, or -1 if not found
method bsearch_cplusplus(A: array<int>, t: int) returns (idx: int)
  requires Sorted(A)
  requires A.Length <= MAX_INT32
  ensures -1 <= idx < A.Length
  ensures idx != -1 ==> A[idx] == t
  ensures idx != -1 ==> (idx == 0 || A[idx-1] < t)  // Leftmost guarantee
  ensures idx == -1 ==> forall k :: 0 <= k < A.Length ==> A[k] != t
{
  // Phase 1: lower_bound - find first element not less than t
  var l := 0;                    // first
  var count := A.Length;         // std::distance(first, last)

  while count > 0
    invariant 0 <= l <= A.Length
    invariant 0 <= count
    invariant l + count <= A.Length
    invariant forall k :: 0 <= k < l ==> A[k] < t
    invariant forall k :: l + count <= k < A.Length ==> A[k] >= t
    decreases count
  {
    var step := count / 2;       // step = count / 2
    var m := l + step;           // it = first; std::advance(it, step)
    if A[m] < t {
      l := m + 1;               // first = ++it
      count := count - step - 1; // count -= step + 1
    } else {
      count := step;             // count = step
    }
  }
  // Phase 2: binary_search - check if lower_bound found the target
  // C++: return (first != last && !(value < *first))
  if l < A.Length && A[l] == t {
    return l;                    // Target found (leftmost)
  }
  return -1;
}

// =============================================================================
// ULTIMATE BINARY SEARCH - COMBINED LEFTMOST/RIGHTMOST WITH INSERTION POINT
// =============================================================================

// -----------------------------------------------------------------------------
// bsearch_ultimate: Combined leftmost/rightmost/insertion point
// -----------------------------------------------------------------------------
// Performs bisect_left followed by a peek at A[bl+1] to detect unique
// matches in O(1). Only falls through to bisect_right when duplicates
// are confirmed. For unique keys, this halves the number of comparisons.
//
// Return convention (via two output parameters):
//   Found (unique):     (i, i)    where i >= 0, A[i] == t
//   Found (duplicates): (l, r)    where 0 <= l < r, A[l..r] all == t
//   Not found:          (-1, j)   where j >= 0 is the bisect_left
//                                 insertion point
//
// Complexity: O(log n) — two binary searches.
method bsearch_ultimate(A: array<int>, t: int) returns (left: int, right: int)
  requires Sorted(A)
  requires A.Length <= MAX_INT32
  // Case 1: Found — left and right are valid indices into matching elements
  ensures left >= 0 ==> 0 <= left <= right < A.Length
  ensures left >= 0 ==> A[left] == t && A[right] == t
  ensures left >= 0 ==> (left == 0 || A[left - 1] < t)           // leftmost
  ensures left >= 0 ==> (right == A.Length - 1 || A[right + 1] > t) // rightmost
  ensures left >= 0 ==> forall k :: left <= k <= right ==> A[k] == t
  // Case 2: Not found — left == -1, right is the bisect_left insertion point
  ensures left == -1 ==> 0 <= right <= A.Length
  ensures left == -1 ==> forall k :: 0 <= k < right ==> A[k] < t
  ensures left == -1 ==> forall k :: right <= k < A.Length ==> A[k] > t
{
  // Phase 1: bisect_left — find leftmost position where A[l] >= t
  var lo := 0;
  var hi := A.Length;
  while lo < hi
    invariant 0 <= lo <= hi <= A.Length
    invariant forall k :: 0 <= k < lo ==> A[k] < t
    invariant forall k :: hi <= k < A.Length ==> A[k] >= t
    decreases hi - lo
  {
    var m := lo + (hi - lo) / 2;
    if A[m] < t {
      lo := m + 1;
    } else {
      hi := m;
    }
  }
  var bl := lo;  // bisect_left insertion point

  // Case 1: Not found
  if bl >= A.Length || A[bl] != t {
    return -1, bl;
  }

  // Case 2: Unique match — peek at A[bl+1] to skip second search
  if bl == A.Length - 1 || A[bl + 1] != t {
    return bl, bl;
  }

  // Case 3: Duplicates confirmed — A[bl] == A[bl+1] == t
  // Start bisect_right from bl + 2 since both bl and bl+1 match
  lo := bl + 2;
  hi := A.Length;
  while lo < hi
    invariant bl + 1 < lo <= hi <= A.Length
    invariant forall k :: bl <= k < lo ==> A[k] <= t
    invariant forall k :: hi <= k < A.Length ==> A[k] > t
    decreases hi - lo
  {
    var m := lo + (hi - lo) / 2;
    if A[m] <= t {
      lo := m + 1;
    } else {
      hi := m;
    }
  }
  // lo is bisect_right; last matching index is lo - 1
  return bl, lo - 1;
}

// -----------------------------------------------------------------------------
// bsearch_ultimate_v2: Compositional via bisect_left and bisect_right
// -----------------------------------------------------------------------------
// Delegates to bisect_left and bisect_right as verified building blocks.
// Same return convention and postconditions as bsearch_ultimate.
method bsearch_ultimate_v2(A: array<int>, t: int) returns (left: int, right: int)
  requires Sorted(A)
  requires A.Length <= MAX_INT32
  ensures left >= 0 ==> 0 <= left <= right < A.Length
  ensures left >= 0 ==> A[left] == t && A[right] == t
  ensures left >= 0 ==> (left == 0 || A[left - 1] < t)
  ensures left >= 0 ==> (right == A.Length - 1 || A[right + 1] > t)
  ensures left >= 0 ==> forall k :: left <= k <= right ==> A[k] == t
  ensures left == -1 ==> 0 <= right <= A.Length
  ensures left == -1 ==> forall k :: 0 <= k < right ==> A[k] < t
  ensures left == -1 ==> forall k :: right <= k < A.Length ==> A[k] > t
{
  var bl := bisect_left(A, t);
  if bl >= A.Length || A[bl] != t {
    return -1, bl;
  }
  var br := bisect_right(A, t);
  return bl, br - 1;
}

// -----------------------------------------------------------------------------
// bsearch_ultimate_v3: Count-based (C++ STL style)
// -----------------------------------------------------------------------------
// Uses count-based iteration where the count variable strictly decreases
// at every step, making termination structurally guaranteed. This is the
// same iteration pattern used by C++ STL lower_bound/upper_bound and
// van den Hoven's monobound binary search.
//
// Same return convention and postconditions as bsearch_ultimate.
method bsearch_ultimate_v3(A: array<int>, t: int) returns (left: int, right: int)
  requires Sorted(A)
  requires A.Length <= MAX_INT32
  ensures left >= 0 ==> 0 <= left <= right < A.Length
  ensures left >= 0 ==> A[left] == t && A[right] == t
  ensures left >= 0 ==> (left == 0 || A[left - 1] < t)
  ensures left >= 0 ==> (right == A.Length - 1 || A[right + 1] > t)
  ensures left >= 0 ==> forall k :: left <= k <= right ==> A[k] == t
  ensures left == -1 ==> 0 <= right <= A.Length
  ensures left == -1 ==> forall k :: 0 <= k < right ==> A[k] < t
  ensures left == -1 ==> forall k :: right <= k < A.Length ==> A[k] > t
{
  // Phase 1: lower_bound (count-based bisect_left)
  var first := 0;
  var count := A.Length;
  while count > 0
    invariant 0 <= first <= A.Length
    invariant 0 <= count <= A.Length
    invariant first + count <= A.Length
    invariant forall k :: 0 <= k < first ==> A[k] < t
    invariant forall k :: first + count <= k < A.Length ==> A[k] >= t
    decreases count
  {
    var step := count / 2;
    var mid := first + step;
    if A[mid] < t {
      first := mid + 1;
      count := count - step - 1;
    } else {
      count := step;
    }
  }
  var bl := first;

  if bl >= A.Length || A[bl] != t {
    return -1, bl;
  }
  if bl == A.Length - 1 || A[bl + 1] != t {
    return bl, bl;
  }

  // Phase 2: upper_bound (count-based bisect_right, from bl + 2)
  first := bl + 2;
  count := A.Length - (bl + 2);
  while count > 0
    invariant bl + 2 <= first <= A.Length
    invariant 0 <= count <= A.Length
    invariant first + count <= A.Length
    invariant forall k :: bl <= k < first ==> A[k] <= t
    invariant forall k :: first + count <= k < A.Length ==> A[k] > t
    decreases count
  {
    var step := count / 2;
    var mid := first + step;
    if A[mid] <= t {
      first := mid + 1;
      count := count - step - 1;
    } else {
      count := step;
    }
  }
  return bl, first - 1;
}

// =============================================================================
// FAULTY IMPLEMENTATIONS (Should fail verification)
// =============================================================================
// These contain common bugs that Dafny correctly detects.
// Each demonstrates a different class of binary search error.
// =============================================================================

// -----------------------------------------------------------------------------
// Faulty Variant 1: Wrong loop condition for [l, r) bounds
// BUG: Uses l <= r with exclusive r (should be l < r)
// -----------------------------------------------------------------------------
// Expected errors:
//   - index out of range (when m == A.Length)
//   - decreases expression might not decrease
method bsearch1_faulty_v1(A: array<int>, t: int) returns (idx: int)
  requires Sorted(A)
  ensures idx != -1 ==> A[idx] == t
  ensures idx == -1 ==> forall k :: 0 <= k < A.Length ==> A[k] != t
{
  var l := 0;
  var r := A.Length;  // r is exclusive
  while l <= r  // BUG: should be l < r
    invariant 0 <= l <= r <= A.Length + 1
    invariant forall k :: 0 <= k < l ==> A[k] < t
    invariant forall k :: r <= k < A.Length ==> A[k] > t
    decreases r - l + 1
  {
    var m := l + (r - l) / 2;
    // ERROR: m can equal A.Length, causing index out of range
    if A[m] == t {
      return m;
    } else if A[m] < t {
      l := m + 1;
    } else {
      r := m;
    }
  }
  return -1;
}

// -----------------------------------------------------------------------------
// Faulty Variant 2: Wrong right-bound update for [l, r] bounds
// BUG: Uses r = m instead of r = m - 1 (causes infinite loop)
// -----------------------------------------------------------------------------
// Expected error: decreases expression might not decrease
method bsearch2_faulty_v1(A: array<int>, t: int) returns (idx: int)
  requires Sorted(A)
  requires A.Length > 0
  ensures idx != -1 ==> A[idx] == t
{
  var l := 0;
  var r := A.Length - 1;
  while l <= r
    invariant 0 <= l <= A.Length
    invariant -1 <= r < A.Length
    decreases r - l
  {
    var m := l + (r - l) / 2;
    if A[m] == t {
      return m;
    } else if A[m] < t {
      l := m + 1;
    } else {
      r := m;  // BUG: should be r := m - 1
    }
  }
  return -1;
}

// -----------------------------------------------------------------------------
// Faulty Variant 3: Missing bounds check before post-loop access
// BUG: Accesses A[l] without checking l < A.Length
// -----------------------------------------------------------------------------
// Expected error: index out of range
method bsearch3_faulty_v1(A: array<int>, t: int) returns (idx: int)
  requires Sorted(A)
  ensures idx != -1 ==> A[idx] == t
{
  var l := 0;
  var r := A.Length;
  while l < r
    invariant 0 <= l <= r <= A.Length
    invariant forall k :: 0 <= k < l ==> A[k] < t
    invariant forall k :: r <= k < A.Length ==> A[k] >= t
    decreases r - l
  {
    var m := l + (r - l) / 2;
    if A[m] < t {
      l := m + 1;
    } else {
      r := m;
    }
  }
  // BUG: No bounds check - will cause error if l == A.Length
  if A[l] == t {
    return l;
  }
  return -1;
}

// -----------------------------------------------------------------------------
// Faulty Variant 5: Floor instead of ceiling midpoint
// BUG: Uses floor division, causes infinite loop when l = m
// -----------------------------------------------------------------------------
// Expected errors:
//   - decreases expression might not decrease
//   - loop invariant violation
method bsearch5_faulty_v1(A: array<int>, t: int) returns (idx: int)
  requires Sorted(A)
  requires A.Length > 0
  ensures idx != -1 ==> A[idx] == t
{
  var l := 0;
  var r := A.Length - 1;
  while l < r
    invariant 0 <= l <= r < A.Length
    decreases r - l
  {
    var m := l + (r - l) / 2;  // BUG: should be (r - l + 1) / 2 for ceiling
    if A[m] > t {
      r := m - 1;
    } else {
      l := m;  // With floor midpoint, this can cause l = m = l (no progress)
    }
  }
  if A[l] == t {
    return l;
  }
  return -1;
}

// -----------------------------------------------------------------------------
// Faulty Variant 3 (Early Return): Returns mid instead of continuing leftward
// BUG: Returns immediately when A[m] == t, may not be leftmost
// -----------------------------------------------------------------------------
// Expected error: postcondition could not be proved (leftmost guarantee)
method bsearch3_faulty_early_return(A: array<int>, t: int) returns (idx: int)
  requires Sorted(A)
  ensures idx != -1 ==> A[idx] == t
  ensures idx != -1 ==> (idx == 0 || A[idx-1] < t)  // Leftmost guarantee
{
  var l := 0;
  var r := A.Length;
  while l < r
    invariant 0 <= l <= r <= A.Length
    decreases r - l
  {
    var m := l + (r - l) / 2;
    if A[m] == t {
      return m;  // BUG: early return, may not be leftmost
    } else if A[m] < t {
      l := m + 1;
    } else {
      r := m;
    }
  }
  return -1;
}

// =============================================================================
// INTEGER OVERFLOW BUG DEMONSTRATION
// =============================================================================
// The famous bug that existed in Java's Arrays.binarySearch for 9 years
// (1997-2006) and in many textbook implementations.
// =============================================================================

// -----------------------------------------------------------------------------
// Faulty: Classic overflow bug in midpoint calculation
// BUG: (l + r) can overflow when l + r > MAX_INT32
// -----------------------------------------------------------------------------
// Expected error: assertion might not hold
method bsearch_overflow_bug(A: array<int>, t: int) returns (idx: int)
  requires Sorted(A)
  requires A.Length <= MAX_INT32
  ensures idx != -1 ==> 0 <= idx < A.Length && A[idx] == t
  ensures idx == -1 ==> forall k :: 0 <= k < A.Length ==> A[k] != t
{
  var l := 0;
  var r := A.Length;
  while l < r
    invariant 0 <= l <= r <= A.Length
    invariant forall k :: 0 <= k < l ==> A[k] < t
    invariant forall k :: r <= k < A.Length ==> A[k] > t
    decreases r - l
  {
    // BUG: This assertion FAILS because l + r can reach ~2 * MAX_INT32
    assert l + r <= MAX_INT32;  // ERROR: assertion might not hold
    var m := (l + r) / 2;  // Overflow when l + r > MAX_INT32!
    if A[m] == t {
      return m;
    } else if A[m] < t {
      l := m + 1;
    } else {
      r := m;
    }
  }
  return -1;
}

// -----------------------------------------------------------------------------
// Fixed: Overflow-safe midpoint calculation
// FIX: l + (r - l) / 2 never overflows because (r - l) <= r <= MAX_INT32
// -----------------------------------------------------------------------------
method bsearch_overflow_fixed(A: array<int>, t: int) returns (idx: int)
  requires Sorted(A)
  requires A.Length <= MAX_INT32
  ensures idx != -1 ==> 0 <= idx < A.Length && A[idx] == t
  ensures idx == -1 ==> forall k :: 0 <= k < A.Length ==> A[k] != t
{
  var l := 0;
  var r := A.Length;
  while l < r
    invariant 0 <= l <= r <= A.Length
    invariant forall k :: 0 <= k < l ==> A[k] < t
    invariant forall k :: r <= k < A.Length ==> A[k] > t
    decreases r - l
  {
    // FIX: This assertion PASSES because (r - l) / 2 <= r <= MAX_INT32
    assert l + (r - l) / 2 <= MAX_INT32;  // Verified!
    var m := l + (r - l) / 2;  // Safe: no overflow possible
    if A[m] == t {
      return m;
    } else if A[m] < t {
      l := m + 1;
    } else {
      r := m;
    }
  }
  return -1;
}
