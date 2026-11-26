"""
Solution for: Permutations
Day:      day-17
Track:    dsa
Difficulty: Medium

Full write-up (summary, approach, edge cases, tests, review date) lives in
`problem.md` next to this file. Keep only the essentials here.

Approach (one paragraph):
    Build permutations one position at a time: mark an unused element as used,
    append it to the current path, recurse to fill the next position, then
    un-mark it and pop it before trying the next element. The path is a
    complete permutation exactly when its length reaches n, and at that point a
    *copy* is recorded so later undo steps cannot mutate the result. Every
    element occupies each position exactly once, which produces all n! orders
    with no duplicates because the inputs are distinct.

Time Complexity:  O(n * n!)  # n! leaves, each recorded in O(n) for the copy
Space Complexity: O(n) extra (path + used + call stack), O(n * n!) with output
"""

from __future__ import annotations

import itertools
import random


def permute(nums: list[int]) -> list[list[int]]:
    """Return every ordering of `nums` (the input is not mutated).

    Args:
        nums: distinct integers; the platform allows `1 <= len(nums) <= 6`.

    Returns:
        A list of all `n!` permutations. For an empty input this is `[[]]`,
        the single empty permutation — the natural base case, though the
        platform never sends it.
    """
    results: list[list[int]] = []
    path: list[int] = []
    used = [False] * len(nums)

    def backtrack() -> None:
        if len(path) == len(nums):
            results.append(path[:])  # copy: `path` keeps changing afterwards
            return
        for index, value in enumerate(nums):
            if used[index]:
                continue
            # --- choose --------------------------------------------------
            used[index] = True
            path.append(value)

            # --- explore -------------------------------------------------
            backtrack()

            # --- un-choose (the step that makes it backtracking) ---------
            path.pop()
            used[index] = False

    backtrack()
    return results


def main() -> None:
    """Run a few checks. Every solution must pass these before you mark it done."""
    # --- Small fixed cases ------------------------------------------------
    assert permute([]) == [[]]
    assert permute([1]) == [[1]]
    assert permute([1, 2]) == [[1, 2], [2, 1]]
    assert permute([1, 2, 3]) == [
        list(order) for order in itertools.permutations([1, 2, 3])
    ]

    # --- The input is never mutated, and duplicate values stay in place ---
    original = [4, 2, 9]
    copy_of_original = list(original)
    permute(original)
    assert original == copy_of_original

    # --- Randomized differential check against itertools.permutations ----
    rng = random.Random(20261126)
    for size in range(0, 7):
        available = rng.sample(range(-5, 10), size)
        expected = [list(order) for order in itertools.permutations(available)]
        assert permute(available) == expected, available

    # --- Count and content: n! results, all distinct, each a permutation ---
    for size in range(1, 7):
        numbers = list(range(1, size + 1))
        results = permute(numbers)
        assert len(results) == len(list(itertools.permutations(numbers)))
        assert len({tuple(result) for result in results}) == len(results)
        for result in results:
            assert sorted(result) == numbers

    assert len(permute(list(range(6)))) == 720  # n = 6, the platform maximum

    print("All tests passed.")


if __name__ == "__main__":
    main()
