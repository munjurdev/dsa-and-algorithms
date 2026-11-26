"""
Solution for: Climbing Stairs
Day:      day-16
Track:    dsa
Difficulty: Easy

Full write-up (summary, approach, edge cases, tests, review date) lives in
`problem.md` next to this file. Keep only the essentials here.

Approach (one paragraph):
    The last move onto step n is either a single step from n-1 or a double
    step from n-2, and those two cases cannot overlap, so
    ways(n) = ways(n-1) + ways(n-2) with ways(1) = 1 and ways(2) = 2. Written
    directly, that recurrence recomputes the same states exponentially often;
    caching each n makes every state cost one addition, and the bottom-up form
    keeps only the previous two values so it needs no table at all.

Time Complexity:  O(n) for the memoized and bottom-up versions; O(2^n) naive
Space Complexity: O(n) memoized (cache + call stack); O(1) bottom-up
"""

from __future__ import annotations


def _validate(n: int) -> None:
    """Reject inputs outside the problem's domain (n >= 1).

    Raises:
        ValueError: if `n < 1`.
    """
    if n < 1:
        raise ValueError("n must be at least 1")


def climb_stairs_naive(n: int, calls: list[int] | None = None) -> int:
    """Count the ways to climb `n` stairs with moves of 1 or 2 steps.

    Reference implementation: correct but exponential. `calls`, when given,
    is a one-element list incremented on every invocation so tests can measure
    the growth instead of guessing it.

    Raises:
        ValueError: if `n < 1`.
    """
    _validate(n)
    if calls is not None:
        calls[0] += 1
    if n <= 2:
        return n
    return climb_stairs_naive(n - 1, calls) + climb_stairs_naive(n - 2, calls)


def climb_stairs_memo(n: int, cache: dict[int, int] | None = None) -> int:
    """Top-down version: `ways(n)` computed once, then reused from `cache`.

    The cache is passed in (rather than kept global) so a caller can inspect
    it: after one call its size is exactly `n`, which is the proof that each
    state was computed once.

    Raises:
        ValueError: if `n < 1`.
    """
    _validate(n)
    if cache is None:
        cache = {}
    if n not in cache:
        if n <= 2:
            cache[n] = n
        else:
            cache[n] = climb_stairs_memo(n - 1, cache) + climb_stairs_memo(
                n - 2, cache
            )
    return cache[n]


def climb_stairs_bottom_up(n: int) -> int:
    """Iterative version: fill the recurrence with two rolling values.

    This is the same recurrence read from small n upwards, so no cache and no
    recursion depth are needed — only the last two answers are ever used.

    Raises:
        ValueError: if `n < 1`.
    """
    _validate(n)
    if n <= 2:
        return n
    two_back, one_back = 1, 2
    for _ in range(3, n + 1):
        two_back, one_back = one_back, two_back + one_back
    return one_back


def main() -> None:
    """Run a few checks. Every solution must pass these before you mark it done."""
    # --- Base cases and the small examples -------------------------------
    assert climb_stairs_memo(1) == 1
    assert climb_stairs_memo(2) == 2
    assert climb_stairs_memo(3) == 3
    assert climb_stairs_memo(4) == 5
    assert climb_stairs_memo(5) == 8

    # --- The three formulations must agree everywhere they can run -------
    for n in range(1, 21):
        naive = climb_stairs_naive(n)
        assert climb_stairs_memo(n) == naive, n
        assert climb_stairs_bottom_up(n) == naive, n

    # --- The platform's upper bound still fits in a plain int -------------
    assert climb_stairs_memo(45) == 1836311903
    assert climb_stairs_bottom_up(45) == 1836311903

    # --- Naive recursion is exponential: measure the call counts ---------
    small_calls = [0]
    large_calls = [0]
    climb_stairs_naive(10, small_calls)
    climb_stairs_naive(20, large_calls)
    assert small_calls[0] == 109
    assert large_calls[0] == 13529
    assert large_calls[0] > 100 * small_calls[0]  # 10 extra steps, 100x the work

    # --- Memoization computes each state exactly once --------------------
    cache: dict[int, int] = {}
    climb_stairs_memo(45, cache)
    assert len(cache) == 45, "one cache entry per step, nothing recomputed"

    # --- Invalid inputs are rejected by every version ---------------------
    for solver in (
        climb_stairs_naive,
        climb_stairs_memo,
        climb_stairs_bottom_up,
    ):
        for bad in (0, -1):
            try:
                solver(bad)
            except ValueError:
                pass
            else:  # pragma: no cover - only runs if the guard is missing
                raise AssertionError(f"{solver.__name__} must reject n={bad}")

    print("All tests passed.")


if __name__ == "__main__":
    main()
