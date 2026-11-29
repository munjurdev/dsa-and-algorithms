"""
Solution for: Diameter of Binary Tree
Day:      day-19
Track:    algorithms
Difficulty: Easy

Full write-up (summary, approach, edge cases, tests, review date) lives in
`problem.md` next to this file. Keep only the essentials here.

Approach (one paragraph):
    Post-order traversal that returns each subtree's height while updating one
    running best. The longest path whose highest node is `node` has
    `left_height + right_height` edges; every path has exactly one such highest
    node, so the maximum over all nodes is the diameter. The traversal is
    written iteratively with an explicit stack of `(node, children_done)` pairs
    and a node -> height map, because the platform allows 10^4 nodes — a
    skewed chain would exceed Python's default 1,000-frame recursion limit.
    Each edge is attended twice (down and up), so it is O(n) time and O(n)
    space.

Time Complexity:  O(n)   # every node is pushed/popped twice and its height read once
Space Complexity: O(n)   # height map + explicit stack, for the worst-case chain
"""

from __future__ import annotations

import random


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


def diameter_of_binary_tree(root: TreeNode | None) -> int:
    """Return the number of edges on the longest path between any two nodes.

    The path does not have to pass through the root, and it may end at a leaf
    on one side and an internal node on the other.

    Args:
        root: the tree's root; `None` is an empty tree.

    Returns:
        The diameter in edges: `0` for an empty tree or a single node, `1` for
        any two-node tree.

    Raises:
        TypeError: if a child slot holds something that is not a `TreeNode` or
            `None`, so a malformed tree fails loudly instead of being skipped.
    """
    if root is None:
        return 0

    best = 0
    height: dict[TreeNode, int] = {}
    # (node, children_processed): False means expand, True means combine.
    stack: list[tuple[TreeNode, bool]] = [(root, False)]

    while stack:
        node, processed = stack.pop()

        if not isinstance(node, TreeNode):
            raise TypeError(f"malformed tree: child is {node!r}")

        if not processed:
            # Expand: revisit this node after its children have heights.
            stack.append((node, True))
            if node.right is not None:
                stack.append((node.right, False))
            if node.left is not None:
                stack.append((node.left, False))
            continue

        left_height = height[node.left] if node.left is not None else 0
        right_height = height[node.right] if node.right is not None else 0

        # The best path that turns at this node uses the two tallest arms.
        best = max(best, left_height + right_height)

        # This node's height in edges: one more than its taller subtree.
        height[node] = 1 + max(left_height, right_height)

    return best


def build_tree(values: list[int | None]) -> TreeNode | None:
    """Build a tree from the platform's level-order list with `None` gaps."""
    if not values or values[0] is None:
        return None

    root = TreeNode(values[0])
    queue: list[TreeNode] = [root]
    head = 0
    index = 1

    while head < len(queue) and index < len(values):
        parent = queue[head]
        head += 1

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


def _collect_nodes(root: TreeNode | None) -> list[TreeNode]:
    """Return every node, iteratively, in no particular order."""
    nodes: list[TreeNode] = []
    stack = [root]
    while stack:
        node = stack.pop()
        if node is None:
            continue
        nodes.append(node)
        stack.append(node.left)
        stack.append(node.right)
    return nodes


def _diameter_by_all_pairs(root: TreeNode | None) -> int:
    """Independent oracle: longest distance over all source nodes.

    The tree is first flattened into an undirected adjacency map (parent to
    child *and* child to parent), then a breadth-first walk from every node
    records the edge distance to every other node. The largest distance seen
    is the diameter. This is O(n^2) and shares no height bookkeeping with the
    real solution, so agreement is a genuine cross-check rather than a second
    copy of the same recurrence. Distance must be measured on the undirected
    graph: following child links only would never leave a leaf's subtree and
    would report 0 for a leaf at one end of the diameter.
    """
    nodes = _collect_nodes(root)
    if not nodes:
        return 0

    adjacency: dict[int, list[TreeNode]] = {id(node): [] for node in nodes}
    for node in nodes:
        for child in (node.left, node.right):
            if child is not None:
                adjacency[id(node)].append(child)
                adjacency[id(child)].append(node)

    best = 0
    for source in nodes:
        distance: dict[int, int] = {id(source): 0}
        frontier: list[TreeNode] = [source]
        while frontier:
            node = frontier.pop()
            for neighbour in adjacency[id(node)]:
                if id(neighbour) not in distance:
                    distance[id(neighbour)] = distance[id(node)] + 1
                    frontier.append(neighbour)
        best = max(best, max(distance.values()))

    return best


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


