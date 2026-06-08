"""
====================================================================
  Part 2 - Task 2 : N-Queens algorithms
  COMP3600  Intelligent Systems  - Sultan Qaboos University
====================================================================

This file contains the THREE algorithms required by the project:

  Category A  ->  Stochastic Hill Climbing
  Category B  ->  Simulated Annealing      (mandatory)
  Category C  ->  Backtracking + Forward Checking

BOARD REPRESENTATION
--------------------
We use the classic 'one queen per column' encoding:

    board = [r0, r1, r2, ..., r_{N-1}]

where  board[c] = r  means there is a queen in column c, row r.
A value of  -1  means the column is empty.  This makes it impossible
for two queens to share a column, so the heuristic only has to check
ROWS and DIAGONALS.

EVERY algorithm returns a triple:

    history , success , info

where  history  is a LIST OF BOARD STATES (one per step). The GUI
animates them by simply replaying that list.
"""

import math
import random


# ============================================================
#  Heuristic
# ============================================================

def attacking_pairs(board):
    """Number of pairs of queens that attack each other.

    Two queens attack iff they share the same row or the same diagonal.
    Same column is impossible by construction.

    Cells whose value is -1 (empty column) are skipped.
    """
    n = len(board)
    count = 0
    for i in range(n):
        if board[i] == -1:
            continue
        for j in range(i + 1, n):
            if board[j] == -1:
                continue
            if board[i] == board[j]:
                count += 1            # same row
            elif abs(board[i] - board[j]) == abs(i - j):
                count += 1            # same diagonal
    return count


def random_board(n):
    """A random fully-placed board (one queen per column)."""
    return [random.randint(0, n - 1) for _ in range(n)]


# ============================================================
#  Category A : Stochastic Hill Climbing
# ============================================================

def stochastic_hill_climbing(board, max_iters=10_000):
    """Stochastic Hill Climbing.

    At every step:
      1. Look at ALL neighbours that strictly improve the heuristic.
         A 'neighbour' is the same board with ONE column moved to a
         different row.
      2. Choose ONE of those improving neighbours uniformly at random.
      3. Stop if the heuristic is 0 (solution!) or if no neighbour
         improves it (local optimum).

    Returns (history, success, info).
    """
    board = list(board)
    n = len(board)
    history = [list(board)]
    for _ in range(max_iters):
        h = attacking_pairs(board)
        if h == 0:
            return history, True, {"iterations": len(history) - 1}

        improving = []
        for col in range(n):
            old = board[col]
            for row in range(n):
                if row == old:
                    continue
                board[col] = row
                if attacking_pairs(board) < h:
                    improving.append((col, row))
            board[col] = old

        if not improving:
            return history, False, {"iterations": len(history) - 1,
                                    "reason": "local optimum"}

        col, row = random.choice(improving)
        board[col] = row
        history.append(list(board))

    return history, attacking_pairs(board) == 0, \
           {"iterations": len(history) - 1}


# ============================================================
#  Category B : Simulated Annealing
# ============================================================

def simulated_annealing(board, T0=4.0, alpha=0.995, max_iters=20_000):
    """Simulated Annealing for N-Queens.

    The temperature T starts at T0 and is multiplied by alpha each
    step (geometric cooling).  At each step we propose a random
    neighbour:
       - if it is better, we always accept it.
       - if it is worse by  dE = h_new - h_old, we accept it with
         probability  exp(-dE / T).
    Early on (T large) we accept many worsening moves, which lets
    us escape local optima.  Late (T -> 0) we behave greedily.
    """
    board = list(board)
    n = len(board)
    history = [list(board)]
    T = T0
    for _ in range(max_iters):
        h = attacking_pairs(board)
        if h == 0:
            return history, True, {"iterations": len(history) - 1,
                                    "T_final": T}

        col = random.randrange(n)
        row = random.randrange(n)
        if row == board[col]:
            T *= alpha
            continue

        old = board[col]
        board[col] = row
        new_h = attacking_pairs(board)
        dE = new_h - h
        if dE < 0 or (T > 1e-9 and random.random() < math.exp(-dE / T)):
            history.append(list(board))   # accepted
        else:
            board[col] = old              # reject -> roll back
        T *= alpha

    return history, attacking_pairs(board) == 0, \
           {"iterations": len(history) - 1, "T_final": T}


# ============================================================
#  Category C : Backtracking + Forward Checking
# ============================================================

def backtracking_forward_checking(n, fixed=None):
    """Place queens column by column.

    For every future column we maintain a 'domain' = the set of rows
    still allowed.  When we place a queen at (col, row), we delete
    that row from every future column's domain, and also delete the
    two diagonal cells that this queen attacks in those columns.
    If any future column ends up with an EMPTY domain, we backtrack
    immediately - this is FORWARD CHECKING.

    `fixed` is an optional dict {col: row} representing queens the
    user clicked on the GUI before pressing Start.  Those queens
    cannot be moved.
    """
    fixed = dict(fixed or {})
    board = [-1] * n
    domains = [set(range(n)) for _ in range(n)]
    history = []

    # 1) Pre-place fixed queens and update domains
    for col, row in fixed.items():
        board[col] = row
        if not _apply_constraints(domains, col, row, n):
            return [list(board)], False, {"reason": "fixed queens conflict"}
    history.append(list(board))

    # 2) Recursive search
    def recurse(col):
        if col >= n:
            return True
        if board[col] != -1:                          # skip fixed columns
            return recurse(col + 1)

        # Try rows in numeric order (deterministic + easy to follow visually)
        for row in sorted(domains[col]):
            saved = [set(d) for d in domains]
            board[col] = row
            history.append(list(board))               # show placement

            if _apply_constraints(domains, col, row, n):
                if recurse(col + 1):
                    return True

            # backtrack
            board[col] = -1
            for i in range(n):
                domains[i] = saved[i]
            history.append(list(board))               # show removal

        return False

    success = recurse(0)
    return history, success, {"iterations": len(history) - 1}


def _apply_constraints(domains, col, row, n):
    """Remove the cells attacked by the queen at (col, row) from
    every future column's domain.  Return False if any becomes empty."""
    for c in range(col + 1, n):
        diff = c - col
        domains[c].discard(row)              # same row
        domains[c].discard(row + diff)        # diagonal down
        domains[c].discard(row - diff)        # diagonal up
        if not domains[c]:
            return False
    return True
