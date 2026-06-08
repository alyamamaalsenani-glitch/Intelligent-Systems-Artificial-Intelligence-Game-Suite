"""
====================================================================
  Part 2 - Task 2 : Interactive N-Queens GUI
  COMP3600  Intelligent Systems  - Sultan Qaboos University
====================================================================

This program is the interactive front-end. The actual search
logic lives in algorithms.py.

WHAT YOU CAN DO IN THE GUI
--------------------------
    1.  Choose N : 4, 8 or 12 (top buttons).
    2.  Choose an algorithm:
            - Stochastic Hill Climbing
            - Simulated Annealing
            - Backtracking + Forward Checking
    3.  Click any cell to place / remove a queen.
            * For Stochastic HC and Simulated Annealing the clicked
              queens are used as the STARTING board.
            * For Backtracking they are FIXED queens that the
              algorithm must keep in place while solving.
    4.  Press Start  : run and animate the chosen algorithm.
       Press Reset  : clear the board.
       Press Random : fill columns with random rows (HC / SA).
    5.  Watch the bottom panel:  attacking pairs, step counter,
       and final status (Solution Found! / Stuck / Conflict).

HOW TO RUN
----------
    pip install pygame
    python nqueens_gui.py
"""

import sys
import pygame

from algorithms import (
    attacking_pairs,
    random_board,
    stochastic_hill_climbing,
    simulated_annealing,
    backtracking_forward_checking,
)


# ============================================================
#  Layout & colour constants
# ============================================================

WIN_W, WIN_H        = 900, 800
TOP_PANEL_H         = 60
TITLE_Y             = 70
BOARD_TOP, BOARD_BOTTOM = 110, 660
ACTION_PANEL_Y      = 670
STATUS_PANEL_Y      = 730

LIGHT_SQ            = (240, 217, 181)
DARK_SQ             = (181, 136, 99)
QUEEN               = (35, 35, 35)
QUEEN_FIXED         = (160, 30, 30)        # red queen for user-placed
BOARD_BORDER        = (30, 30, 30)
BG                  = (245, 245, 250)
PANEL               = (220, 224, 232)
BUTTON              = (90, 130, 200)
BUTTON_HOVER        = (110, 150, 220)
BUTTON_ACTIVE       = (60, 100, 170)
BUTTON_BORDER       = (40, 60, 100)
TEXT                = (15, 15, 20)
TEXT_LIGHT          = (255, 255, 255)
GREEN               = (45, 160, 60)
RED                 = (200, 50, 50)


# ============================================================
#  Tiny Button class
# ============================================================

class Button:
    def __init__(self, rect, label, callback):
        self.rect = pygame.Rect(rect)
        self.label = label
        self.callback = callback
        self.active = False

    def draw(self, surf, font, mouse):
        if self.active:
            color = BUTTON_ACTIVE
        elif self.rect.collidepoint(mouse):
            color = BUTTON_HOVER
        else:
            color = BUTTON
        pygame.draw.rect(surf, color, self.rect, border_radius=8)
        pygame.draw.rect(surf, BUTTON_BORDER, self.rect, 2, border_radius=8)
        txt = font.render(self.label, True, TEXT_LIGHT)
        surf.blit(txt, txt.get_rect(center=self.rect.center))

    def click(self, pos):
        if self.rect.collidepoint(pos):
            self.callback()
            return True
        return False


# ============================================================
#  Main program
# ============================================================

