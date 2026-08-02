"""
Maze data and query helpers.

Stores the classic 28×31 Pac‑Man layout as a 2‑D grid of Tile values
and exposes helpers for tile look‑ups, walkability checks, and
dot/power‑pellet tracking.
"""

from __future__ import annotations

import copy
from typing import List, Tuple

from src.constants import Tile, MAZE_COLS, MAZE_ROWS

# Shorthand aliases for readability in the grid literal below
_ = Tile.DOT
W = Tile.WALL
P = Tile.POWER_PELLET
E = Tile.EMPTY          # walkable, no pellet
G = Tile.GHOST_HOUSE
D = Tile.GHOST_GATE
V = Tile.VOID
T = Tile.TUNNEL

# fmt: off
# Classic Pac‑Man inspired layout  –  28 cols × 31 rows
_MAZE_TEMPLATE: List[List[int]] = [
    # Row  0 ── top border
    [W,W,W,W,W,W,W,W,W,W,W,W,W,W,W,W,W,W,W,W,W,W,W,W,W,W,W,W],
    # Row  1
    [W,_,_,_,_,_,_,_,_,_,_,_,_,W,W,_,_,_,_,_,_,_,_,_,_,_,_,W],
    # Row  2
    [W,_,W,W,W,W,_,W,W,W,W,W,_,W,W,_,W,W,W,W,W,_,W,W,W,W,_,W],
    # Row  3 ── power pellets in corners
    [W,P,W,W,W,W,_,W,W,W,W,W,_,W,W,_,W,W,W,W,W,_,W,W,W,W,P,W],
    # Row  4
    [W,_,W,W,W,W,_,W,W,W,W,W,_,W,W,_,W,W,W,W,W,_,W,W,W,W,_,W],
    # Row  5 ── full horizontal corridor
    [W,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,W],
    # Row  6
    [W,_,W,W,W,W,_,W,W,_,W,W,W,W,W,W,W,W,_,W,W,_,W,W,W,W,_,W],
    # Row  7
    [W,_,W,W,W,W,_,W,W,_,W,W,W,W,W,W,W,W,_,W,W,_,W,W,W,W,_,W],
    # Row  8
    [W,_,_,_,_,_,_,W,W,_,_,_,_,W,W,_,_,_,_,W,W,_,_,_,_,_,_,W],
    # Row  9 ── ghost‑house section begins
    [W,W,W,W,W,W,_,W,W,W,W,W,E,W,W,E,W,W,W,W,W,_,W,W,W,W,W,W],
    # Row 10
    [V,V,V,V,V,W,_,W,W,W,W,W,E,W,W,E,W,W,W,W,W,_,W,V,V,V,V,V],
    # Row 11
    [V,V,V,V,V,W,_,W,W,E,E,E,E,E,E,E,E,E,E,W,W,_,W,V,V,V,V,V],
    # Row 12 ── ghost gate
    [V,V,V,V,V,W,_,W,W,E,W,W,W,D,D,W,W,W,E,W,W,_,W,V,V,V,V,V],
    # Row 13
    [W,W,W,W,W,W,_,W,W,E,W,G,G,G,G,G,G,W,E,W,W,_,W,W,W,W,W,W],
    # Row 14 ── tunnel row
    [T,E,E,E,E,E,_,E,E,E,W,G,G,G,G,G,G,W,E,E,E,_,E,E,E,E,E,T],
    # Row 15
    [W,W,W,W,W,W,_,W,W,E,W,G,G,G,G,G,G,W,E,W,W,_,W,W,W,W,W,W],
    # Row 16
    [V,V,V,V,V,W,_,W,W,E,W,W,W,W,W,W,W,W,E,W,W,_,W,V,V,V,V,V],
    # Row 17
    [V,V,V,V,V,W,_,W,W,E,E,E,E,E,E,E,E,E,E,W,W,_,W,V,V,V,V,V],
    # Row 18
    [V,V,V,V,V,W,_,W,W,E,W,W,W,W,W,W,W,W,E,W,W,_,W,V,V,V,V,V],
    # Row 19
    [W,W,W,W,W,W,_,W,W,E,W,W,W,W,W,W,W,W,E,W,W,_,W,W,W,W,W,W],
    # Row 20 ── lower section with dots
    [W,_,_,_,_,_,_,_,_,_,_,_,_,W,W,_,_,_,_,_,_,_,_,_,_,_,_,W],
    # Row 21
    [W,_,W,W,W,W,_,W,W,W,W,W,_,W,W,_,W,W,W,W,W,_,W,W,W,W,_,W],
    # Row 22
    [W,_,W,W,W,W,_,W,W,W,W,W,_,W,W,_,W,W,W,W,W,_,W,W,W,W,_,W],
    # Row 23 ── power pellets + Pac‑Man start zone
    [W,P,_,_,W,W,_,_,_,_,_,_,_,E,E,_,_,_,_,_,_,_,W,W,_,_,P,W],
    # Row 24
    [W,W,W,_,W,W,_,W,W,_,W,W,W,W,W,W,W,W,_,W,W,_,W,W,_,W,W,W],
    # Row 25
    [W,W,W,_,W,W,_,W,W,_,W,W,W,W,W,W,W,W,_,W,W,_,W,W,_,W,W,W],
    # Row 26
    [W,_,_,_,_,_,_,W,W,_,_,_,_,W,W,_,_,_,_,W,W,_,_,_,_,_,_,W],
    # Row 27
    [W,_,W,W,W,W,W,W,W,W,W,W,_,W,W,_,W,W,W,W,W,W,W,W,W,W,_,W],
    # Row 28
    [W,_,W,W,W,W,W,W,W,W,W,W,_,W,W,_,W,W,W,W,W,W,W,W,W,W,_,W],
    # Row 29 ── bottom corridor
    [W,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,W],
    # Row 30 ── bottom border
    [W,W,W,W,W,W,W,W,W,W,W,W,W,W,W,W,W,W,W,W,W,W,W,W,W,W,W,W],
]
# fmt: on


