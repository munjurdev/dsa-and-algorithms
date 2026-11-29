"""
Solution for: Binary Tree Level Order Traversal
Day:      day-19
Track:    dsa
Difficulty: Medium

Full write-up (summary, approach, edge cases, tests, review date) lives in
`problem.md` next to this file. Keep only the essentials here.

Approach (one paragraph):
    Breadth-first search with a queue, but snapshot `len(queue)` before the
    inner loop so every iteration consumes exactly one level. That size is the
    level boundary: the children appended during the loop belong to the next
    level and are therefore not touched until the next pass. Each node is
    enqueued and dequeued once, so the traversal is O(n) time and the queue
    holds at most one level (O(w) space, w = maximum level width).

Time Complexity:  O(n)   # every node is enqueued and dequeued exactly once
Space Complexity: O(w)   # queue holds one level at a time, w <= n; O(n) with output
"""

from __future__ import annotations

import random
from collections import deque


class TreeNode:
    """A binary tree node, matching the platform's definition."""

    __slots__ = ("val", "left", "right")

    def __init__(
        self,
        val: int = 0,
        left: TreeNode | None = None,
        right: TreeNode | None = None,
    ) -> None:
        self.val = val
        self.left = left
        self.right = right


def level_order(root: TreeNode | None) -> list[list[int]]:
    """Return the node values of `root`, grouped left-to-right by level.

    Args:
        root: the tree's root; `None` means an empty tree.

    Returns:
        One list per level, top to bottom, each holding that level's values
        left to right. An empty tree yields `[]`.

    Raises:
        TypeError: if a child slot holds something that is not a `TreeNode`
            or `None` (i.e. the tree is malformed and the traversal would
            otherwise crash later with a less useful error).
    """
    if root is None:
        return []

    levels: list[list[int]] = []
    queue: deque[TreeNode] = deque([root])

    while queue:
        # Snapshot the current level: everything appended inside the loop is
        # a child of this level and must wait for the next pass.
        level_size = len(queue)
        level: list[int] = []

        for _ in range(level_size):
            node = queue.popleft()
            if not isinstance(node, TreeNode):
                raise TypeError(f"malformed tree: child is {node!r}")
            level.append(node.val)
            if node.left is not None:
                queue.append(node.left)
            if node.right is not None:
                queue.append(node.right)

        levels.append(level)

    return levels


def build_tree(values: list[int | None]) -> TreeNode | None:
    """Build a tree from the platform's level-order list with `None` gaps.

    `None` marks a missing child, but — unlike a plain list-to-array copy —
    it does not consume a slot in its parent's child list, so
    `[3, 9, 20, None, None, 15, 7]` is the statement's shape: 9 and 20 are
    children of 3, and 15 and 7 are children of 20.
    """
    if not values or values[0] is None:
        return None

    root = TreeNode(values[0])
    queue: deque[TreeNode] = deque([root])
    index = 1

    while queue and index < len(values):
        parent = queue.popleft()

        if index < len(values):
            value = values[index]
            index += 1
            if value is not None:
                parent.left = TreeNode(value)
                queue.append(parent.left)

        if index < len(values):
            value = values[index]
            index += 1
            if value is not None:
                parent.right = TreeNode(value)
                queue.append(parent.right)

    return root


def _level_order_by_dfs(root: TreeNode | None) -> list[list[int]]:
    """Independent oracle: depth-first walk that buckets values by depth.

    The traversal order inside a level differs from BFS, so comparisons sort
    each level. The point is that this code shares no state or loop structure
    with `level_order` — agreement is evidence, not a repeated implementation.
    """
    if root is None:
        return []

    levels: list[list[int]] = []
    stack: list[tuple[TreeNode, int]] = [(root, 0)]

    while stack:
        node, depth = stack.pop()
        if depth == len(levels):
            levels.append([])
        levels[depth].append(node.val)
        if node.right is not None:
            stack.append((node.right, depth + 1))
        if node.left is not None:
            stack.append((node.left, depth + 1))

    return levels


def _count_nodes(root: TreeNode | None) -> int:
    """Count nodes iteratively, so deep trees cannot exhaust the stack."""
    total = 0
    stack = [root]
    while stack:
        node = stack.pop()
        if node is None:
            continue
        total += 1
        stack.append(node.left)
        stack.append(node.right)
    return total


def _chain(length: int, *, go_left: bool = True) -> TreeNode | None:
    """Build a degenerate tree of `length` nodes, one child per node."""
    root: TreeNode | None = None
    for value in range(length - 1, -1, -1):
        node = TreeNode(value)
        if go_left:
            node.left = root
        else:
            node.right = root
        root = node
    return root


def main() -> None:
    """Run a few checks. Every solution must pass these before you mark it done."""
    # --- Statement example ------------------------------------------------
    assert level_order(build_tree([3, 9, 20, None, None, 15, 7])) == [
        [3],
        [9, 20],
        [15, 7],
    ]

    # --- Empty and single-node trees -------------------------------------
    assert level_order(None) == []
    assert level_order(TreeNode(42)) == [[42]]

    # --- Gaps: a missing right child changes where the next node goes -----
    assert level_order(build_tree([1, 2, 3, 4, None, None, 5])) == [
        [1],
        [2, 3],
        [4, 5],
    ]
    assert level_order(build_tree([1, None, 2, None, 3])) == [[1], [2], [3]]

    # --- Negative values and duplicate values -----------------------------
    assert level_order(build_tree([-1, -2, -3, None, -4])) == [
        [-1],
        [-2, -3],
        [-4],
    ]
    assert level_order(build_tree([5, 5, 5, 5, 5, 5, 5])) == [
        [5],
        [5, 5],
        [5, 5, 5, 5],
    ]

    # --- Degenerate trees: every level holds exactly one node -------------
    for go_left in (True, False):
        for length in (1, 2, 10, 2_000):
            tree = _chain(length, go_left=go_left)
            result = level_order(tree)
            assert len(result) == length, (go_left, length)
            assert all(len(level) == 1 for level in result), (go_left, length)
            assert [level[0] for level in result] == list(range(length))

    # --- Structural invariants on random trees ----------------------------
    rng = random.Random(20261129)
    for _ in range(300):
        size = rng.randint(0, 40)
        values: list[int | None] = [
            rng.randint(-1_000, 1_000) for _ in range(size)
        ]
        # Sprinkle gaps, but never at the root.
        for index in range(1, size):
            if rng.random() < 0.2:
                values[index] = None
        tree = build_tree(values)

        result = level_order(tree)
        expected = _level_order_by_dfs(tree)

        # Same levels, same values; order inside a level is compared sorted
        # because the oracle is depth-first.
        assert len(result) == len(expected), (values, result, expected)
        assert [len(level) for level in result] == [len(level) for level in expected]
        for level, expected_level in zip(result, expected):
            assert sorted(level) == sorted(expected_level), (values, level, expected_level)
            assert len(level) > 0

        # Every node appears exactly once, and no level skips a depth.
        assert sum(len(level) for level in result) == _count_nodes(tree), values

    # --- Platform maximum: a 2,000-node chain is 2,000 levels -------------
    assert len(level_order(_chain(2_000))) == 2_000

    # --- A malformed tree is reported, not silently traversed -------------
    broken = TreeNode(1)
    broken.left = "not a node"  # type: ignore[assignment]
    try:
        level_order(broken)
    except TypeError:
        pass
    else:  # pragma: no cover - only runs if the guard is missing
        raise AssertionError("a non-TreeNode child must raise TypeError")

    print("All tests passed.")


if __name__ == "__main__":
    main()
