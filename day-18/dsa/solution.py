"""
Solution for: Subsets
Day:      day-18
Track:    dsa
Difficulty: Medium

Full write-up (summary, approach, edge cases, tests, review date) lives in
`problem.md` next to this file. Keep only the essentials here.

Approach (one paragraph):
    Backtrack over a strictly increasing sequence of indices. Every call records
    the current path as a subset *before* extending it, so the empty set and all
    partial selections are captured without a separate "stop here" decision.
    The loop starts at `start`, and the recursive call passes `index + 1`, which
    makes each subset reachable by exactly one increasing index sequence — that
    is the pruning rule: no index may be reused and no earlier index may be
    revisited, so the search tree has 2^n nodes instead of the n! orderings of a
    permutations-style walk.

Time Complexity:  O(n * 2^n)  # 2^n subsets, each copied into the output in O(n)
Space Complexity: O(n) extra (path + call stack), O(n * 2^n) with output
"""

from __future__ import annotations

import random


def subsets(nums: list[int]) -> list[list[int]]:
    """Return every subset of `nums`, each as a list in input order.

    The input is not mutated. Subsets may be returned in any order; this
    implementation emits them in the order that corresponds to binary counting
    over the input indices (the empty subset first).

    Args:
        nums: distinct integers. The platform allows `1 <= len(nums) <= 10`.

    Returns:
        All `2^n` subsets. For an empty input this is `[[]]`, the single empty
        subset — consistent with the n = 0 case of the power set.
    """
    results: list[list[int]] = []
    path: list[int] = []

    def backtrack(start: int) -> None:
        # Record the current selection: it is a valid subset at every depth,
        # not only at a leaf. This is what removes an explicit include/exclude
        # branch pair from the code.
        results.append(path[:])

        for index in range(start, len(nums)):
            path.append(nums[index])      # choose
            backtrack(index + 1)          # explore only strictly later indices
            path.pop()                    # un-choose

    backtrack(0)
    return results


def _subsets_by_bitmask(nums: list[int]) -> list[list[int]]:
    """Independent oracle: enumerate the power set with bit masks.

    Mask `m` selects `nums[i]` exactly when bit `i` is set, so the masks
    `0..2^n-1` generate every subset once. Used only to differential-test the
    backtracking version; it is intentionally a different algorithm.
    """
    return [
        [value for index, value in enumerate(nums) if mask >> index & 1]
        for mask in range(1 << len(nums))
    ]


def main() -> None:
    """Run a few checks. Every solution must pass these before you mark it done."""
    # --- Statement examples ----------------------------------------------
    assert subsets([1, 2, 3]) == [
        [],
        [1],
        [1, 2],
        [1, 2, 3],
        [1, 3],
        [2],
        [2, 3],
        [3],
    ]
    assert subsets([0]) == [[], [0]]

    # --- Empty and single-element inputs ---------------------------------
    assert subsets([]) == [[]]           # the empty set is its own subset
    assert len(subsets([7])) == 2

    # --- Count, uniqueness, and content -----------------------------------
    for size in range(0, 11):
        numbers = list(range(-5, -5 + size))
        results = subsets(numbers)
        assert len(results) == 1 << size, size
        assert len({tuple(result) for result in results}) == len(results)

        seen = set(numbers)
        for result in results:
            # Every element comes from the input, with no repeats.
            assert len(set(result)) == len(result)
            assert all(value in seen for value in result)

    # --- No mutation of the caller's list ---------------------------------
    original = [4, 2, 9]
    copy_of_original = list(original)
    subsets(original)
    assert original == copy_of_original

    # --- Randomized differential check against bit-mask enumeration -------
    rng = random.Random(20261127)
    for _ in range(200):
        size = rng.randint(0, 10)
        numbers = rng.sample(range(-9, 10), size)
        expected = _subsets_by_bitmask(numbers)
        assert sorted(subsets(numbers)) == sorted(expected), numbers

    # --- Platform maximum: 2^10 subsets -----------------------------------
    assert len(subsets(list(range(10)))) == 1024

    print("All tests passed.")


if __name__ == "__main__":
    main()
