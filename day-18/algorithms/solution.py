"""
Solution for: N-Queens
Day:      day-18
Track:    algorithms
Difficulty: Hard

Full write-up (summary, approach, edge cases, tests, review date) lives in
`problem.md` next to this file. Keep only the essentials here.

Approach (one paragraph):
    Place one queen per row, moving top to bottom, so row conflicts can never
    occur. For each row, try every column and keep only those that are not
    already attacked: a column is attacked if it is in `cols`, a "\\" diagonal
    if `row - col` is in `diag`, and a "/" diagonal if `row + col` is in `anti`.
    Adding the chosen column to all three sets before recursing turns the
    constraint check into three O(1) lookups, and removing it afterwards restores
    the state exactly — that is both the pruning rule and the un-choose step.
    A full board is recorded when `row == n`, rendered as n strings.

Time Complexity:  O(n!) worst case  # ≤ n choices in row 0, n-1 in row 1, ...
Space Complexity: O(n) extra (three sets + placement list + stack), O(n^2) output
"""

from __future__ import annotations

import random


def solve_n_queens(n: int) -> list[list[str]]:
    """Return every distinct placement of `n` non-attacking queens on n x n.

    Each solution is a list of `n` strings of length `n`, using `"Q"` for a
    queen and `"."` for an empty cell. Solutions may be in any order.

    Args:
        n: board size; the platform allows `1 <= n <= 9`.

    Returns:
        All solutions; `[]` when no placement exists (n = 2 and n = 3) and for
        `n <= 0`, which has no board and therefore no placement.

    Raises:
        TypeError: if `n` is not an integer (e.g. `4.0` or `"4"`), since the
            board dimensions would be ill-defined.
    """
    if not isinstance(n, int) or isinstance(n, bool):
        raise TypeError("n must be an integer")
    if n <= 0:
        return []

    solutions: list[list[str]] = []
    placement: list[int] = []   # placement[row] = column of that row's queen
    cols: set[int] = set()
    diag: set[int] = set()      # "\" diagonals: row - col is constant
    anti: set[int] = set()      # "/" diagonals: row + col is constant

    def backtrack(row: int) -> None:
        if row == n:
            solutions.append(
                ["." * col + "Q" + "." * (n - 1 - col) for col in placement]
            )
            return

        for col in range(n):
            if col in cols or row - col in diag or row + col in anti:
                continue  # attacked — prune this whole subtree

            # --- choose --------------------------------------------------
            cols.add(col)
            diag.add(row - col)
            anti.add(row + col)
            placement.append(col)

            # --- explore -------------------------------------------------
            backtrack(row + 1)

            # --- un-choose -----------------------------------------------
            placement.pop()
            anti.remove(row + col)
            diag.remove(row - col)
            cols.remove(col)

    backtrack(0)
    return solutions


def _is_valid_solution(board: list[str]) -> bool:
    """Check a returned board from scratch, without trusting the sets."""
    n = len(board)
    if any(len(row) != n for row in board):
        return False
    queens = [(row, line.index("Q")) for row, line in enumerate(board) if "Q" in line]
    if len(queens) != n:
        return False
    for i, (row_a, col_a) in enumerate(queens):
        for row_b, col_b in queens[i + 1:]:
            if (
                col_a == col_b
                or row_a - col_a == row_b - col_b
                or row_a + col_a == row_b + col_b
            ):
                return False
    return True


def main() -> None:
    """Run a few checks. Every solution must pass these before you mark it done."""
    # --- Small boards: n = 1 has one placement, 2 and 3 have none ----------
    assert solve_n_queens(1) == [["Q"]]
    assert solve_n_queens(2) == []
    assert solve_n_queens(3) == []
    assert solve_n_queens(0) == []
    assert solve_n_queens(-1) == []

    # --- The classic n = 4 and n = 5 counts ------------------------------
    four = solve_n_queens(4)
    assert four == [
        [".Q..", "...Q", "Q...", "..Q."],
        ["..Q.", "Q...", "...Q", ".Q.."],
    ]
    assert len(solve_n_queens(5)) == 10

    # --- Known sequence for n = 1..8 and no duplicates -------------------
    expected_counts = {1: 1, 2: 0, 3: 0, 4: 2, 5: 10, 6: 4, 7: 40, 8: 92}
    for n, expected_count in expected_counts.items():
        boards = solve_n_queens(n)
        assert len(boards) == expected_count, (n, len(boards))
        assert len({tuple(board) for board in boards}) == len(boards)
        assert all(_is_valid_solution(board) for board in boards), n
        assert all(len(board) == n and all(len(row) == n for row in board) for board in boards)

    # --- Platform maximum -------------------------------------------------
    assert len(solve_n_queens(9)) == 352

    # --- Inputs that are not integers are rejected ------------------------
    for bad in (4.0, "4", True, None):
        try:
            solve_n_queens(bad)  # type: ignore[arg-type]
        except TypeError:
            pass
        else:  # pragma: no cover - only runs if the guard is missing
            raise AssertionError(f"{bad!r} must be rejected")

    # --- Randomized spot check over every board size ----------------------
    rng = random.Random(20261127)
    for _ in range(20):
        n = rng.randint(1, 8)
        boards = solve_n_queens(n)
        for board in boards:
            assert _is_valid_solution(board), (n, board)

    print("All tests passed.")


if __name__ == "__main__":
    main()
