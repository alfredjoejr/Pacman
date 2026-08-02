"""
Game constants, color palette, and configuration values.

All visual tuning knobs live here so the rest of the codebase stays
clean and every module pulls from a single source of truth.
"""

import enum


# ──────────────────────────── Window & Display ────────────────────────────

WINDOW_TITLE = "PAC-MAN"
WINDOW_WIDTH = 800
WINDOW_HEIGHT = 900
FPS = 60

# ──────────────────────────── Maze Grid ───────────────────────────────────

TILE_SIZE = 24
MAZE_COLS = 28
MAZE_ROWS = 31
MAZE_OFFSET_X = (WINDOW_WIDTH - MAZE_COLS * TILE_SIZE) // 2   # 64
MAZE_OFFSET_Y = 100   # HUD occupies the top 100 px


# ──────────────────────────── Tile Types ──────────────────────────────────

class Tile(enum.IntEnum):
    DOT = 0
    WALL = 1
    POWER_PELLET = 2
    EMPTY = 3           # walkable, no pellet
    GHOST_HOUSE = 4
    GHOST_GATE = 5
    VOID = 6            # outside the maze – not rendered
    TUNNEL = 7


# ──────────────────────────── Game States ─────────────────────────────────

class GameState(enum.Enum):
    MENU = "menu"
    PLAYING = "playing"
    PAUSED = "paused"
    GAME_OVER = "game_over"
    READY = "ready"      # brief "READY!" overlay before play begins


# ──────────────────────────── Directions ──────────────────────────────────

class Direction(enum.Enum):
    UP = (0, -1)
    DOWN = (0, 1)
    LEFT = (-1, 0)
    RIGHT = (1, 0)
    NONE = (0, 0)


# ══════════════════════════════════════════════════════════════════════════
#  COLOR PALETTE  –  Neon‐Arcade theme
# ══════════════════════════════════════════════════════════════════════════

# Background
BG_COLOR = (10, 10, 30)
BG_GRADIENT_TOP = (5, 5, 25)
BG_GRADIENT_BOTTOM = (15, 10, 40)

# Maze walls – electric neon blue
WALL_COLOR = (30, 80, 220)
WALL_GLOW_COLOR = (60, 120, 255)
WALL_OUTER_GLOW = (30, 60, 180, 80)

# Dots
DOT_COLOR = (255, 220, 180)
DOT_GLOW_COLOR = (255, 240, 200, 60)
DOT_RADIUS = 2

# Power pellets
POWER_PELLET_COLOR = (255, 220, 150)
POWER_PELLET_GLOW = (255, 200, 100)
POWER_PELLET_RADIUS = 6

# Pac‑Man
PACMAN_COLOR = (255, 230, 0)
PACMAN_DARK = (220, 180, 0)
PACMAN_MOUTH_COLOR = BG_COLOR

# Ghost body colours per personality
GHOST_COLORS = {
    "blinky": {"body": (255, 50, 50),   "dark": (200, 20, 20)},
    "pinky":  {"body": (255, 150, 200), "dark": (220, 100, 160)},
    "inky":   {"body": (0, 230, 255),   "dark": (0, 180, 220)},
    "clyde":  {"body": (255, 180, 50),  "dark": (220, 140, 20)},
}

# Ghost common
GHOST_EYE_WHITE = (255, 255, 255)
GHOST_EYE_PUPIL = (40, 40, 180)
GHOST_FRIGHTENED_COLOR = (30, 30, 220)
GHOST_FRIGHTENED_DARK = (20, 20, 160)
GHOST_FRIGHTENED_FLASH = (255, 255, 255)

# Ghost‑house gate
GATE_COLOR = (255, 180, 200)

# HUD
HUD_TEXT_COLOR = (255, 255, 255)
HUD_SCORE_COLOR = (255, 255, 100)
HUD_HIGH_SCORE_COLOR = (200, 200, 200)

# UI / Screens
TITLE_COLOR = (255, 230, 0)
TITLE_GLOW = (255, 200, 0)
READY_COLOR = (255, 255, 0)
GAME_OVER_COLOR = (255, 50, 50)
PAUSE_OVERLAY_ALPHA = 150
MENU_TEXT_COLOR = (200, 200, 255)


# ──────────────────────────── Entity Spawns ───────────────────────────────
# (col, row) in maze‑grid coordinates

PACMAN_START = (14, 23)

GHOST_STARTS = {
    "blinky": (14, 11),
    "pinky":  (14, 14),
    "inky":   (12, 14),
    "clyde":  (16, 14),
}


# ──────────────────────────── Animation Tuning ────────────────────────────

PACMAN_ANIM_SPEED = 8        # frames per full open/close cycle
GHOST_WAVE_SPEED = 0.15      # bottom‑edge wave speed
GHOST_WAVE_AMPLITUDE = 3     # pixels of wave displacement
PELLET_PULSE_SPEED = 3.0     # power‑pellet breathing speed (Hz‐ish)
PARTICLE_LIFETIME = 30       # frames before a particle dies
PARTICLE_COUNT = 8           # particles emitted per event
SCORE_ROLL_SPEED = 50        # points per frame for score counter roll‑up
