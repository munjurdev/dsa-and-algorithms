# Binary Tree Level Order Traversal

| Field | Value |
|---|---|
| Day | `day-19` |
| Track | `dsa` |
| Topic | `16-trees` — see `resources/topics/16-trees.md` |
| Difficulty | Medium |
| Platform | LeetCode |
| URL | https://leetcode.com/problems/binary-tree-level-order-traversal/ |

## Problem summary

Return a binary tree's values grouped by depth: one list per level, top to
bottom, and left to right inside each level. A plain BFS visits nodes in
exactly that order, but it does not know where one level ends — the extra idea
is to freeze the queue length at the start of each pass and drain only that
many nodes. Freezing the size is the whole problem; without it the output is a
single flat list.

### Input

- `root: TreeNode | None` — a binary tree, `0 <= number of nodes <= 2000`,
  values in `-1000..1000`. Values may repeat; the tree's shape matters, not
  the values. `None` is an empty tree.
- The platform serializes trees level by level with `null` gaps (e.g.
  `[3, 9, 20, null, null, 15, 7]`), which `build_tree` in `solution.py`
  reconstructs for the tests.

### Output

- `list[list[int]]` — one list per level. `[]` for an empty tree. Every level
  list is non-empty, and the total number of values equals the node count.

## Approach

1. Return `[]` immediately if `root is None`.
2. Put the root in a `deque`; keep `levels`.
3. While the queue is non-empty:
   - `level_size = len(queue)` — snapshot the frontier;
   - pop exactly `level_size` nodes, appending each node's value to `level`
     and each existing child to the queue;
   - append `level` to `levels`.
4. Return `levels`.

**The boundary rule, stated once:** the queue at the start of a pass contains
exactly the nodes of the next level. Children pushed during the pass go behind
that frontier, so draining `level_size` nodes processes one whole level and
never spills into the next.

## Why this approach works

**Invariant (one sentence):** at the start of every outer iteration, the queue
holds exactly the nodes of one level, in left-to-right order.

*The traversal order is correct.* BFS pops in enqueue order; children are
pushed left before right, so each level is emitted left to right and every
child appears on the pass after its parent.

*The grouping is correct.* The loop pops a fixed `level_size`, and pushes only
children of the popped nodes; those children cannot be popped in the same pass
because `level_size` was captured before any push. Inductively, pass `d`
emits level `d` and rebuilds the queue as level `d + 1`.

*Termination and coverage.* Each node is pushed once (its single parent pushes
it) and popped once, so the loop runs exactly `n` pops and then the queue is
empty.

## Complexity

- **Time:** `O(n)` — every node is enqueued and dequeued exactly once; the
  inner bookkeeping is constant per node.
- **Space:** `O(w)` auxiliary for the queue, where `w` is the maximum level
  width (`w = n` for a complete tree's last level). The output adds
  `O(n)` values, which is unavoidable.

## Edge cases

- Empty tree → `[]`; there are no levels, and a naive "append one level"
  version would wrongly return `[[]]`.
- Single node → `[[val]]`.
- A missing child (a `null` gap) shifts nothing: `[1, 2, 3, 4, null, null, 5]`
  groups as `[[1], [2, 3], [4, 5]]`, because gaps consume a child slot but do
  not enqueue a node.
- Left-only or right-only chains → one node per level; a 2,000-node chain is
  2,000 levels (the platform maximum depth is not limited to `log n`).
- Negative values and duplicate values → no value-based logic, so both are
  handled; duplicates must not be merged into a set.
- Malformed child slot (not a `TreeNode`) → explicit `TypeError` instead of a
  confusing `AttributeError` from inside the loop.
- Using `while queue:` with `for node in queue:` instead of draining by
  `level_size` → infinite/incoherent grouping, because the queue mutates while
  being iterated.

## Test cases

| input | expected | why |
|-------|----------|-----|
| `None` | `[]` | empty tree has no levels |
| `[42]` | `[[42]]` | single level |
| `[3, 9, 20, null, null, 15, 7]` | `[[3], [9, 20], [15, 7]]` | statement example |
| `[1, 2, 3, 4, null, null, 5]` | `[[1], [2, 3], [4, 5]]` | gaps do not shift children |
| `[1, null, 2, null, 3]` | `[[1], [2], [3]]` | right-only chain |
| `[5, 5, 5]` | `[[5], [5, 5]]` | duplicates are kept, not merged |
| `[-1, -2, -3, null, -4]` | `[[-1], [-2, -3], [-4]]` | negative values |
| 2,000-node chain | 2,000 levels of one value | platform maximum depth |
| 300 random trees (0–40 nodes, 20% gaps) | DFS-by-depth oracle, level lists sorted | randomized differential check |
| tree with `broken.left = "x"` | `TypeError` | malformed input is reported |

The oracle is a depth-first walk carrying an explicit `depth` and appending to
`levels[depth]`. It shares no queue, no level counter, and no loop shape with
the BFS version, so matching outputs are evidence about the boundary rule
rather than a re-run of the same code. Inside a level the two traversals visit
in different orders, so the comparison sorts each level and separately asserts
that the level *sizes* match in order.

## What I learned

- **Pattern:** BFS gives the order, but the level boundary is a separate
  decision. Snapshotting `len(queue)` is the cheapest possible way to encode
  it, and it generalizes to right-side views, zig-zag order, and level averages.
- **Pitfall:** appending children while iterating the same deque — the pass
  then processes two levels as one. The `for _ in range(level_size)` loop is
  what makes the boundary explicit instead of accidental.
- **Differently next time:** state the invariant as "the queue holds exactly
  one level" *before* writing the loop. That single sentence decides both the
  snapshot and the left-before-right push order.

**Review date:** 2026-11-30 (1 day) · 2026-12-06 (7 days) · 2026-12-29 (30 days)
