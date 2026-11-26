# Recursive merge sort vs `sorted()`

| Field | Value |
|---|---|
| Day | `day-16` |
| Track | `algorithms` |
| Topic | `14-recursion` — see `resources/topics/` |
| Difficulty | Medium |
| Platform | Self-made exercise |
| URL | _none — practice exercise, not a platform problem_ |

## Problem summary

Implement merge sort **recursively**: split the list at the midpoint, sort each
half the same way, then merge the two sorted halves. Then check the result
against Python's built-in `sorted()` on fixed and randomized inputs, confirm the
sort is stable, and measure how the number of key comparisons grows with `n` —
the point is that a correct output is not enough evidence for an `O(n log n)`
claim.

### Input

- `items: Sequence[T]` — any sequence whose elements are mutually comparable
  (integers, strings, tuples); length `0..10⁵`. The input must not be mutated.
- Optional `comparisons: list[int]` — a one-element counter used by the tests.

### Output

- `list[T]` — a new list containing the same elements in ascending order.
- If a counter was supplied, it holds the total number of key comparisons made
  by that call.

## Approach

1. **Base case:** a list of length 0 or 1 is already sorted — return a copy of
   it, so the caller never receives a view into the input.
2. **Divide:** `middle = len(items) // 2`; recursively sort
   `items[:middle]` and `items[middle:]`.
3. **Merge:** walk both sorted halves with two indices, always appending the
   smaller front element and advancing that half's index. On a tie, take from
   the **left** half.
4. **Drain:** when one half is exhausted, extend with the untouched remainder
   of the other. Those elements are already in order and larger than
   everything emitted so far, so no further comparisons are needed.
5. **Verify:** compare against `sorted()` on 500 random arrays, check stability
   with `(key, tag)` tuples, and count comparisons at `n = 1000, 2000, 4000,
   8000`.

## Why this approach works

**Invariant (one sentence):** after `merge_sort(items)` returns, the result is
a permutation of `items` in ascending order, and equal elements appear in their
original relative order.

*Sorting by induction.* The two recursive calls return sorted halves by the
induction hypothesis. During the merge, the smallest remaining element of the
whole input is necessarily at the front of one of the two halves (each half is
sorted, and every element is in exactly one half). Appending that element is
therefore safe: nothing smaller exists, so the output prefix is sorted and the
remaining suffix still consists of the two sorted halves.

*Stability.* When `left[i] == right[j]`, the left element came earlier in the
original sequence, and `<=` chooses it. Equal keys can therefore never swap
order, which is exactly the definition of a stable sort.

*Termination and no data loss.* Every recursive call is on a strictly shorter
sequence, and the merge consumes each input element exactly once, so the
recursion terminates and the output has the same length as the input.

*The comparison count is structural.* Only the `<=` test is counted; appending
the leftover tail involves no key comparisons. The count is therefore a fair
measure of the algorithm's work and can be compared across sizes without
timing noise.

## Complexity

- **Time:** `O(n log n)`. The recurrence is `T(n) = 2·T(n/2) + Θ(n)` — two
  half-size sorts plus a linear merge — and the master theorem (case 2) gives
  `Θ(n log n)`. Measured comparison counts (random data, seed `20261126`):

  | `n` | comparisons | per element |
  |---|---|---|
  | 1,000 | 8,715 | 8.72 |
  | 2,000 | 19,347 | 9.67 |
  | 4,000 | 42,821 | 10.71 |
  | 8,000 | 93,565 | 11.70 |

  Doubling `n` multiplies the work by ~2.2, not ~4, and the per-element count
  rises by about one comparison per doubling — one extra merge level. A
  quadratic sort would show a per-element count that doubles instead.
- **Space:** `O(n)`. Slicing creates new lists on the way down; along one
  root-to-leaf path the live slices total `n/2 + n/4 + … < n`, and a single
  merge buffer adds at most `n`, so the peak is linear. The call stack is
  `O(log n)`, which is dominated by the buffers. (A production version would
  merge into one shared auxiliary array to avoid the repeated slicing.)

## Edge cases

- Empty input → `[]`; single element → a one-element copy.
- Already sorted → still `O(n log n)`; merge sort does not detect sortedness,
  unlike insertion sort or Timsort.
- Reverse sorted → `O(n log n)`, not the `O(n²)` of quicksort's worst pivot
  choice; merge sort's split always halves the input.
- All elements equal → every merge takes the left half first, preserving input
  order; the comparison count stays `~n log n` rather than dropping.
- Duplicates and negatives → handled by ordinary comparison; no sentinel such
  as `0` or `float("inf")` is used, so values outside the test range still
  sort correctly.
- Tuples / strings → the solution is generic over comparable types; the
  stability test relies on tuple comparison being lexicographic.
- Maximum size → recursion depth is `⌈log₂ n⌉ ≈ 17` for `n = 10⁵`, far below
  Python's limit, unlike a naive recursive traversal of a list by index.
- Input mutation → asserted: the original list is unchanged after sorting.

## Test cases

| input | expected | why |
|-------|----------|-----|
| `[]` | `[]` | empty input |
| `[7]` | `[7]` | base case |
| `[3, 1, 2]` | `[1, 2, 3]` | general case |
| `[1, 2, 3, 4]` | unchanged | already sorted |
| `[4, 3, 2, 1]` | `[1, 2, 3, 4]` | reverse sorted |
| `[5, 1, 5, 1, 5]` | `[1, 1, 5, 5, 5]` | duplicates |
| `[0, -3, 2, -3, 0]` | `[-3, -3, 0, 0, 2]` | negatives and duplicates |
| `[4, 2, 9, 1]`, input inspected | input still `[4, 2, 9, 1]` | no mutation |
| 500 random arrays (size 0–100, values −50..50) | `sorted(...)` | randomized differential check |
| `[(1,"a"), (0,"b"), (1,"c"), (0,"d"), (1,"e")]` | `[(0,"b"), (0,"d"), (1,"a"), (1,"c"), (1,"e")]` | stability on equal keys |
| `n = 1000, 2000, 4000, 8000` with a counter | growth ratio `< 2.5` per doubling | `n log n`, not `n²` |
| same, counter bound | `count < 2·n·log₂ n` | measured work stays inside the derived bound |

## What I learned

- **Pattern:** divide-and-conquer is two independent beliefs — the recursive
  calls are correct (induction), and the combine step is correct (the minimum
  of two sorted lists is at a front). Merge sort is the cleanest place to see
  that the combine step alone determines stability.
- **Pitfall:** returning `items` directly for length ≤ 1 aliases the caller's
  list; a one-element list is immutable in effect but the same object, and a
  later `append` by the caller would corrupt the "sorted" result. Returning
  `list(items)` keeps the function pure.
- **Differently next time:** count comparisons from the start. Without the
  counter, "it passes `sorted()`" says nothing about the complexity, and the
  measured 2.2× per doubling is the evidence that separates `n log n` from the
  accidental `n²` that repeated `list.pop(0)` or slicing inside a loop
  produces.

**Review date:** 2026-11-27 (1 day) · 2026-12-03 (7 days) · 2026-12-26 (30 days)
