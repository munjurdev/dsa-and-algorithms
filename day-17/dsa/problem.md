# Permutations

| Field | Value |
|---|---|
| Day | `day-17` |
| Track | `dsa` |
| Topic | `15-backtracking` — see `resources/topics/` |
| Difficulty | Medium |
| Platform | LeetCode |
| URL | https://leetcode.com/problems/permutations/ |

## Problem summary

Given `n` distinct integers, return all `n!` orderings of them, in any order.
The structure is the canonical backtracking loop: pick an unused element for
the next position, recurse, then put it back before trying a different pick.
The only non-obvious parts are recording a *copy* of the path at a leaf and
undoing `used[index]` and the path push in the reverse order of how they were
applied.

### Input

- `nums: list[int]` — distinct integers, `1 <= len(nums) <= 6`, values in
  `-10..10`. Duplicates are not part of the problem's domain.

### Output

- `list[list[int]]` — all `n!` permutations, each of length `n`. Any output
  order is accepted by the judge.

## Approach

1. Keep `path` (the permutation being built), `used` (one boolean per input
   index), and `results`.
2. `backtrack()`:
   - if `len(path) == len(nums)`, append **`path[:]`** and return;
   - otherwise, for each index whose `used` flag is false:
     - set `used[index] = True` and `path.append(nums[index])` — *choose*;
     - call `backtrack()` — *explore*;
     - `path.pop()` and `used[index] = False` — *un-choose*.
3. Return `results`.

The tree has depth `n`; each root-to-leaf path is one permutation.

## Written undo trace for `nums = [1, 2]`

| Step | Action | `path` | `used` | `results` |
|---|---|---|---|---|
| 0 | start | `[]` | `[F, F]` | `[]` |
| 1 | choose index 0 (`1`) | `[1]` | `[T, F]` | `[]` |
| 2 | choose index 1 (`2`) | `[1, 2]` | `[T, T]` | `[]` |
| 3 | leaf: record a copy | `[1, 2]` | `[T, T]` | `[[1, 2]]` |
| 4 | un-choose index 1 | `[1]` | `[T, F]` | `[[1, 2]]` |
| 5 | loop exhausted → return | `[1]` | `[T, F]` | `[[1, 2]]` |
| 6 | un-choose index 0 | `[]` | `[F, F]` | `[[1, 2]]` |
| 7 | choose index 1 (`2`) | `[2]` | `[F, T]` | `[[1, 2]]` |
| 8 | choose index 0 (`1`) | `[2, 1]` | `[T, T]` | `[[1, 2]]` |
| 9 | leaf: record a copy | `[2, 1]` | `[T, T]` | `[[1, 2], [2, 1]]` |
| 10 | un-choose index 0 | `[2]` | `[F, T]` | `[[1, 2], [2, 1]]` |
| 11 | loop exhausted → return | `[2]` | `[F, T]` | `[[1, 2], [2, 1]]` |
| 12 | un-choose index 1 | `[]` | `[F, F]` | `[[1, 2], [2, 1]]` |

After step 12 the state is exactly the starting state — that equality is the
check that every choice was undone. If step 6 were missing, `used` would stay
`[T, F]` and the second permutation would never be generated.

## Why this approach works

**Invariant (one sentence):** at every call, `path` contains distinct elements
whose `used` flags are set, and the remaining unused elements are exactly the
ones available to complete positions `len(path)..n-1`.

*Every permutation is produced.* A permutation is an ordered selection of
distinct elements; at each position the loop tries every still-unused element,
so by induction on depth, every such ordered selection has a root-to-leaf path
in the tree.

*Nothing else is produced.* At a leaf the path has `n` distinct elements drawn
from the input, so it is a permutation of the input; no shorter path is
recorded.

*No duplicates.* Since `used` prevents picking an index twice, two different
leaves must differ at the first position where they picked different indices;
distinct indices hold distinct values, so the permutations differ there too.

*Undo is exact.* The choose block changes two pieces of state (`path`, `used`)
and the un-choose block reverses both, so returning from a call restores the
state that existed before it. Recursion therefore explores siblings from an
identical state, which is what makes the search space a tree rather than an
ever-growing list.

## Complexity

- **Time:** `O(n · n!)`. There are `n!` leaves, and each records `path[:]`,
  which copies `n` elements — `Θ(n · n!)` total output work. The internal
  nodes add a smaller `O(n · n!)`-bounded amount, since the total number of
  nodes is `Σ_{k=0}^{n} n!/(n-k)! < e · n!`.
- **Space:** `O(n)` auxiliary — the path (≤ n), the `used` array (n), and the
  call stack (≤ n). The results themselves are `O(n · n!)`, which is
  unavoidable because the answer has that many integers.

## Edge cases

- `n = 1` → `[[x]]`.
- `n = 2` → two permutations; the trace above is exactly this case.
- `n = 6` (platform maximum) → 720 permutations, all distinct.
- Empty input → `[[]]` (the single empty permutation); the platform never sends
  it, but the natural base case produces it rather than crashing.
- Duplicate values in the input → **outside the stated domain**. With
  duplicates this code emits repeated permutations (e.g. `[1, 1]` twice); the
  fix is to sort and skip equal siblings, which is Day 18 material.
- Recording `path` instead of `path[:]` → every result would alias the same
  list and end up empty after the undo steps. The tests assert exact nested
  equality, which catches that immediately.
- Negative values → no value-based logic is used, only index flags, so the
  sign is irrelevant.
- Input mutation → none: the input is only read, never sorted or appended to;
  asserted by comparing a copy after the call.

## Test cases

| input | expected | why |
|-------|----------|-----|
| `[]` | `[[]]` | defensive empty-input base case |
| `[1]` | `[[1]]` | single element |
| `[1, 2]` | `[[1, 2], [2, 1]]` | matches the written trace |
| `[1, 2, 3]` | `itertools.permutations([1, 2, 3])` | 6 outputs in index order |
| `[4, 2, 9]` | input still `[4, 2, 9]` | no mutation |
| 0–6 distinct values from `-5..9` | `itertools.permutations` | randomized differential check |
| sizes `1..6` | all results distinct, each sorted equals input | count and content |
| `[1, 2, 3, 4, 5, 6]` | 720 results | platform maximum |

## What I learned

- **Pattern:** backtracking is a *tree walk with state restoration*, not a
  search for a single answer. The choose/explore/un-choose triple is the whole
  engine; the problem-specific part is only what "choose" changes.
- **Pitfall:** the copy at the leaf. `results.append(path)` is the single most
  common bug here because it looks correct until the first undo pops the
  elements back out. Recording `path[:]` is not defensive style, it is
  semantics.
- **Differently next time:** write the trace table before the code. Step 6 in
  the table (the outer un-choose) is invisible in the output of small cases but
  breaks every subsequent sibling; writing it down proves the loop is balanced
  instead of hoping it is.

**Review date:** 2026-11-27 (1 day) · 2026-12-03 (7 days) · 2026-12-26 (30 days)
