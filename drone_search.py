"""
====================================================================
  Part 2 - Task 1 : Resource-Aware Drone Search
  COMP3600  Intelligent Systems  - Sultan Qaboos University
====================================================================

PROBLEM (from the project brief)
--------------------------------
A drone must travel through a 20 x 20 maze from the bottom-right
cell (start) to the top-left cell (goal).

  * Each move costs ONE unit of battery.
  * There are 6 charging stations placed at random.
    Visiting one fully recharges the battery.
  * If the battery hits 0 before the goal is reached, the search
    fails.

The state is therefore NOT just the cell - the same cell with a
different battery level is a different situation. So:

      STATE  =  (cell, battery)

PRUNING (key idea from the brief)
---------------------------------
We keep a dictionary  highest_battery_seen[cell]  that remembers
the largest battery level we have ever recorded at that cell.
A new candidate state (cell, b) is pruned if  b <= highest_battery_seen[cell].
Reason: if we already reached the same cell with at least as much
battery, the older path can do everything the new one can - so the
new state cannot lead to a better outcome.

OUTPUT
------
  - SUCCESS : the drone reaches the goal.   Path is drawn in CYAN.
  - FAILED  : the drone runs out of battery.  We then trace the
              path to the cell that came CLOSEST (in Manhattan
              distance) to the goal, and draw it in RED.

HOW TO RUN
----------
    pip install pyamaze
    python drone_search.py
"""

from collections import deque
import random

from pyamaze import maze, agent, COLOR, textLabel


# --------------------------- Settings --------------------------------

ROWS, COLS        = 20, 20
NUM_STATIONS      = 6
INITIAL_BATTERY   = 25      # tuned so some runs succeed, some fail
LOOP_PERCENT      = 30      # multi-path maze (more interesting)
ANIMATION_DELAY   = 80      # milliseconds between drone steps


# ----------------------- Helper functions ----------------------------

def manhattan(a, b):
    """Manhattan distance between two cells (r,c)."""
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def get_neighbors(m, cell):
    """Cells reachable from `cell` (i.e. the door is open in pyamaze).

    pyamaze's m.maze_map[cell] is a dict like {'E':1,'W':0,'N':0,'S':1}
    where 1 means 'door open'.
    """
    r, c = cell
    walls = m.maze_map[cell]
    nbrs = []
    if walls['E'] == 1: nbrs.append((r,     c + 1))
    if walls['W'] == 1: nbrs.append((r,     c - 1))
    if walls['N'] == 1: nbrs.append((r - 1, c))
    if walls['S'] == 1: nbrs.append((r + 1, c))
    return nbrs


# --------------------- Battery-aware BFS -----------------------------

def battery_aware_search(m, start, goal, stations, init_battery):
    """BFS over (cell, battery) states.

    Returns
    -------
    success         : True / False
    path_cells      : list of cells from start to goal (or to the
                      closest-reached cell on failure)
    expanded        : how many states we popped from the frontier
    """
    stations = set(stations)

    # parent maps every state to the (state, action) that produced it
    parent = {(start, init_battery): None}

    # pruning dictionary
    highest_battery_seen = {start: init_battery}

    # Track the state whose cell is closest to the goal.
    # Used only when the search fails (so we still draw something useful).
    closest_state = (start, init_battery)
    closest_dist  = manhattan(start, goal)

    frontier = deque([(start, init_battery)])
    expanded = 0

    while frontier:
        state = frontier.popleft()
        cell, battery = state
        expanded += 1

        # Goal test
        if cell == goal:
            path = _reconstruct_path(parent, state)
            return True, path, expanded

        # Update closest tracker
        d = manhattan(cell, goal)
        if d < closest_dist:
            closest_dist  = d
            closest_state = state

        # No moves possible if the battery is empty
        if battery <= 0:
            continue

        # Expand neighbours
        for nb in get_neighbors(m, cell):
            new_battery = battery - 1
            if nb in stations:
                new_battery = init_battery   # full recharge

            # ---- pruning: have we been at `nb` with as-good-or-better battery? ----
            prev = highest_battery_seen.get(nb, -1)
            if new_battery <= prev:
                continue
            highest_battery_seen[nb] = new_battery

            new_state = (nb, new_battery)
            if new_state not in parent:
                parent[new_state] = state
                frontier.append(new_state)

    # ---- search failed : reconstruct path to the closest state ----
    path = _reconstruct_path(parent, closest_state)
    return False, path, expanded


def _reconstruct_path(parent, end_state):
    """Walk parent links from `end_state` back to the start."""
    path = []
    cur = end_state
    while cur is not None:
        path.append(cur[0])
        cur = parent[cur]
    path.reverse()
    return path


# --------------------------- Visualisation ---------------------------

def visualise(m, start, stations, success, path, expanded):
    """Draw stations (green), trace the drone (cyan / red),
    and print labels."""
    # Charging stations: green filled squares
    for (r, c) in stations:
        agent(m, r, c, shape='square', filled=True, color=COLOR.green)

    # Drone
    color = COLOR.cyan if success else COLOR.red
    drone = agent(m, *start, shape='arrow',
                  footprints=True, color=color)

    # Trace the path step by step
    m.tracePath({drone: path}, delay=ANIMATION_DELAY)

    # On-screen labels
    textLabel(m, 'Initial battery',  INITIAL_BATTERY)
    textLabel(m, 'Stations',         NUM_STATIONS)
    textLabel(m, 'States expanded',  expanded)
    textLabel(m, 'Path length',      len(path))
    textLabel(m, 'Result', 'SUCCESS' if success else 'FAILED')


# ------------------------------ Main ---------------------------------

def main():
    m = maze(ROWS, COLS)
    m.CreateMaze(loopPercent=LOOP_PERCENT)

    start = (ROWS, COLS)        # bottom-right
    goal  = (1, 1)              # top-left

    # Pick 6 random charging stations (not on start or goal)
    candidates = [(r, c) for r in range(1, ROWS + 1)
                          for c in range(1, COLS + 1)
                  if (r, c) != start and (r, c) != goal]
    stations = random.sample(candidates, NUM_STATIONS)

    success, path, expanded = battery_aware_search(
        m, start, goal, stations, INITIAL_BATTERY)

    # ---- Console output (so you can read it during the demo) ----
    bar = '=' * 60
    print(bar)
    print(' DRONE SEARCH RESULT')
    print(bar)
    print(f'  Initial battery   : {INITIAL_BATTERY}')
    print(f'  Charging stations : {stations}')
    print(f'  States expanded   : {expanded}')
    print(f'  Path length       : {len(path)}')
    print(f'  Result            : {"SUCCESS" if success else "FAILED"}')
    print(f'  Path              : {path}')
    print(bar)

    visualise(m, start, stations, success, path, expanded)
    m.run()


if __name__ == "__main__":
    main()
