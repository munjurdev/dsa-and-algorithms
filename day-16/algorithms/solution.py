"""
Solution for: Recursive merge sort vs `sorted()`
Day:      day-16
Track:    algorithms
Difficulty: Medium

Full write-up (summary, approach, edge cases, tests, review date) lives in
`problem.md` next to this file. Keep only the essentials here.

Approach (one paragraph):
    Split the sequence at the midpoint, recursively sort both halves, then merge
    them by repeatedly taking the smaller front element. The recursion bottoms
    out at length 0 or 1, which is already sorted. Taking the left element on a
    tie makes the merge stable. The number of comparisons is counted by an
    optional one-element list so the n log n growth can be measured rather than
    asserted.

Time Complexity:  O(n log n)  # log n levels, O(n) merge work per level
Space Complexity: O(n)  # slices and merge buffers along one recursion path
"""

from __future__ import annotations

import math
import random
from typing import Sequence, TypeVar

T = TypeVar("T")


def merge_sort(items: Sequence[T], comparisons: list[int] | None = None) -> list[T]:
    """Return a new list with the elements of `items` in ascending order.

    The input is not modified. When `comparisons` is a one-element list, every
    key comparison made during the sort increments it.

    Args:
        items: any sequence whose elements are mutually comparable.
        comparisons: optional one-element counter for instrumentation.

    Returns:
        A new sorted list; `[]` for an empty input, a copy for length 1.
    """
    if len(items) <= 1:
        return list(items)

    middle = len(items) // 2
    left = merge_sort(items[:middle], comparisons)
    right = merge_sort(items[middle:], comparisons)
    return _merge(left, right, comparisons)


def _merge(
    left: list[T], right: list[T], comparisons: list[int] | None
) -> list[T]:
    """Merge two already-sorted lists into one sorted list.

    The `<=` on ties is what makes the sort stable: an element from the left
    half (which came earlier in the input) wins against an equal one on the
    right.
    """
    merged: list[T] = []
    left_index = right_index = 0

    while left_index < len(left) and right_index < len(right):
        if comparisons is not None:
            comparisons[0] += 1
        if left[left_index] <= right[right_index]:
            merged.append(left[left_index])
            left_index += 1
        else:
            merged.append(right[right_index])
            right_index += 1

    merged.extend(left[left_index:])
    merged.extend(right[right_index:])
    return merged


def main() -> None:
    """Run a few checks. Every solution must pass these before you mark it done."""
    # --- Small fixed cases ------------------------------------------------
    assert merge_sort([]) == []
    assert merge_sort([7]) == [7]
    assert merge_sort([3, 1, 2]) == [1, 2, 3]
    assert merge_sort([1, 2, 3, 4]) == [1, 2, 3, 4]
    assert merge_sort([4, 3, 2, 1]) == [1, 2, 3, 4]
    assert merge_sort([5, 1, 5, 1, 5]) == [1, 1, 5, 5, 5]
    assert merge_sort([0, -3, 2, -3, 0]) == [-3, -3, 0, 0, 2]

    # --- The input sequence is never mutated ------------------------------
    original = [4, 2, 9, 1]
    copy_of_original = list(original)
    merge_sort(original)
    assert original == copy_of_original

    # --- Randomized differential check against the built-in sort ----------
    rng = random.Random(20261126)
    for _ in range(500):
        size = rng.randint(0, 100)
        numbers = [rng.randint(-50, 50) for _ in range(size)]
        assert merge_sort(numbers) == sorted(numbers), numbers

    # --- Stability: equal keys keep their original relative order ---------
    tagged = [(1, "a"), (0, "b"), (1, "c"), (0, "d"), (1, "e")]
    assert merge_sort(tagged) == [
        (0, "b"),
        (0, "d"),
        (1, "a"),
        (1, "c"),
        (1, "e"),
    ]

    # --- Comparison growth: doubling n costs ~2.2x, not ~4x ----------------
    # A quadratic sort would roughly quadruple its comparisons when the input
    # doubles; merge sort adds one merge level, so the ratio stays near
    # 2 * (log2(n) + 1) / log2(n) ~= 2.2 for these sizes.
    previous: int | None = None
    for size in (1_000, 2_000, 4_000, 8_000):
        numbers = [rng.randint(-10_000, 10_000) for _ in range(size)]
        counter = [0]
        assert merge_sort(numbers, counter) == sorted(numbers)
        counted = counter[0]
        assert 0 < counted < 2 * size * math.log2(size), (size, counted)
        if previous is not None:
            assert counted < 2.5 * previous, (size, counted, previous)
        previous = counted

    print("All tests passed.")


if __name__ == "__main__":
    main()
