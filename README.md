#  Intelligent Systems — Artificial Intelligence & Game Suite

This repository contains a comprehensive suite of interactive games and classic Artificial Intelligence (AI) search algorithms developed .

The project is split into two primary segments: an interactive arcade game utilizing dynamic state adjustments, and advanced state-space search architectures addressing resource-constrained navigation and constraint satisfaction problems (CSPs).

---

## 🎮 Repository Overview & Features

### Part 1: "The Catcher" Arcade Game (`game.py`)
A fast-paced interactive arcade engine built entirely on top of **Pygame**. 
* **Mechanics:** The player manages a boundary-checked basket at the base of the screen to capture falling objects (Green Apples for `+1` point, Gold Coins for `+5` points) while actively avoiding Red Poison items (`-1` life).
* **AI & Progression Dynamics:** Features a difficulty ramp algorithm that dynamically speeds up falling velocities and drops the spawn-latency every 15 seconds to simulate progressive operational stress.
* **State Engine:** Includes tracking matrices for life depletion, automated restart capabilities (`R`), and localized graphical heads-up displays (HUD).

### Part 2 - Task 1: Battery-Aware Drone Search (`drone_search.py`)
An implementation of state-space grid navigation dealing with strict internal resource depletion.
* **The Problem:** A drone must navigate a randomized $20 \times 20$ grid-maze from the bottom-right corner to the top-left coordinate target. Every directional translation costs exactly 1 unit of battery power.
* **Dynamic Environment:** The maze seeds 6 charging stations across randomized map nodes. Reaching a station coordinates a complete battery refresh.
* **Optimization & Pruning:** To prevent infinite looping or unoptimized paths, states are mapped as a compound tuple: `(cell, battery_level)`. The engine tracks history using a `highest_battery_seen` dictionary, aggressively pruning search states if a node is re-visited with a lesser or equal charge than previously recorded.

### Part 2 - Task 2: Interactive N-Queens Solver (`nqueens_gui.py` & `algorithms.py`)
An interactive visualization interface mapping three key AI problem-solving strategies to resolve the classic $N$-Queens constraint matrix ($N = 4, 8, \text{ or } 12$).
* **Stochastic Hill Climbing:** A local search iteration that randomly scans candidate neighbor columns to iteratively decrease pair-wise queen conflicts ($h$), using automated side-step logic to navigate past local optima.
* **Simulated Annealing:** A thermodynamic local search methodology that accepts worse configuration alternatives early in the runtime cycle based on a temperature probability formula ($P = e^{\Delta E / T}$), cooling down smoothly to isolate global minimums.
* **Backtracking with Forward Checking:** A systematic Depth-First Search (DFS) constraint satisfaction pipeline. Every time a queen is tentatively positioned down a column, the engine aggressively updates future columns' remaining valid spatial domains, collapsing paths early via forward validation checks if any future domain hits 0 elements.

---

## 🛠️ Tech Stack & Dependencies

The complete codebase is engineered in **Python 3.x** and relies on the following structural frameworks:
* **`pygame`**: Handles the full suite of window rendering canvas assets, collision tracking bounding boxes (`Rect.colliderect`), and mouse/keyboard interaction events.
* **`pyamaze`**: Provides the structural backbone and visual rendering engine for the 2D maze configurations.
* **`math` & `random`**: Vectorized randomized asset drops, temperature cooling mathematics, and randomized search initialization arrays.

---

## 🏃‍♂️ How to Run the Applications

### 1. Set Up Environment
Ensure you have Python installed, then fetch the core graphical dependencies via terminal pip:
```bash
pip install pygame openpyxl
