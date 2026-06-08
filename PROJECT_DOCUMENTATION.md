# COMP3600 — Intelligent Systems Project Documentation
**Sultan Qaboos University — Department of Computer Science**

> This document explains the whole project in plain language so you can
> defend every line of code in the oral viva. Read it once carefully —
> by the end you will be able to explain Part 1, Part 2 Task 1, and
> Part 2 Task 2 to anyone, including a child, including the examiner.

---

## 1. Folder layout

```
SQU-COMP3600-Project/
├── Part1_Game/
│   └── game.py                    -> The Catcher arcade game
├── Part2_Task1_Drone/
│   └── drone_search.py            -> Battery-aware maze search
├── Part2_Task2_NQueens/
│   ├── algorithms.py              -> The 3 algorithms (search engine)
│   └── nqueens_gui.py             -> Pygame GUI (front-end)
├── requirements.txt               -> External libraries
└── PROJECT_DOCUMENTATION.md       -> This file
```

Each `.py` file is **self-contained** and **runs independently**.

---

## 2. How to install and run

### One-time setup

```
pip install -r requirements.txt
```

(or if you prefer per-package: `pip install pygame pyamaze`)

### Run the three programs

```
# Part 1 - the arcade game
python Part1_Game/game.py

# Part 2 Task 1 - the drone in the maze
python Part2_Task1_Drone/drone_search.py

# Part 2 Task 2 - the N-Queens GUI
cd Part2_Task2_NQueens
python nqueens_gui.py
```

> **Tip for VS Code:** open the *folder* `SQU-COMP3600-Project`,
> then right-click any `.py` file and choose **Run Python File in Terminal**.
> The N-Queens GUI must be launched from inside `Part2_Task2_NQueens`
> so that `from algorithms import ...` resolves.

---

## 3. Part 1 — "The Catcher" (`game.py`)

### Idea in one sentence
A basket at the bottom catches falling apples and coins (good) and
avoids poison drops (bad). Score and lives are shown on top.

### Game elements

| Element       | Effect                |
| ------------- | --------------------- |
| Green apple   | +1 score              |
| Gold coin     | +5 score              |
| Red poison    | -1 life (start with 3)|

The game speeds up every 15 seconds (level up — more spawns, faster fall).
When lives reach 0 you see **GAME OVER**. Press **R** to restart.

### Pygame concepts used (so you can defend them in viva)

1. `pygame.init()` — sets up the library.
2. `pygame.display.set_mode((WIDTH, HEIGHT))` — opens a window.
3. **Game loop**: handle events → update state → draw frame → `tick(FPS)`.
4. **Collision**: `pygame.Rect.colliderect` between the basket and each
   falling object.
5. **Boundary check**: `self.rect.x = max(0, min(WIDTH - PLAYER_W, ...))`
   — the basket can never leave the screen.
6. **Random spawning** with weighted probability via `random.choices`.

### Why apples are most common, coins are rarest
The brief asks for "good" and "bad" objects. Coins must be rewarding,
so they are rare (15%) but worth +5. Apples are the regular reward
(60%, +1). Poison is frequent enough (25%) to make the game challenging
but not impossible.

---

## 4. Part 2 Task 1 — Resource-Aware Drone (`drone_search.py`)

### Problem in plain words
A drone starts at the bottom-right of a 20×20 maze and must reach the
top-left. It only has a small battery; every move costs 1 unit. There
are 6 charging stations randomly placed; visiting one fully recharges
the drone.

### Why a normal maze search is not enough
In a normal maze BFS, a cell is visited once. Here the same cell can
be visited at battery=10 or battery=2 — these are **different**
situations because one of them might still reach the goal and the
other might not. So the **state** must include the battery:

```
state = (cell, battery)
```

### The pruning trick (this is graded — explain it in the viva!)
We keep a dictionary `highest_battery_seen[cell]`. Before adding a new
candidate `(cell, b)` to the frontier, we check:

```
if b <= highest_battery_seen[cell]:
    skip   # an older visit already had as much (or more) battery
else:
    record b and explore
```

