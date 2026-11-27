# N-Queens

| Field | Value |
|---|---|
| Day | `day-18` |
| Track | `algorithms` |
| Topic | `15-backtracking` — see `resources/topics/` |
| Difficulty | Hard |
| Platform | LeetCode |
| URL | https://leetcode.com/problems/n-queens/ |

## Problem summary

Place `n` queens on an `n × n` board so that no two share a row, a column, or a
diagonal, and return every distinct placement. The search places one queen per
row, which removes row conflicts by construction; the remaining work is to prune
columns and both diagonal directions in `O(1)` per candidate. The key
observation is that a "\" diagonal has constant `row - col` and a "/" diagonal
has constant `row + col`, so three sets of integers encode every attack
relationship.

### Input

- `n: int` — board size, `1 <= n <= 9` on the platform.

### Output

- `list[list[str]]` — each board is `n` strings of length `n`, `"Q"` for a queen
  and `"."` for an empty cell. Any solution order is accepted. `[]` when no
  placement exists (`n = 2`, `n = 3`).

## Approach

1. Keep `placement` (`placement[row]` = that row's queen column), plus
   `cols`, `diag` (`row - col`), and `anti` (`row + col`) sets.
2. `backtrack(row)`:
   - if `row == n`, render `placement` into strings and record it;
   - for each `col` in `0..n-1`:
     - **prune** if `col in cols`, `row - col in diag`, or
       `row + col in anti`;
     - otherwise add `col` to all three sets and append it to `placement`;
     - `backtrack(row + 1)`;
     - remove all three entries and pop `placement`.
3. Start with `backtrack(0)`.

**The pruning rule, stated once:** a candidate column is rejected exactly when
one of the three attack relations would be violated; because every previously
placed queen contributes one value to each set, membership is necessary and
sufficient for "safe". Rejecting a column discards its entire subtree, which is
where the factorial search collapses to the known solution counts.

## Why this approach works

**Invariant (one sentence):** on entry to `backtrack(row)`, `placement` holds a
valid placement of one queen in each of rows `0..row-1`, and the three sets
contain exactly the columns and diagonals those queens attack.

*The invariant is maintained.* The loop only chooses columns whose three keys
are absent, so the new queen shares no column or diagonal with any earlier
queen; rows differ by construction. Adding the three keys before recursing makes
the child's sets complete, and reversing exactly those additions restores the
parent's state.

*Every valid placement is found.* Given a valid full placement, its queen in row
0 has a column that is trivially safe at depth 0. Inductively, if the queens in
rows `0..row-1` match a prefix of that placement, then its row-`row` queen is
not attacked by any of them (the placement is valid), so it is not pruned and
the search follows that prefix to the leaf.

*No invalid placement is recorded.* A board is only recorded when it has one
queen in each of `n` rows, and the invariant says no two attack each other.

## Complexity

- **Time:** `O(n!)` worst case. Row 0 tries `n` columns, row 1 at most `n - 1`
  (one column is taken), and so on; pruning only removes branches, so the bound
  is the permutation count. The real counts are far smaller (92 for `n = 8`).
- **Space:** `O(n)` auxiliary — three sets of ≤ n entries, the placement list,
  and ≤ n stack frames. Each recorded board is `O(n^2)`, and the output is
  `O(solutions · n^2)`.

## Edge cases

- `n = 1` → exactly one board, `["Q"]`.
- `n = 2`, `n = 3` → `[]`; the search exhausts a small pruned tree and records
  nothing.
- `n = 0` or negative → `[]`; there is no board, so there is no placement.
- Non-integer input (`4.0`, `"4"`, `True`) → `TypeError`, because board
  dimensions would be ill-defined.
- `n = 9` (platform maximum) → 352 solutions; `O(n)` sets keep each candidate
  check constant-time, so the run stays well under a second.
- Forgetting one un-choose step → later siblings see a phantom attack and lose
  solutions; the known-count tests (`1, 0, 0, 2, 10, 4, 40, 92, 352`) catch any
  such leak.
- Rendering with `"Q" * n` style concatenation → off-by-one row length; the
  board-shape assertion checks every row is exactly `n` characters.
- Symmetries are **not** deduplicated — the problem asks for distinct placements,
  and mirror images are distinct placements.

## Test cases

| input | expected | why |
|-------|----------|-----|
| `1` | `[["Q"]]` | smallest solvable board |
| `2`, `3` | `[]` | no placement exists |
| `4` | 2 boards (the two mirror images) | classic example, exact board strings |
| `5` | 10 boards | first non-trivial count |
| `6` | 4 boards | count is not monotone |
| `7` | 40 boards | known sequence |
| `8` | 92 boards | platform favourite |
| `9` | 352 boards | platform maximum |
| `0`, `-1` | `[]` | degenerate sizes |
| `4.0`, `"4"`, `True`, `None` | `TypeError` | type guard |
| every returned board, `n = 1..8` | passes a from-scratch attack check | independent oracle |

The attack checker re-derives safety by comparing every pair of queens, without
using the sets, so a bug in the diagonal keys cannot hide behind the same keys
in the tests.

## What I learned

- **Pattern:** constraint propagation is just *indexing the constraints*. Two
  diagonal directions become two integers (`row - col`, `row + col`), which
  turns an `O(n)` scan of all placed queens into three set lookups. The pruning
  rule and the invariant are the same statement read in two directions.
- **Pitfall:** the un-choose block must remove exactly the keys that were added.
  A typo such as removing `row + col` from `diag` corrupts the state silently:
  the first few boards still look plausible, and only the counts reveal it.
- **Differently next time:** verify against the known count sequence first, then
  inspect boards. Counting catches state leaks quickly, while eyeballing one
  board cannot distinguish 90 solutions from 92.
- **Next refinement:** the same search with three bit masks (`cols`,
  `diag`, `anti`) replaces set membership with bit tests and is the standard
  interview follow-up; the invariant does not change.

**Review date:** 2026-11-28 (1 day) · 2026-12-04 (7 days) · 2026-12-27 (30 days)