class Maze:
    """Manages the maze grid and provides query helpers."""

    def __init__(self) -> None:
        # Deep‑copy so we can mutate (eating dots) without touching the template
        self.grid: List[List[int]] = copy.deepcopy(_MAZE_TEMPLATE)
        self.rows = MAZE_ROWS
        self.cols = MAZE_COLS
        self._count_dots()

    # ── queries ───────────────────────────────────────────────────────────

    def tile_at(self, col: int, row: int) -> int:
        """Return the tile type at (col, row), or VOID if out of bounds."""
        if 0 <= row < self.rows and 0 <= col < self.cols:
            return self.grid[row][col]
        return Tile.VOID

    def is_wall(self, col: int, row: int) -> bool:
        t = self.tile_at(col, row)
        return t == Tile.WALL

    def is_walkable(self, col: int, row: int) -> bool:
        """Can Pac‑Man or ghosts move onto this tile?"""
        t = self.tile_at(col, row)
        return t in (Tile.DOT, Tile.POWER_PELLET, Tile.EMPTY,
                     Tile.GHOST_GATE, Tile.GHOST_HOUSE, Tile.TUNNEL)

    def is_ghost_walkable(self, col: int, row: int) -> bool:
        """Same as is_walkable but ghosts can also enter the gate."""
        return self.is_walkable(col, row)

    def is_tunnel(self, col: int, row: int) -> bool:
        return self.tile_at(col, row) == Tile.TUNNEL

    def has_dot(self, col: int, row: int) -> bool:
        return self.tile_at(col, row) == Tile.DOT

    def has_power_pellet(self, col: int, row: int) -> bool:
        return self.tile_at(col, row) == Tile.POWER_PELLET

    # ── mutations ─────────────────────────────────────────────────────────

    def eat_dot(self, col: int, row: int) -> bool:
        """Remove a dot at (col, row).  Returns True if a dot was eaten."""
        if self.has_dot(col, row):
            self.grid[row][col] = Tile.EMPTY
            self.dots_remaining -= 1
            return True
        return False

    def eat_power_pellet(self, col: int, row: int) -> bool:
        """Remove a power pellet.  Returns True if one was eaten."""
        if self.has_power_pellet(col, row):
            self.grid[row][col] = Tile.EMPTY
            self.dots_remaining -= 1
            return True
        return False

    def reset(self) -> None:
        """Restore the maze to its original state."""
        self.grid = copy.deepcopy(_MAZE_TEMPLATE)
        self._count_dots()

    # ── internals ─────────────────────────────────────────────────────────

    def _count_dots(self) -> None:
        self.dots_remaining = sum(
            1
            for row in self.grid
            for t in row
            if t in (Tile.DOT, Tile.POWER_PELLET)
        )
        self.total_dots = self.dots_remaining

    # ── neighbour helpers (used by the wall renderer) ─────────────────────

    def wall_neighbours(self, col: int, row: int) -> dict:
        """Return a dict of booleans indicating which neighbours are walls.

        Keys: 'up', 'down', 'left', 'right',
              'ul', 'ur', 'dl', 'dr'   (diagonals)
        """
        return {
            "up":    self.is_wall(col, row - 1),
            "down":  self.is_wall(col, row + 1),
            "left":  self.is_wall(col - 1, row),
            "right": self.is_wall(col + 1, row),
            "ul":    self.is_wall(col - 1, row - 1),
            "ur":    self.is_wall(col + 1, row - 1),
            "dl":    self.is_wall(col - 1, row + 1),
            "dr":    self.is_wall(col + 1, row + 1),
        }

    def tunnel_target(self, col: int, row: int) -> Tuple[int, int]:
        """If (col, row) is a tunnel exit, return the destination tile."""
        if col <= 0:
            return (self.cols - 1, row)
        return (0, row)