**Why is this correct?** If we previously stood on this exact cell with
at least as much battery, anything we can do now we could have done
then. So the new node cannot lead to a strictly better outcome — we
can drop it without losing optimality. This keeps the frontier finite
and the search fast.

### What happens on failure
If no `(goal, b)` state is ever reached, we still want to show
something useful. While searching, we track the state whose cell is
*closest* to the goal in Manhattan distance. On failure we follow the
parent pointers from that closest state back to the start and draw
the path in **RED**. On success the path is drawn in **CYAN**.

### Pyamaze visualisation pieces
- `m = maze(20, 20); m.CreateMaze(loopPercent=30)` — multi-path maze.
- `agent(m, r, c, shape='square', filled=True, color=COLOR.green)` —
  green markers for charging stations.
- `agent(m, *start, shape='arrow', footprints=True, color=...)` — drone.
- `m.tracePath({drone: path}, delay=80)` — animates the drone walking.
- `textLabel(m, 'Initial battery', INITIAL_BATTERY)` — labels.

### Console output for your demo
The script also prints:
- initial battery
- list of station cells
- number of states expanded (search effort)
- path length
- SUCCESS / FAILED
- the actual path

You can read these out in the viva when the maze window is on screen.

### Tuning advice
`INITIAL_BATTERY = 25` is a good demo value: some random mazes succeed
(cyan), some fail (red). If you want **only** success, raise it to 80.
If you want a guaranteed failure for the report, lower it to 5.

---

## 5. Part 2 Task 2 — N-Queens (`algorithms.py` + `nqueens_gui.py`)

### Quick reminder of the puzzle
Place N queens on an N×N chessboard so that no two queens attack each
other (no shared row, column, or diagonal). For N=8 there are 92
solutions. We only need to find ONE.

### Board representation
A list of length N where `board[c] = r` means "queen in column c at row
r" (one queen per column, so columns can never collide — only rows and
diagonals can).

### The heuristic `attacking_pairs(board)`
Counts unordered pairs of queens that attack each other on rows or
diagonals. The goal is heuristic value **0**.

---

### 5.A Stochastic Hill Climbing (Category A)

**Idea in one sentence:** at each step, look at every neighbour that
strictly improves the heuristic and pick ONE of them uniformly at
random.

**Why "stochastic"?** Plain hill climbing always picks the best
neighbour; stochastic HC randomises among the improving ones. This
gives more diverse trajectories.

**Stopping conditions**
- `attacking_pairs == 0` → solution!
- no improving neighbour exists → **local optimum** (stuck).

**Limitation to mention in the viva:** HC has no way to escape a
local optimum. For 8-queens it succeeds about 14% of the time from
random starts; that's why simulated annealing is in the project too.

---

### 5.B Simulated Annealing (Category B — mandatory)

**Idea in one sentence:** like hill climbing, but accept a worse move
with probability `exp(-dE / T)`, where T cools over time.

**Behaviour over time**
- High T (early) → accepts almost any move → behaves like a random walk
  → escapes local optima.
- Low T (late) → only accepts improving moves → behaves like greedy
  hill climbing → settles into a solution.

**Parameters in our code** (`simulated_annealing(board, T0=4.0, alpha=0.995)`):
- `T0 = 4.0`: starting temperature.
- `alpha = 0.995`: geometric cooling rate per step.
- `max_iters = 20 000`: safety cap.

**Why these numbers?** With `dE` typically between 1 and 4 for an
8-queens neighbour move, `exp(-dE/T)` at T=4 gives ≈0.78–0.37 (lots
of acceptance). After ~1 000 steps T drops to ~0.027 and only strict
improvements survive. This balance reliably solves 8-queens within a
few thousand steps.

---

### 5.C Backtracking + Forward Checking (Category C)

**Idea in one sentence:** place queens column by column; whenever you
place one, immediately remove the cells it attacks from every future
column's set of possibilities; if any future column ends up empty,
backtrack right away.

**Why "forward checking"?** In plain backtracking we only realise we
made a bad choice when we hit a wall later. Forward checking detects
the contradiction immediately, saving lots of wasted recursion.