def main():
    pygame.init()
    screen = pygame.display.set_mode((WIN_W, WIN_H))
    pygame.display.set_caption("N-Queens Solver  -  COMP3600 SQU")
    clock = pygame.time.Clock()

    font     = pygame.font.SysFont("Arial", 18, bold=True)
    big_font = pygame.font.SysFont("Arial", 28, bold=True)

    # -------- Mutable state held in a dict for clarity ---------
    state = {
        "N":            8,
        "algo":         "shc",          # 'shc', 'sa', or 'bt'
        "board":        [-1] * 8,       # currently displayed board
        "fixed":        {},             # user-placed queens
        "history":      [],
        "step_idx":     0,
        "playing":      False,
        "status":       "Idle",
        "info":         {},
        "anim_delay":   3,              # GUI frames between animation steps
        "anim_counter": 0,
    }

    # -------- Callbacks that change state ---------------------
    def set_n(n):
        state.update({
            "N": n, "board": [-1] * n, "fixed": {},
            "history": [], "step_idx": 0, "playing": False,
            "status": "Idle", "info": {},
        })

    def set_algo(a):
        state["algo"] = a

    def reset():
        n = state["N"]
        state.update({
            "board": [-1] * n, "fixed": {},
            "history": [], "step_idx": 0, "playing": False,
            "status": "Idle", "info": {},
        })

    def randomize():
        state.update({
            "board": random_board(state["N"]), "fixed": {},
            "history": [], "step_idx": 0, "playing": False,
            "status": "Idle", "info": {},
        })

    def start():
        if state["playing"]:
            return
        algo = state["algo"]
        if algo == "shc":
            board = list(state["board"])
            if all(v == -1 for v in board):
                board = random_board(state["N"])
            history, success, info = stochastic_hill_climbing(board)
        elif algo == "sa":
            board = list(state["board"])
            if all(v == -1 for v in board):
                board = random_board(state["N"])
            history, success, info = simulated_annealing(board)
        else:  # bt
            history, success, info = backtracking_forward_checking(
                state["N"], state["fixed"])

        state["history"]  = history
        state["step_idx"] = 0
        state["playing"]  = True
        state["status"]   = "Solving..."
        info["success"]   = success
        state["info"]     = info

    # -------- Build buttons -----------------------------------
    n_buttons = []
    for i, n in enumerate([4, 8, 12]):
        n_buttons.append(
            Button((20 + i * 80, 13, 70, 34), f"N={n}",
                   lambda nn=n: set_n(nn)))

    algo_buttons = []
    algo_specs = [("shc", "Stochastic HC"),
                  ("sa",  "Sim. Annealing"),
                  ("bt",  "Backtrack+FC")]
    for i, (key, lab) in enumerate(algo_specs):
        algo_buttons.append(
            Button((290 + i * 165, 13, 155, 34), lab,
                   lambda kk=key: set_algo(kk)))

    btn_start  = Button((WIN_W // 2 - 220, ACTION_PANEL_Y + 5, 130, 50),
                        "Start", start)
    btn_reset  = Button((WIN_W // 2 - 65,  ACTION_PANEL_Y + 5, 130, 50),
                        "Reset", reset)
    btn_random = Button((WIN_W // 2 + 90,  ACTION_PANEL_Y + 5, 130, 50),
                        "Randomize", randomize)

    # -------- Geometry helpers --------------------------------
    def board_geom():
        n = state["N"]
        max_size = BOARD_BOTTOM - BOARD_TOP - 10
        cell = max_size // n
        size = cell * n
        x0 = (WIN_W - size) // 2
        y0 = BOARD_TOP + (max_size - size) // 2 + 5
        return x0, y0, cell

    def cell_at(pos):
        x0, y0, cell = board_geom()
        n = state["N"]
        cx, cy = pos
        if x0 <= cx < x0 + cell * n and y0 <= cy < y0 + cell * n:
            return (cx - x0) // cell, (cy - y0) // cell    # col, row
        return None

    # -------- Drawing helpers ---------------------------------
    def draw_board():
        x0, y0, cell = board_geom()
        n = state["N"]
        # squares
        for r in range(n):
            for c in range(n):
                color = LIGHT_SQ if (r + c) % 2 == 0 else DARK_SQ
                pygame.draw.rect(screen, color,
                                 (x0 + c * cell, y0 + r * cell, cell, cell))
        # queens
        for c, r in enumerate(state["board"]):
            if r == -1:
                continue
            cx = x0 + c * cell + cell // 2
            cy = y0 + r * cell + cell // 2
            color = QUEEN_FIXED if c in state["fixed"] else QUEEN
            # body (circle) + crown (triangle)
            pygame.draw.circle(screen, color,
                               (cx, cy + cell // 8), cell // 3)
            crown = [
                (cx - cell // 3, cy - cell // 6),
                (cx,             cy - cell // 2 + 4),
                (cx + cell // 3, cy - cell // 6),
            ]
            pygame.draw.polygon(screen, color, crown)
        # border
        pygame.draw.rect(screen, BOARD_BORDER,
                         (x0, y0, cell * n, cell * n), 3)

    def sync_active():
        for b in n_buttons:
            b.active = (int(b.label.split("=")[1]) == state["N"])
        for key, b in zip(["shc", "sa", "bt"], algo_buttons):
            b.active = (key == state["algo"])

    def algo_long_name():
        return {"shc": "Stochastic Hill Climbing",
                "sa":  "Simulated Annealing",
                "bt":  "Backtracking + Forward Checking"}[state["algo"]]

    # ============================================================
    #  Main loop
    # ============================================================
    while True:
        # ---- events ----
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                pygame.quit(); sys.exit(0)
            if ev.type == pygame.KEYDOWN and ev.key == pygame.K_ESCAPE:
                pygame.quit(); sys.exit(0)
            if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                clicked = False
                for b in (n_buttons + algo_buttons +
                          [btn_start, btn_reset, btn_random]):
                    if b.click(ev.pos):
                        clicked = True
                        break
                if not clicked and not state["playing"]:
                    pos = cell_at(ev.pos)
                    if pos is not None:
                        col, row = pos
                        if state["board"][col] == row:
                            state["board"][col] = -1
                            state["fixed"].pop(col, None)
                        else:
                            state["board"][col] = row
                            state["fixed"][col] = row

        # ---- animation tick ----
        if state["playing"] and state["history"]:
            state["anim_counter"] += 1
            if state["anim_counter"] >= state["anim_delay"]:
                state["anim_counter"] = 0
                if state["step_idx"] < len(state["history"]):
                    state["board"] = list(state["history"][state["step_idx"]])
                    state["step_idx"] += 1
                else:
                    state["playing"] = False
                    if state["info"].get("success"):
                        state["status"] = "Solution Found!"
                    else:
                        reason = state["info"].get("reason", "no solution found")
                        state["status"] = f"Stuck ({reason})"

        # ---- draw ----
        screen.fill(BG)
        pygame.draw.rect(screen, PANEL, (0, 0, WIN_W, TOP_PANEL_H))
        pygame.draw.rect(screen, PANEL,
                         (0, ACTION_PANEL_Y, WIN_W, WIN_H - ACTION_PANEL_Y))

        sync_active()
        mouse = pygame.mouse.get_pos()
        for b in (n_buttons + algo_buttons +
                  [btn_start, btn_reset, btn_random]):
            b.draw(screen, font, mouse)

        # title (with current algorithm)
        title = big_font.render(f"N-Queens Solver  -  {algo_long_name()}",
                                True, TEXT)
        screen.blit(title, title.get_rect(center=(WIN_W // 2, TITLE_Y + 15)))

        draw_board()

        # status info
        h = attacking_pairs(state["board"])
        all_placed = all(v != -1 for v in state["board"])
        h_text = str(h) if all_placed else f"{h} (partial)"
        total = max(0, len(state["history"]))
        status_color = (GREEN if "Found" in state["status"]
                        else RED if "Stuck" in state["status"]
                        else TEXT)
        info_lines = [
            (f"N = {state['N']}", TEXT),
            (f"Attacking pairs: {h_text}", TEXT),
            (f"Step: {state['step_idx']} / {total}", TEXT),
            (f"Status: {state['status']}", status_color),
        ]
        for i, (line, color) in enumerate(info_lines):
            txt = font.render(line, True, color)
            screen.blit(txt, (20 + i * 220, STATUS_PANEL_Y + 18))

        pygame.display.flip()
        clock.tick(60)


if __name__ == "__main__":
    main()
