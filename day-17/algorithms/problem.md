# Combination Sum

| Field | Value |
|---|---|
| Day | `day-17` |
| Track | `algorithms` |
| Topic | `15-backtracking` — see `resources/topics/` |
| Difficulty | Medium |
| Platform | LeetCode |
| URL | https://leetcode.com/problems/combination-sum/ |

## Problem summary

Given distinct positive `candidates` and a `target`, return every unique
multiset of candidates whose values sum to `target`, where each candidate may
be used **unlimited** times. The two ideas that make it correct and finite are:
reuse the current index when recursing (so a value can repeat), and never step
back to an earlier index (so `[2,3]` and `[3,2]` are the same combination and
only one is generated). Sorting the candidates adds a pruning break.

### Input

- `candidates: list[int]` — distinct integers,
  `1 <= len(candidates) <= 30`, `2 <= candidates[i] <= 40`.
- `target: int` — `1 <= target <= 40`.

### Output

- `list[list[int]]` — each inner list is a non-decreasing combination summing
  to `target`; combinations may appear in any order. `[]` if none exist.

## Approach

1. Sort a **copy** of `candidates` (the caller's list stays untouched); this
   makes equal prefixes contiguous and enables the pruning break.
2. `backtrack(start, remaining)`:
   - if `remaining == 0`, record `path[:]` and return;
   - for every `index` from `start` to the end:
     - if `ordered[index] > remaining`, `break` — the list is sorted, so every
       later value is also too large;
     - append `ordered[index]`, call `backtrack(index, remaining - value)`
       with the **same** index, then pop.
3. Start with `backtrack(0, target)` and return the results.

Using `index` (not `index + 1`) is the "unlimited reuse" decision; tying the
loop's lower bound to `start` is the "no reordering" decision.

## Why this approach works

**Invariant (one sentence):** every call receives a `path` whose indices are
non-decreasing and whose values sum to `target - remaining`, and it explores
exactly the combinations that extend it with indices `>= start`; at
`remaining == 0` that path is a valid answer.

*Every valid multiset is generated.* Given a multiset of candidates, sort its
values into non-decreasing order. That index sequence is a legal path: each
next index is `>=` the previous (reuse allowed, earlier indices forbidden), and
sums decrease by exactly the appended value. So the search tree contains it.

*Nothing invalid is generated.* The path is only recorded when `remaining`
hits exactly zero, and appends are never allowed to exceed `remaining`
(guarded by the break). So recorded paths sum to `target` and consist only of
candidates.

*No duplicates.* A combination is recorded via one non-decreasing index
sequence, and that sequence is unique for a given multiset (sorted order). Two
different leaves therefore differ in at least one index, hence in a value
count, hence as multisets.

*The break is safe.* If `ordered[index] > remaining`, then for every
`later >= index`, `ordered[later] >= ordered[index] > remaining`; adding any of
them would overshoot a target that only shrinks. Those branches cannot recover,
because values are positive.

*Termination.* Every recursive call decreases `remaining` by at least 1 (the
minimum candidate is positive; zero and negatives are rejected), so depth is
bounded by `target`.

## Complexity

- **Time:** `O(n^(⌊target/min⌋ + 1))` in the loose worst-case bound, where `n`
  is the number of candidates and `min` the smallest one: depth is at most
  `target / min` and each node branches at most `n` ways. The honest statement
  is "proportional to the size of the search tree", which the output itself can
  dominate; the sorting and pruning only reduce constants and dead branches.
- **Space:** `O(target / min)` — path length and recursion depth are both
  bounded by the maximum number of terms in a combination. Output space is
  separate and can be much larger than the recursion.

## Edge cases

- No combination exists (e.g. `[2], 1`) → `[]`.
- Single candidate → only its multiples can reach the target: `[1], 2` →
  `[[1, 1]]`; `[4], 9` → `[]`.
- `target` equal to a candidate → that singleton appears among the results.
- `target = 0` → `[[]]`, the empty combination (platform excludes it, but the
  base case handles it naturally rather than looping forever).
- `target < 0` → `ValueError`; negative targets are outside the problem and
  would make the recursion unbounded.
- A non-positive candidate → `ValueError`; `0` in particular would recurse
  with an unchanged `remaining` forever.
- Candidates already sorted / reverse sorted / shuffled → the internal copy is
  sorted, and the caller's list is asserted unchanged.
- Repeated use of one value → covered by `[2, 2, 2, 2]` for target 8 and by the
  randomized DP comparison.
- Maximum depth → `target / min = 40 / 1 = 40` frames with a candidate `1`,
  far below Python's recursion limit.

## Test cases

| input | expected | why |
|-------|----------|-----|
| `[2, 3, 6, 7]`, 7 | `[[2, 2, 3], [7]]` | statement example, reuse plus pruning |
| `[2, 3, 5]`, 8 | `[[2, 2, 2, 2], [2, 3, 3], [3, 5]]` | statement example with three answers |
| `[2]`, 1 | `[]` | no combination possible |
| `[1]`, 1 | `[[1]]` | target equals the single candidate |
| `[1]`, 2 | `[[1, 1]]` | forced reuse |
| `[4]`, 9 | `[]` | candidate does not divide the target |
| `[2, 4, 6]`, 6 | `[[2, 2, 2], [2, 4], [6]]` | chains of reusable even values |
| `[2, 3]`, 0 | `[[]]` | empty combination |
| `[2, 3]`, −1 | `ValueError` | invalid target |
| `[0, 2]`, 4 | `ValueError` | zero candidate would never terminate |
| `[3, 2, 7]`, 7 | input still `[3, 2, 7]` | sorted copy, no mutation |
| 300 random cases (1–8 candidates, values 1–20, target 1–40) | count equals an unbounded-coin DP | randomized differential check |
| same random cases | every result sums to target, is sorted, uses only candidates, and is unique | structural assertions |

## What I learned

- **Pattern:** the two index decisions encode the two halves of the problem —
  *which* elements (start bound) and *how many* (same-index recursion). Swap
  them and you get either no reuse or permutations of the same combination.
- **Pitfall:** "no duplicates" is not about values, it is about *generation
  order*. Here every multiset has exactly one non-decreasing index sequence,
  so the deduplication is structural; sorting the results and calling `set()`
  would hide the real fix.
- **Differently next time:** validate the count against the DP from the start.
  The DP (`ways[s] += ways[s - value]` per candidate) counts multisets without
  enumerating them, so it catches both missing and duplicated combinations in
  one comparison, before any hand-written example.

**Review date:** 2026-11-27 (1 day) · 2026-12-03 (7 days) · 2026-12-26 (30 days)
