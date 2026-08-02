"""
Maze renderer  –  draws walls with neon glow, dots, power pellets,
and the ghost‑house gate.

The wall surface is pre‑rendered once (walls never change) and
then blitted each frame.  Dots and power pellets are drawn live
because they disappear when eaten.
"""

from __future__ import annotations

import math
from typing import TYPE_CHECKING

import pygame

from src.constants import (
    TILE_SIZE,
    MAZE_COLS,
    MAZE_ROWS,
    MAZE_OFFSET_X,
    MAZE_OFFSET_Y,
    Tile,
    WALL_COLOR,
    WALL_GLOW_COLOR,
    DOT_COLOR,
    DOT_RADIUS,
    POWER_PELLET_COLOR,
    POWER_PELLET_GLOW,
    POWER_PELLET_RADIUS,
    GATE_COLOR,
    BG_COLOR,
)
from src.effects import PulseEffect, draw_glow_circle

if TYPE_CHECKING:
    from src.maze import Maze


class MazeRenderer:
    """Handles all maze‑related rendering."""

    def __init__(self, maze: Maze) -> None:
        self.maze = maze
        self._wall_surface: pygame.Surface | None = None
        self._glow_surface: pygame.Surface | None = None
        self.power_pellet_pulse = PulseEffect(speed=3.0)
        self._build_wall_surfaces()

    # ══════════════════════════════════════════════════════════════════════
    #  PRE‑RENDER WALLS
    # ══════════════════════════════════════════════════════════════════════

    def _build_wall_surfaces(self) -> None:
        """Create cached surfaces for the static maze walls + glow."""
        w = MAZE_COLS * TILE_SIZE
        h = MAZE_ROWS * TILE_SIZE

        # ── glow layer (drawn behind walls) ──────────────────────────────
        self._glow_surface = pygame.Surface((w, h), pygame.SRCALPHA)
        for row in range(MAZE_ROWS):
            for col in range(MAZE_COLS):
                if self.maze.tile_at(col, row) != Tile.WALL:
                    continue
                rect = pygame.Rect(
                    col * TILE_SIZE - 2, row * TILE_SIZE - 2,
                    TILE_SIZE + 4, TILE_SIZE + 4,
                )
                glow_s = pygame.Surface(rect.size, pygame.SRCALPHA)
                glow_s.fill((*WALL_GLOW_COLOR[:3], 25))
                self._glow_surface.blit(glow_s, rect.topleft)

        # ── wall layer ───────────────────────────────────────────────────
        self._wall_surface = pygame.Surface((w, h), pygame.SRCALPHA)

        for row in range(MAZE_ROWS):
            for col in range(MAZE_COLS):
                if self.maze.tile_at(col, row) != Tile.WALL:
                    continue
                self._draw_wall_tile(col, row)

    def _draw_wall_tile(self, col: int, row: int) -> None:
        """Draw a single wall tile with rounded corners where appropriate."""
        assert self._wall_surface is not None
        nb = self.maze.wall_neighbours(col, row)

        x = col * TILE_SIZE
        y = row * TILE_SIZE
        ts = TILE_SIZE
        inset = 1  # 1‑px inset for a subtle grid appearance

        rect = pygame.Rect(x + inset, y + inset, ts - inset * 2, ts - inset * 2)

        # Determine corner radii ──────────────────────────────────────────
        # A corner is rounded only when *both* adjacent edges are non‑wall
        # and the diagonal is also non‑wall.
        corner_r = 6
        tl = corner_r if (not nb["up"] and not nb["left"]) else 0
        tr = corner_r if (not nb["up"] and not nb["right"]) else 0
        bl = corner_r if (not nb["down"] and not nb["left"]) else 0
        br = corner_r if (not nb["down"] and not nb["right"]) else 0

        # Draw the wall block with per‑corner rounding
        self._draw_rounded_rect(
            self._wall_surface, WALL_COLOR, rect, tl, tr, bl, br,
        )

        # Subtle inner highlight along the top edge
        highlight_rect = pygame.Rect(
            rect.x + 2, rect.y + 1, rect.width - 4, 2,
        )
        hl_surf = pygame.Surface(highlight_rect.size, pygame.SRCALPHA)
        hl_surf.fill((*WALL_GLOW_COLOR[:3], 50))
        self._wall_surface.blit(hl_surf, highlight_rect.topleft)

    @staticmethod
    def _draw_rounded_rect(
        surface: pygame.Surface,
        colour: tuple,
        rect: pygame.Rect,
        tl: int, tr: int, bl: int, br: int,
    ) -> None:
        """Draw a rectangle with independent corner radii."""
        # Use the largest radius so pygame.draw.rect's built‑in rounding
        # gives a decent approximation.  For truly independent radii we
        # fall back to compositing circles + rects.
        max_r = max(tl, tr, bl, br)
        if max_r <= 0:
            pygame.draw.rect(surface, colour, rect)
            return

        # Fill centre
        pygame.draw.rect(surface, colour, rect)

        # Punch & redraw corners that should be rounded
        corners = [
            (tl, rect.topleft, (rect.x, rect.y)),
            (tr, rect.topright, (rect.right - tr, rect.y)),
            (bl, rect.bottomleft, (rect.x, rect.bottom - bl)),
            (br, rect.bottomright, (rect.right - br, rect.bottom - br)),
        ]
        for r, _, pos in corners:
            if r <= 0:
                continue
            # Erase the square corner
            pygame.draw.rect(surface, (0, 0, 0, 0), pygame.Rect(pos[0], pos[1], r, r))
            # Redraw as a filled arc (quarter circle)
            arc_rect = pygame.Rect(pos[0], pos[1], r * 2, r * 2)

            # Determine which quarter
            cx, cy = pos
            if cx == rect.x and cy == rect.y:          # top‑left
                pygame.draw.circle(surface, colour, (rect.x + r, rect.y + r), r)
                pygame.draw.rect(surface, colour, pygame.Rect(rect.x + r, rect.y, rect.width - r - max(0, tr), r))
                pygame.draw.rect(surface, colour, pygame.Rect(rect.x, rect.y + r, r, rect.height - r - max(0, bl)))
            elif cx == rect.right - tr and cy == rect.y:  # top‑right
                pygame.draw.circle(surface, colour, (rect.right - r, rect.y + r), r)
            elif cx == rect.x and cy == rect.bottom - bl:  # bottom‑left
                pygame.draw.circle(surface, colour, (rect.x + r, rect.bottom - r), r)
            elif cx == rect.right - br and cy == rect.bottom - br:  # bottom‑right
                pygame.draw.circle(surface, colour, (rect.right - r, rect.bottom - r), r)

    # ══════════════════════════════════════════════════════════════════════
    #  PER‑FRAME DRAWING
    # ══════════════════════════════════════════════════════════════════════

    def update(self, dt: float) -> None:
        self.power_pellet_pulse.update(dt)

    def draw(self, surface: pygame.Surface) -> None:
        ox, oy = MAZE_OFFSET_X, MAZE_OFFSET_Y

        # 1) Glow behind walls
        if self._glow_surface:
            surface.blit(self._glow_surface, (ox, oy))

        # 2) Walls
        if self._wall_surface:
            surface.blit(self._wall_surface, (ox, oy))

        # 3) Dots, power pellets, gate
        self._draw_dots(surface, ox, oy)
        self._draw_power_pellets(surface, ox, oy)
        self._draw_gate(surface, ox, oy)

    # ── dots ──────────────────────────────────────────────────────────────

    def _draw_dots(self, surface: pygame.Surface, ox: int, oy: int) -> None:
        for row in range(MAZE_ROWS):
            for col in range(MAZE_COLS):
                if not self.maze.has_dot(col, row):
                    continue
                cx = ox + col * TILE_SIZE + TILE_SIZE // 2
                cy = oy + row * TILE_SIZE + TILE_SIZE // 2
                # Tiny warm glow
                draw_glow_circle(
                    surface, DOT_COLOR, (cx, cy),
                    radius=DOT_RADIUS + 1, layers=2, alpha_start=30,
                )
                pygame.draw.circle(surface, DOT_COLOR, (cx, cy), DOT_RADIUS)

    # ── power pellets ─────────────────────────────────────────────────────

    def _draw_power_pellets(
        self, surface: pygame.Surface, ox: int, oy: int,
    ) -> None:
        pulse = self.power_pellet_pulse
        for row in range(MAZE_ROWS):
            for col in range(MAZE_COLS):
                if not self.maze.has_power_pellet(col, row):
                    continue
                cx = ox + col * TILE_SIZE + TILE_SIZE // 2
                cy = oy + row * TILE_SIZE + TILE_SIZE // 2
                r = int(POWER_PELLET_RADIUS * pulse.scale)
                # Glow
                draw_glow_circle(
                    surface, POWER_PELLET_GLOW, (cx, cy),
                    radius=r + 4, layers=4, alpha_start=pulse.alpha // 2,
                )
                # Pellet
                pygame.draw.circle(surface, POWER_PELLET_COLOR, (cx, cy), r)
                # Bright centre highlight
                pygame.draw.circle(
                    surface, (255, 255, 230), (cx - 1, cy - 1),
                    max(1, r // 3),
                )

    # ── ghost gate ────────────────────────────────────────────────────────

    def _draw_gate(self, surface: pygame.Surface, ox: int, oy: int) -> None:
        for row in range(MAZE_ROWS):
            for col in range(MAZE_COLS):
                if self.maze.tile_at(col, row) != Tile.GHOST_GATE:
                    continue
                gx = ox + col * TILE_SIZE
                gy = oy + row * TILE_SIZE + TILE_SIZE // 2 - 2
                pygame.draw.rect(
                    surface, GATE_COLOR,
                    pygame.Rect(gx, gy, TILE_SIZE, 4),
                )

    # ── rebuild (call after a level reset) ────────────────────────────────

    def rebuild(self) -> None:
        self._build_wall_surfaces()