**The data structure**
```
domains = [ {0,1,2,...,N-1},   # column 0
            {0,1,2,...,N-1},   # column 1
            ...
            {0,1,2,...,N-1} ]  # column N-1
```
When we place a queen at `(col, row)` we run, for every `c > col`:
- remove `row`           (same row attack)
- remove `row + (c-col)` (one diagonal)
- remove `row - (c-col)` (other diagonal)
If any `domains[c]` becomes empty → backtrack.

**Why it’s elegant on screen:** the GUI's animation shows the queens
appearing column by column, and when we backtrack the queen disappears
again. Very intuitive.

---

### 5.D The GUI (`nqueens_gui.py`)

**Top buttons**
- **N=4 / N=8 / N=12** — choose board size; resets state.
- **Stochastic HC / Sim. Annealing / Backtrack+FC** — choose algorithm.

**Click the board**
- For HC and SA: clicked queens form the **starting board**.
- For Backtracking + FC: clicked queens are **fixed** (drawn red).
  The algorithm must keep them in place and solve around them.

**Bottom buttons**
- **Start** — runs the chosen algorithm and animates it step by step.
- **Reset** — clears the board.
- **Randomize** — fills every column with a random row (good for HC/SA).

**Live status bar**
- Current N
- Attacking pairs (with `(partial)` label if some columns are empty)
- Step counter `step_idx / total_steps`
- Status: *Solving... / Solution Found! / Stuck (...)*

**How animation works internally**
Every algorithm returns a `history` — a list of board snapshots, one per
step. The main loop just replays those snapshots one frame at a time.
`anim_delay = 3` means a new step is shown every 3 GUI frames at 60 fps,
i.e. about 20 steps per second.

---

## 6. Things to double-check before the demo

1. **Both pygame and pyamaze are installed.** Run
   `pip install pygame pyamaze`. Pyamaze pops up a small Tk window.
2. **Run each file once before the demo.** It builds confidence and
   reveals if your machine has a missing library.
3. **N-Queens GUI must be launched from inside `Part2_Task2_NQueens`**
   (or VS Code with that folder set as the working directory) because
   `nqueens_gui.py` does `from algorithms import ...`.
4. **Drone visualisation needs a graphical Python**. On Windows the
   normal `python.exe` works; on a headless server it would not.

---

## 7. What to say in the oral presentation (suggested script)

> "I structured the project into three independent files so each part
> can be opened, explained and demonstrated on its own.
>
> Part 1 is *The Catcher*, a Pygame arcade game where the player moves
> a basket to catch falling rewards and avoid poison. It demonstrates
> collision detection, screen-boundary handling, and a finite-state game
> loop with a difficulty ramp.
>
> Part 2 Task 1 extends maze BFS to handle a *resource constraint*:
> the drone's battery. The state is `(cell, battery)`, and we prune
> using `highest_battery_seen[cell]` — a dominance check that keeps the
> search optimal and finite. On success the path is cyan; on failure we
> still show the closest-reached path in red, because partial progress
> is informative.
>
> Part 2 Task 2 is the N-Queens GUI. I implemented Stochastic Hill
> Climbing (which sometimes gets stuck in local optima — I can show
> that live), Simulated Annealing (which escapes them by accepting
> downhill moves with cooling probability), and Backtracking with
> Forward Checking (which prunes future domains immediately and is
> guaranteed complete). The GUI lets the examiner click any cells
> first to set up a custom problem before pressing Start."

---

## 8. Quick reference — algorithm complexities

| Algorithm                | Worst case    | Notes                                  |
|--------------------------|---------------|----------------------------------------|
| Stochastic Hill Climbing | O(I · N²)     | I iterations × generating neighbours   |
| Simulated Annealing      | O(I)          | I iterations, one neighbour per step   |
| Backtracking + FC        | O(N!) worst   | But forward checking prunes early      |
| Battery-aware BFS        | O(R·C·B)      | cells × battery levels states          |

(R, C are maze dimensions, B = INITIAL_BATTERY)

---

*End of documentation. Good luck on the viva — you've got this.*
