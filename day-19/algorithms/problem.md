# Diameter of Binary Tree

| Field | Value |
|---|---|
| Day | `day-19` |
| Track | `algorithms` |
| Topic | `16-trees` — see `resources/topics/16-trees.md` |
| Difficulty | Easy |
| Platform | LeetCode |
| URL | https://leetcode.com/problems/diameter-of-binary-tree/ |

## Problem summary

Return the number of edges on the longest path between any two nodes in a
binary tree. The path does not have to pass through the root and does not have
to end at two leaves. The natural one-pass solution computes subtree heights
bottom-up and, at each node, compares `left_height + right_height` against a
running best: every path has exactly one highest node, and that node is where
its two arms split.

### Input

- `root: TreeNode | None` — a binary tree, `1 <= number of nodes <= 10^4`,
  values in `-100 <= val <= 100`. `None` is accepted as the empty tree (the
  platform's stated domain starts at 1 node, but the guard costs nothing).
- The platform serializes trees level by level with `null` gaps; `build_tree`
  in `solution.py` reconstructs that shape for the tests.

### Output

- `int` — the diameter in **edges**. A single node has diameter `0`; any
  two-node tree has diameter `1`.

## Approach

1. Return `0` for `None`; set `best = 0` and an empty `height` map.
2. Post-order traversal with an explicit stack of `(node, children_done)`:
   - first visit → push `(node, True)`, then the right child, then the left
     child (so the left subtree is finished first);
   - second visit → read the children's heights (missing child = 0), update
     `best = max(best, left_height + right_height)`, and store
     `height[node] = 1 + max(left_height, right_height)`.
3. Return `best`.

**The split rule, stated once:** for each node, the longest path that turns at
that node joins the tallest arm in the left subtree to the tallest arm in the
right subtree, so its length is `left_height + right_height` edges; taking the
maximum over all nodes covers every path exactly once, because each path has a
unique highest node.

## Why this approach works

**Invariant (one sentence):** when a node's second visit is processed, the
height map already holds the exact height in edges of both its children.

*Heights are exact.* A leaf has no recorded children, so its height is
`1 + max(0, 0) = 0` edges — correct. Inductively, a node's height is one more
than its taller child's height.

*Every path is counted exactly once.* A path is a sequence of edges; orient
the tree at the root and let `v` be the node on the path closest to the root.
If the path has length zero, `best` is already 0. Otherwise both arms leave `v`
downward — one into each subtree, or one empty for a path ending at `v` — and
their lengths are exactly the heights of `v`'s two children, because a longest
downward arm always ends at a deepest leaf. No other node can be the highest
point of that same path, so the maximum is neither missed nor double-counted.

*Why iterative.* A valid input may be a chain of 10^4 nodes. The recursive
version (return the height, update `best` in a closure) is shorter, but it uses
one Python frame per level and dies with `RecursionError` past the default
1,000-frame limit on exactly those skewed trees. The explicit stack has no such
limit; each node is pushed and popped twice, so the cost is unchanged at `O(n)`.

## Complexity

- **Time:** `O(n)` — two stack visits per node (expand, combine) and one
  constant-time height lookup and update per combine.
- **Space:** `O(n)` — the height map holds one entry per node and the explicit
  stack holds at most `O(n)` pending entries (a chain is the worst case).

## Edge cases

- Empty tree → `0`; a defensive guard, since the platform's domain starts at
  one node.
- Single node → `0` edges.
- Two nodes → `1` edge, wherever the child sits.
- Diameter entirely inside one subtree → handled: `best` tracks the maximum
  over all nodes, not just the root. `[1, 2, 3, 4, 5]` gives `3` (path
  `4-2-1-3`), and a long arm under one child can beat any path through the
  root.
- Left-only or right-only chain of length `n` → `n - 1`; tested up to
  `n = 10,000`, where the recursive version would raise `RecursionError`.
- Perfect tree of height `h` (levels) → `2h - 2` edges, the path between two
  deepest leaves in different root subtrees.
- Negative or duplicate values → no value-based logic at all, so both are
  irrelevant.
- Malformed child slot (not a `TreeNode`) → explicit `TypeError` instead of a
  confusing `AttributeError` deep in the traversal.

## Test cases

| input | expected | why |
|-------|----------|-----|
| `None` | `0` | empty tree |
| `[7]` | `0` | single node |
| `[1, 2]` | `1` | smallest non-trivial tree |
| `[1, 2, 3]` | `2` | path through the root |
| `[1, 2, 3, 4, 5]` | `3` | statement example, path `4-2-1-3` |
| `[1, 2, 3, 4, null, null, null, 5]` | `4` | diameter does not pass through the root |
| `[1, 2, null, 3, 4, 5, 6, 7]` | `4` | two arms inside the left subtree |
| left/right chain, lengths 1, 2, 5, 100, 10,000 | `length - 1` | degenerate trees, platform maximum |
| perfect tree, heights 1, 2, 3, 4, 8 | `2h - 2` | widest possible path |
| 300 random trees (0–60 nodes, 15% gaps) | all-pairs oracle | randomized differential check |
| tree with `broken.right = 3.5` | `TypeError` | malformed input is reported |

The oracle flattens the tree into an undirected adjacency map and runs a
shortest-path walk from every node, then takes the largest distance. It is
`O(n^2)` and independent of the height recurrence. A first version walked only
downward through child links, which reported `0` for a leaf — a useful reminder
that a tree has to be treated as undirected when measuring distances between
arbitrary pairs.

## What I learned

- **Pattern:** the post-order combine `f(node) = combine(f(left), f(right))`
  answers height in one return value; a `nonlocal` (or map) side channel adds a
  second global answer without a second traversal. Diameter is the canonical
  example: each node offers `left + right`, and the tree's answer is the best
  offer.
- **Pitfall:** assuming the diameter passes through the root. The root's
  `left_height + right_height` can be smaller than a path fully inside one
  subtree, so `best` must be updated at every node — and the root-only version
  passes the statement example while failing real inputs.
- **Differently next time:** choose the iterative traversal from the
  constraints, not from habit. `10^4` nodes is a direct warning about Python's
  recursion limit; writing the two-phase stack costs a few lines once and
  removes a whole class of failure on skewed inputs.

**Review date:** 2026-11-30 (1 day) · 2026-12-06 (7 days) · 2026-12-29 (30 days)
