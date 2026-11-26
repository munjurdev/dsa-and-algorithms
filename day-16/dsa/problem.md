# Climbing Stairs

| Field | Value |
|---|---|
| Day | `day-16` |
| Track | `dsa` |
| Topic | `14-recursion` — see `resources/topics/` |
| Difficulty | Easy |
| Platform | LeetCode |
| URL | https://leetcode.com/problems/climbing-stairs/ |

## Problem summary

You are climbing a staircase of `n` steps. Each move takes either **1** or
**2** steps. Count the distinct sequences of moves that land exactly on step
`n` (order matters, so `1+2` and `2+1` are different). The naive recurrence
branches twice per call and recomputes the same suffixes of the staircase
exponentially often; caching the answer per step collapses that tree to one
computation per step.

### Input

- `n: int` — the number of steps, `1 <= n <= 45`.

### Output

- `int` — the number of distinct move sequences. The largest answer,
  `n = 45`, is `1,836,311,903`, which fits in a signed 32-bit integer.

## Approach

1. **Base cases:** `ways(1) = 1` (only `1`) and `ways(2) = 2` (`1+1`, `2`).
2. **Recursive case:** the last move is either one step from `n-1` or two
   steps from `n-2`, so `ways(n) = ways(n-1) + ways(n-2)`.
3. **Write it plainly first** — that is `climb_stairs_naive`, useful only as a
   correctness oracle and to measure how bad the branching is.
4. **Add a cache** keyed by `n` (`climb_stairs_memo`): before recursing, look
   the step up; after computing, store the result. Each step is then solved
   once and reused by both of its callers.
5. **Read the recurrence upwards instead** (`climb_stairs_bottom_up`): keep
   only `ways(n-2)` and `ways(n-1)` in two variables, so the answer needs no
   table and no recursion at all.

## Why this approach works

**Invariant (one sentence):** `ways(n)` counts exactly the sequences of 1- and
2-steps whose total is `n`, partitioned by their last move.

*The partition is exhaustive and disjoint.* Every valid sequence ends in
either a single step (so its first `n-1` steps sum to `n-1`) or a double step
(so its first `n-2` steps sum to `n-2`). No sequence can do both, so adding the
two counts cannot double-count, and every sequence is counted once.

*Memoization preserves the values and changes only the cost.* The cache is
keyed by the sole argument `n`, and `ways(n)` depends on nothing else, so a
cached value is always the same value the call would recompute. The call tree
is pruned, not altered — which is why the memoized and naive versions agree on
every input where both finish.

*The rolling-window form is the same sum, re-associated.* At each step `k` the
two stored values are `ways(k-2)` and `ways(k-1)`; replacing them with
`ways(k-1)` and `ways(k)` is exactly the recurrence, so the loop invariant is
just the recurrence shifted. The final pair's second element is `ways(n)`.

## Complexity

- **Time:**
  - Naive: `O(2^n)` — two branches per call, depth `n`; the tighter count is
    `Θ(φ^n)` with `φ ≈ 1.618` because the branches overlap. Measured:
    109 calls for `n = 10`, 13,529 for `n = 20`.
  - Memoized and bottom-up: `O(n)` — each of the `n` states is computed with
    one addition, and the cache size after one call is exactly `n`.
- **Space:**
  - Naive: `O(n)` call-stack frames.
  - Memoized: `O(n)` — the cache plus the call stack, both linear.
  - Bottom-up: `O(1)` — two integers, independent of `n`.

## Edge cases

- `n = 1` → `1`; `n = 2` → `2` (the two base cases, not off-by-one `0`/`1`).
- `n = 45` → `1,836,311,903`; no floats are used, so the value is exact and
  no `int` overflow question arises in Python.
- `n = 0` or negative → rejected with `ValueError`; the platform's domain is
  `n >= 1`, and returning `1` for an empty staircase would silently invent a
  convention the problem does not define.
- Deep recursion → the memoized version uses `n <= 45` frames against Python's
  default limit of 1,000, so it is safe, but the bottom-up version removes the
  limit entirely and is the one to reach for if `n` ever grows.
- Naive version at `n = 45` → not run in the tests: it would take on the order
  of `φ^45 ≈ 1.1 × 10^9` calls. The call-count assertions use `n = 10` and
  `n = 20` instead, which is enough to show the exponential growth.
- Repeated calls in one program → the naive version recomputes every time; the
  memoized version in this file takes its cache as an argument, so a fresh
  call without a cache starts clean rather than leaking results between tests.

## Test cases

| input | expected | why |
|-------|----------|-----|
| `1` | `1` | smallest valid staircase |
| `2` | `2` | first case with a choice (`1+1`, `2`) |
| `3` | `3` | `1+1+1`, `1+2`, `2+1` |
| `4` | `5` | recurrence starts to compound |
| `5` | `8` | classic example |
| `10` | `89` | `ways(n) = F(n+1)` cross-check (`F(11) = 89`) |
| `45` | `1836311903` | platform maximum |
| `1..20` all | naive = memo = bottom-up | three formulations agree |
| `0`, `-1` | `ValueError` | input outside the stated domain |
| 10 vs 20, call counters | `109` vs `13529` | naive branching measured, not assumed |
| `45`, cache inspected | `45` entries | each state computed exactly once |

## What I learned

- **Pattern:** a recurrence with two overlapping subproblems is a tree until
  you cache it, and then it is a chain. Recognizing "the same `n` is reached
  by different paths" is the whole signal for memoization, and reading the
  same recurrence from the base upwards gives the `O(1)`-space form.
- **Pitfall:** the base cases are the entire problem. Writing `ways(0) = 1,
  ways(1) = 1` also works, but mixing that convention with `ways(1) = 1,
  ways(2) = 2` produces an off-by-one that still passes `n = 3` and fails
  later. The tests assert `n = 1` and `n = 2` directly for that reason.
- **Differently next time:** assert the cache size (`len(cache) == n`) instead
  of timing the two versions. It proves "one computation per state" exactly,
  in milliseconds, and does not depend on the machine.

**Review date:** 2026-11-27 (1 day) · 2026-12-03 (7 days) · 2026-12-26 (30 days)
