# Subsets

| Field | Value |
|---|---|
| Day | `day-18` |
| Track | `dsa` |
| Topic | `15-backtracking` — see `resources/topics/` |
| Difficulty | Medium |
| Platform | LeetCode |
| URL | https://leetcode.com/problems/subsets/ |

## Problem summary

Given `n` distinct integers, return all `2^n` subsets, including the empty set
and the full set, in any order. Unlike permutations, the answer is not a fixed
depth: every partial selection is itself a valid subset. The clean way to handle
that is to record the path on entry to every call and then extend it only with
indices *after* the current one, so each subset is generated exactly once.

### Input

- `nums: list[int]` — distinct integers, `1 <= len(nums) <= 10`, values in
  `-10..10`. Duplicates are outside the stated domain.

### Output

- `list[list[int]]` — all subsets, each preserving input order. `[[]]` for an
  empty input (the empty set is its own subset).

## Approach

1. Keep `path` (the subset being built) and `results`.
2. `backtrack(start)`:
   - append `path[:]` — the current selection is a subset at every depth;
   - for each `index` from `start` to `n - 1`:
     - `path.append(nums[index])` — *choose*;
     - `backtrack(index + 1)` — *explore* only strictly later indices;
     - `path.pop()` — *un-choose*.
3. Start with `backtrack(0)`.

**The pruning rule, stated once:** the loop's lower bound `start` forbids
revisiting an earlier index, and `index + 1` forbids reusing the current one.
Both rules together mean a subset can only be built as an increasing sequence of
indices, which is why the tree has `2^n` nodes instead of exploring orderings.

## Why this approach works

**Invariant (one sentence):** at every call, `path` holds
`nums[i0], nums[i1], …, nums[ik]` for a strictly increasing index sequence with
all indices `< start`, and the loop may only append indices `>= start`.

*Every subset is generated.* Take any subset and sort its indices increasingly.
That sequence is exactly one root-to-leaf path: the first index is legal at the
top call, each next index is larger, so each recursion passes a `start` below
it. The call that appends the last index records the subset.

*No subset is generated twice.* Two different index sequences differ at the
first position where their indices differ, so the paths diverge before that
point and can never both lead to the same recorded selection. The restriction
to increasing sequences removes all orderings of the same subset.

*Nothing invalid is generated.* Every recorded `path` is a selection of distinct
input indices, i.e. a subset by definition. Because the input values are
distinct, distinct index sequences also give distinct value lists.

## Complexity

- **Time:** `O(n · 2^n)`. The recursion visits `2^n` nodes (one per subset),
  and each records `path[:]`, an `O(n)` copy; output size alone is `Θ(n · 2^n)`
  in the worst case.
- **Space:** `O(n)` auxiliary — the path (≤ n) and the call stack (≤ n).
  Results add `O(n · 2^n)`, which is unavoidable because that is the answer.

## Edge cases

- Empty input → `[[]]`, matching the `2^0 = 1` subset identity.
- One element → `[[], [x]]`.
- All-negative values → no value-based logic, only index bounds; sign is
  irrelevant.
- `n = 10` (platform maximum) → 1024 subsets, no duplicates.
- Duplicate values → outside the domain. With duplicates this code emits
  repeated subsets; the fix is to sort and skip equal siblings at the same depth
  (`if index > start and nums[index] == nums[index - 1]: continue`), which is
  the subset analogue of Day 17's duplicate-skipping.
- Recording `path` instead of `path[:]` → every result aliases the same list and
  ends up empty after the pops; the exact-equality tests catch it immediately.
- Recursing with `index` instead of `index + 1` → the same index is reused
  forever, so the search never terminates on non-empty input.
- Input mutation → none; the input is only indexed, never sorted or appended to.

## Test cases

| input | expected | why |
|-------|----------|-----|
| `[]` | `[[]]` | empty set is its own subset |
| `[0]` | `[[], [0]]` | falsy value must not be dropped |
| `[1, 2, 3]` | `[[], [1], [1,2], [1,2,3], [1,3], [2], [2,3], [3]]` | statement example, binary-count order |
| `[4, 2, 9]` | input still `[4, 2, 9]` | no mutation |
| 0–10 values from `-9..9` | bit-mask oracle | randomized differential check |
| sizes `0..10` | `2^n` results, all distinct | count and uniqueness |
| `list(range(10))` | 1024 results | platform maximum |

The bit-mask oracle (`mask >> i & 1`) is a deliberately different algorithm: it
enumerates the power set by counting in binary, so agreement between the two is
evidence about the search, not a remembered answer.

## What I learned

- **Pattern:** backtracking does not require a fixed depth. Recording the path
  on entry and growing it from a `start` bound turns the same
  choose/explore/un-choose engine into a generator for a *lattice* of answers
  rather than a set of leaves.
- **Pitfall:** the `index + 1` versus `index` decision is the entire difference
  between "subsets" (no reuse, increasing indices) and "combination sum"
  (unlimited reuse). Getting it wrong does not produce a wrong-looking answer —
  it produces an infinite search or duplicated orderings.
- **Differently next time:** state the loop bound as the pruning rule before
  writing the loop. "Only indices `>= start`, and only `index + 1` from there"
  is a one-line proof that each subset has exactly one path.

**Review date:** 2026-11-28 (1 day) · 2026-12-04 (7 days) · 2026-12-27 (30 days)