def _perfect_tree(height: int) -> TreeNode | None:
    """Build a perfect binary tree with `2^height - 1` nodes.

    Depths are filled top-down by index: node `i` has children `2i + 1` and
    `2i + 2`, so the structure is complete without any recursion.
    """
    total = (1 << height) - 1
    if total <= 0:
        return None
    nodes = [TreeNode(value) for value in range(total)]
    for index, node in enumerate(nodes):
        left, right = 2 * index + 1, 2 * index + 2
        if left < total:
            node.left = nodes[left]
        if right < total:
            node.right = nodes[right]
    return nodes[0]


def main() -> None:
    """Run a few checks. Every solution must pass these before you mark it done."""
    # --- Empty and tiny trees ---------------------------------------------
    assert diameter_of_binary_tree(None) == 0
    assert diameter_of_binary_tree(TreeNode(7)) == 0
    assert diameter_of_binary_tree(build_tree([1, 2])) == 1
    assert diameter_of_binary_tree(build_tree([1, 2, 3])) == 2

    # --- Statement example: the path 4-2-1-3 skips the root's right arm ---
    assert diameter_of_binary_tree(build_tree([1, 2, 3, 4, 5])) == 3

    # --- The diameter need not pass through the root ----------------------
    # Left arm is a chain and the right child is a leaf: 5-4-2-1-3 is 4 edges.
    assert diameter_of_binary_tree(build_tree([1, 2, 3, 4, None, None, None, 5])) == 4
    # Long arm entirely inside the left subtree: 5-3-2-4-7 gives 4 edges,
    # which beats any path through the root (2).
    assert diameter_of_binary_tree(build_tree([1, 2, None, 3, 4, 5, 6, 7])) == 4

    # --- Degenerate chains: diameter is length - 1 ------------------------
    for go_left in (True, False):
        for length in (1, 2, 5, 100, 10_000):
            tree = _chain(length, go_left=go_left)
            assert diameter_of_binary_tree(tree) == length - 1, (go_left, length)

    # --- A 10,000-node chain: recursion alone would raise RecursionError ---
    # (Python's default limit is 1,000 frames; the iterative version passes.)
    assert diameter_of_binary_tree(_chain(10_000)) == 9_999

    # --- Perfect trees: diameter is 2 * height - 2 edges ------------------
    for height in (1, 2, 3, 4, 8):
        assert diameter_of_binary_tree(_perfect_tree(height)) == 2 * height - 2, height

    # --- Randomized differential check against the all-pairs oracle ------
    rng = random.Random(20261129)
    for _ in range(300):
        size = rng.randint(0, 60)
        values: list[int | None] = [rng.randint(-50, 50) for _ in range(size)]
        for index in range(1, size):
            if rng.random() < 0.15:
                values[index] = None
        tree = build_tree(values)
        expected = _diameter_by_all_pairs(tree)
        assert diameter_of_binary_tree(tree) == expected, (values, expected)

    # --- Malformed trees are reported -------------------------------------
    broken = TreeNode(1)
    broken.right = 3.5  # type: ignore[assignment]
    try:
        diameter_of_binary_tree(broken)
    except TypeError:
        pass
    else:  # pragma: no cover - only runs if the guard is missing
        raise AssertionError("a non-TreeNode child must raise TypeError")

    print("All tests passed.")


if __name__ == "__main__":
    main()
