"""
============================================================
  Part 1 - "The Catcher" Arcade Game
  COMP3600  Intelligent Systems  - Sultan Qaboos University
============================================================

WHAT THIS GAME DOES
-------------------
You control a wooden basket at the bottom of the screen.
Things fall from the sky:

    Green apple   -> +1 point
    Gold coin     -> +5 points
    Red poison    -> -1 life

You start with 3 lives. The game gets faster every 15 seconds.
When lives reach 0, the game shows GAME OVER and you can press
R to restart or ESC to quit.

CONTROLS
--------
    Left / Right arrow keys : move basket
    R                       : restart (only after game over)
    ESC                     : quit

REQUIREMENTS USED FROM THE PROJECT BRIEF
----------------------------------------
- pygame for graphics, input, and game loop
- collision detection with pygame.Rect.colliderect
- screen boundary checks for the player
- score & lives tracking
- game-over state with restart
- difficulty progression (level up every 15 seconds)

HOW TO RUN
----------
    pip install pygame
    python game.py
"""

import sys
import random
import pygame


# ----------------------------- Constants -----------------------------

WIDTH, HEIGHT = 800, 600           # window size
FPS = 60                           # frames per second

# Colors (R, G, B)
BLACK         = (0, 0, 0)
WHITE         = (255, 255, 255)
SKY_BLUE      = (135, 206, 235)
APPLE_GREEN   = (50, 205, 50)
COIN_GOLD     = (255, 215, 0)
POISON_RED    = (220, 20, 60)
BASKET_BROWN  = (139, 90, 43)
BASKET_RIM    = (160, 110, 60)
GRASS_GREEN   = (34, 139, 34)
YELLOW        = (255, 230, 0)

# Player settings
PLAYER_W, PLAYER_H = 90, 50
PLAYER_SPEED = 8

# Falling-object settings
OBJ_SIZE = 30
INITIAL_FALL_SPEED = 3            # pixels per frame
INITIAL_SPAWN_RATE = 60           # frames between spawns at level 1


# --------------------------- Falling Object --------------------------

