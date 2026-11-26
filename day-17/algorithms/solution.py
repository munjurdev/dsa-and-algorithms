"""
Solution for: Combination Sum
Day:      day-17
Track:    algorithms
Difficulty: Medium

Full write-up (summary, approach, edge cases, tests, review date) lives in
`problem.md` next to this file. Keep only the essentials here.

Approach (one paragraph):
    Sort the candidates, then backtrack over a non-decreasing sequence of
    indices: append `candidates[index]`, recurse with the *same* index (so a
    value may be reused), then pop it before moving on. Recursing with the same
    index instead of restarting from 0 keeps every combination in non-decreasing
    order, which is what prevents the same multiset from being produced in
    several orders. Because the list is sorted, `candidates[index] > remaining`
    means every later candidate is too large as well, so the loop can break.

Time Complexity:  O(n^(target/min + 1)) worst case  # bounded by search-tree size
Space Complexity: O(target/min) recursion and path  # excluding the output
"""

from __future__ import annotations

import random


def combination_sum(candidates: list[int], target: int) -> list[list[int]]:
    """Return every unique multiset of `candidates` that sums to `target`.

    Each candidate may be used any number of times. The input list is not
    mutated (a sorted copy is used internally).

    Args:
        candidates: distinct positive integers, `len(candidates) >= 1`.
        target: the required sum; `target >= 1` on the platform.

    Returns:
        Combinations as non-decreasing lists; `[]` when no combination sums to
        `target`, and `[[]]` for `target == 0` (the empty combination).

    Raises:
        ValueError: if `target < 0` or a candidate is not positive, either of
            which would make termination or the meaning of the sum invalid.
    """
    if target < 0:
        raise ValueError("target must be non-negative")
    if any(value <= 0 for value in candidates):
        raise ValueError("candidates must be positive; 0 would recurse forever")

    ordered = sorted(candidates)
    results: list[list[int]] = []
    path: list[int] = []

    def backtrack(start: int, remaining: int) -> None:
        if remaining == 0:
            results.append(path[:])
            return
        for index in range(start, len(ordered)):
            value = ordered[index]
            if value > remaining:
                break  # sorted input: every later candidate is at least as big
            path.append(value)
            backtrack(index, remaining - value)  # same index: reuse allowed
            path.pop()

    backtrack(0, target)
    return results


def _count_combinations_dp(candidates: list[int], target: int) -> int:
    """Count multisets summing to `target` with an independent unbounded DP.

    Process the candidates one at a time and add `dp[sum - value]`; because
    each candidate is introduced once and in a fixed order, the DP counts each
    multiset exactly once, which is the quantity the backtracking should match.
    """
    ways = [0] * (target + 1)
    ways[0] = 1
    for value in candidates:
        for partial in range(value, target + 1):
            ways[partial] += ways[partial - value]
    return ways[target]


def main() -> None:
    """Run a few checks. Every solution must pass these before you mark it done."""
    # --- Statement examples ----------------------------------------------
    assert combination_sum([2, 3, 6, 7], 7) == [[2, 2, 3], [7]]
    assert combination_sum([2, 3, 5], 8) == [[2, 2, 2, 2], [2, 3, 3], [3, 5]]
    assert combination_sum([2], 1) == []

    # --- Single candidate: only multiples can hit the target --------------
    assert combination_sum([1], 1) == [[1]]
    assert combination_sum([1], 2) == [[1, 1]]
    assert combination_sum([4], 9) == []
    assert combination_sum([2, 4, 6], 6) == [[2, 2, 2], [2, 4], [6]]

    # --- target 0 is the empty combination; negatives are rejected --------
    assert combination_sum([2, 3], 0) == [[]]
    for bad_target in (-1, -10):
        try:
            combination_sum([2, 3], bad_target)
        except ValueError:
            pass
        else:  # pragma: no cover - only runs if the guard is missing
            raise AssertionError("negative target must be rejected")

    # --- A zero candidate would recurse with no progress -------------------
    try:
        combination_sum([0, 2], 4)
    except ValueError:
        pass
    else:  # pragma: no cover - only runs if the guard is missing
        raise AssertionError("candidate 0 must be rejected")

    # --- The input list is not mutated, even when it is not sorted ---------
    candidates = [3, 2, 7]
    copy_of_candidates = list(candidates)
    combination_sum(candidates, 7)
    assert candidates == copy_of_candidates

    # --- Randomized differential check against the unbounded DP count -----
    rng = random.Random(20261126)
    for _ in range(300):
        size = rng.randint(1, 8)
        values = rng.sample(range(1, 21), size)
        wanted = rng.randint(1, 40)

        results = combination_sum(values, wanted)
        assert len(results) == _count_combinations_dp(values, wanted), (
            values,
            wanted,
        )

        # Every returned combination is valid, ordered, and unique.
        assert len({tuple(result) for result in results}) == len(results)
        for result in results:
            assert sum(result) == wanted
            assert result == sorted(result)
            assert all(value in values for value in result)

    print("All tests passed.")


if __name__ == "__main__":
    main()