class FallingObject:
    """One falling item: an apple, a coin, or a poison drop.

    Each object stores:
      - its rectangle (position & size)  --> needed for collisions
      - its falling speed
      - the score change and life change it causes when caught
    """

    def __init__(self, kind, x, speed):
        self.kind = kind
        self.rect = pygame.Rect(x, -OBJ_SIZE, OBJ_SIZE, OBJ_SIZE)
        self.speed = speed
        if kind == "apple":
            self.color = APPLE_GREEN
            self.score_change = 1
            self.life_change = 0
        elif kind == "coin":
            self.color = COIN_GOLD
            self.score_change = 5
            self.life_change = 0
        else:  # poison
            self.color = POISON_RED
            self.score_change = 0
            self.life_change = -1

    def update(self):
        """Move the object one step downward."""
        self.rect.y += self.speed

    def draw(self, surface):
        """Draw the object as a circle with a small white highlight."""
        pygame.draw.circle(surface, self.color,
                           self.rect.center, OBJ_SIZE // 2)
        pygame.draw.circle(surface, WHITE,
                           (self.rect.centerx - 6,
                            self.rect.centery - 6), 4)

    def off_screen(self):
        """True if the object has fallen below the visible area."""
        return self.rect.top > HEIGHT


# ------------------------------ Player -------------------------------

class Player:
    """The basket controlled by the user with the arrow keys."""

    def __init__(self):
        self.rect = pygame.Rect((WIDTH - PLAYER_W) // 2,
                                HEIGHT - PLAYER_H - 30,
                                PLAYER_W, PLAYER_H)

    def move(self, keys):
        """Move left or right based on currently pressed keys, but
        never let the basket leave the screen."""
        if keys[pygame.K_LEFT]:
            self.rect.x -= PLAYER_SPEED
        if keys[pygame.K_RIGHT]:
            self.rect.x += PLAYER_SPEED
        # Screen boundary check (a project requirement):
        self.rect.x = max(0, min(WIDTH - PLAYER_W, self.rect.x))

    def draw(self, surface):
        # basket body
        pygame.draw.rect(surface, BASKET_BROWN, self.rect, border_radius=8)
        # rim on top
        rim = pygame.Rect(self.rect.x - 4, self.rect.y,
                          self.rect.w + 8, 10)
        pygame.draw.rect(surface, BASKET_RIM, rim, border_radius=4)


# --------------------------- Drawing helpers -------------------------

def draw_background(screen):
    """Sky and a strip of grass at the bottom."""
    screen.fill(SKY_BLUE)
    pygame.draw.rect(screen, GRASS_GREEN, (0, HEIGHT - 30, WIDTH, 30))


def draw_hud(screen, font, score, lives, level):
    """Heads-Up Display: score on the left, level in the middle,
    lives on the right."""
    score_txt = font.render(f"Score: {score}", True, BLACK)
    level_txt = font.render(f"Level: {level}", True, BLACK)
    lives_txt = font.render(f"Lives: {lives}", True, BLACK)
    screen.blit(score_txt, (10, 10))
    screen.blit(level_txt, (WIDTH // 2 - 40, 10))
    screen.blit(lives_txt, (WIDTH - 110, 10))


def draw_game_over(screen, font_big, font, score):
    """Dim the screen and show the game over message."""
    overlay = pygame.Surface((WIDTH, HEIGHT))
    overlay.set_alpha(180)
    overlay.fill(BLACK)
    screen.blit(overlay, (0, 0))

    msg1 = font_big.render("GAME OVER", True, YELLOW)
    msg2 = font.render(f"Final Score: {score}", True, WHITE)
    msg3 = font.render("Press R to restart, ESC to quit", True, WHITE)

    screen.blit(msg1, msg1.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 60)))
    screen.blit(msg2, msg2.get_rect(center=(WIDTH // 2, HEIGHT // 2)))
    screen.blit(msg3, msg3.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 40)))


# --------------------------- Game logic ------------------------------

def spawn_object(fall_speed):
    """Create a new falling object with random kind and random x.

    Probability:
      apple  60 %
      poison 25 %
      coin   15 %
    """
    kind = random.choices(
        ["apple", "poison", "coin"],
        weights=[60, 25, 15], k=1)[0]
    x = random.randint(0, WIDTH - OBJ_SIZE)
    speed = fall_speed + (2 if kind == "coin" else 0)  # coins fall faster
    return FallingObject(kind, x, speed)


def initial_state():
    """Return a fresh game state dictionary."""
    return {
        "player":       Player(),
        "objects":      [],
        "score":        0,
        "lives":        3,
        "level":        1,
        "spawn_timer":  0,
        "spawn_rate":   INITIAL_SPAWN_RATE,
        "fall_speed":   INITIAL_FALL_SPEED,
        "level_timer":  0,
        "game_over":    False,
    }


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("The Catcher  -  COMP3600 SQU")
    clock = pygame.time.Clock()

    font     = pygame.font.SysFont("Arial", 22, bold=True)
    font_big = pygame.font.SysFont("Arial", 60, bold=True)

    state = initial_state()

    # ======================== MAIN LOOP =============================
    while True:
        # ---- 1. Handle events --------------------------------------
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                pygame.quit(); sys.exit(0)
            if ev.type == pygame.KEYDOWN:
                if ev.key == pygame.K_ESCAPE:
                    pygame.quit(); sys.exit(0)
                if ev.key == pygame.K_r and state["game_over"]:
                    state = initial_state()

        # ---- 2. Update game state ----------------------------------
        if not state["game_over"]:
            keys = pygame.key.get_pressed()
            state["player"].move(keys)

            # Spawn new objects
            state["spawn_timer"] += 1
            if state["spawn_timer"] >= state["spawn_rate"]:
                state["objects"].append(spawn_object(state["fall_speed"]))
                state["spawn_timer"] = 0

            # Move objects, check collisions, remove dead ones
            for obj in list(state["objects"]):
                obj.update()
                if obj.rect.colliderect(state["player"].rect):
                    state["score"] += obj.score_change
                    state["lives"] += obj.life_change
                    state["objects"].remove(obj)
                elif obj.off_screen():
                    state["objects"].remove(obj)

            # Difficulty ramp every 15 seconds
            state["level_timer"] += 1
            if state["level_timer"] >= FPS * 15:
                state["level"] += 1
                state["fall_speed"] += 1
                state["spawn_rate"] = max(15, state["spawn_rate"] - 6)
                state["level_timer"] = 0

            if state["lives"] <= 0:
                state["game_over"] = True

        # ---- 3. Draw frame -----------------------------------------
        draw_background(screen)
        for obj in state["objects"]:
            obj.draw(screen)
        state["player"].draw(screen)
        draw_hud(screen, font, state["score"],
                 state["lives"], state["level"])
        if state["game_over"]:
            draw_game_over(screen, font_big, font, state["score"])

        pygame.display.flip()
        clock.tick(FPS)


if __name__ == "__main__":
    main()
