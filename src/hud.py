"""
HUD  –  Heads‑Up Display drawn in the top 100 px bar.

Shows current score, high score, remaining lives, current level,
and the "READY!" overlay text during the start phase.
"""

from __future__ import annotations

import math
from typing import TYPE_CHECKING

import pygame

from src.constants import (
    WINDOW_WIDTH,
    MAZE_OFFSET_Y,
    TILE_SIZE,
    PACMAN_COLOR,
    HUD_TEXT_COLOR,
    HUD_SCORE_COLOR,
    HUD_HIGH_SCORE_COLOR,
    READY_COLOR,
    SCORE_ROLL_SPEED,
    MAZE_OFFSET_X,
    MAZE_COLS,
)
from src.effects import draw_glow_circle

if TYPE_CHECKING:
    from src.entities import PacMan


class HUD:
    """Renders all HUD elements."""

    def __init__(self) -> None:
        pygame.font.init()
        self._font_large = pygame.font.SysFont("Consolas", 28, bold=True)
        self._font_medium = pygame.font.SysFont("Consolas", 20, bold=True)
        self._font_small = pygame.font.SysFont("Consolas", 16)
        self._font_ready = pygame.font.SysFont("Consolas", 26, bold=True)

        self.high_score: int = 0
        self._display_score: float = 0.0  # smoothly rolls up to real score

        # "READY!" state
        self._ready_timer: float = 0.0
        self._ready_visible: bool = False

    # ── update ────────────────────────────────────────────────────────────

    def update(self, dt: float, actual_score: int) -> None:
        # Roll‑up counter
        if self._display_score < actual_score:
            self._display_score = min(
                actual_score,
                self._display_score + SCORE_ROLL_SPEED * dt * 60,
            )
        else:
            self._display_score = float(actual_score)

        # High score tracking
        if actual_score > self.high_score:
            self.high_score = actual_score

        # READY! timer
        if self._ready_visible:
            self._ready_timer += dt
            if self._ready_timer > 2.5:
                self._ready_visible = False

    def show_ready(self) -> None:
        self._ready_visible = True
        self._ready_timer = 0.0

    @property
    def ready_done(self) -> bool:
        return not self._ready_visible

    # ── draw ──────────────────────────────────────────────────────────────

    def draw(
        self,
        surface: pygame.Surface,
        pac: PacMan,
    ) -> None:
        self._draw_score(surface, pac)
        self._draw_high_score(surface)
        self._draw_lives(surface, pac.lives)
        self._draw_level(surface, pac.level)
        if self._ready_visible:
            self._draw_ready(surface)

    # ── score ─────────────────────────────────────────────────────────────

    def _draw_score(self, surface: pygame.Surface, pac: PacMan) -> None:
        label = self._font_small.render("SCORE", True, HUD_TEXT_COLOR)
        surface.blit(label, (MAZE_OFFSET_X, 10))

        value = self._font_large.render(
            f"{int(self._display_score):>8}", True, HUD_SCORE_COLOR,
        )
        surface.blit(value, (MAZE_OFFSET_X, 30))

    # ── high score ────────────────────────────────────────────────────────

    def _draw_high_score(self, surface: pygame.Surface) -> None:
        label = self._font_small.render("HIGH SCORE", True, HUD_TEXT_COLOR)
        lw = label.get_width()
        mid = WINDOW_WIDTH // 2
        surface.blit(label, (mid - lw // 2, 10))

        value = self._font_large.render(
            f"{self.high_score:>8}", True, HUD_HIGH_SCORE_COLOR,
        )
        vw = value.get_width()
        surface.blit(value, (mid - vw // 2, 30))

    # ── lives ─────────────────────────────────────────────────────────────

    def _draw_lives(self, surface: pygame.Surface, lives: int) -> None:
        label = self._font_small.render("LIVES", True, HUD_TEXT_COLOR)
        surface.blit(label, (MAZE_OFFSET_X, 70))

        r = 8
        for i in range(lives):
            cx = MAZE_OFFSET_X + 60 + i * (r * 2 + 6)
            cy = 78
            # Mini Pac‑Man icon (facing right, mouth open)
            points = [(cx, cy)]
            for j in range(20):
                a = math.radians(30 + 300 * j / 19)
                points.append((cx + math.cos(a) * r, cy + math.sin(a) * r))
            points.append((cx, cy))
            if len(points) >= 3:
                pygame.draw.polygon(surface, PACMAN_COLOR, points)

    # ── level ─────────────────────────────────────────────────────────────

    def _draw_level(self, surface: pygame.Surface, level: int) -> None:
        right_edge = MAZE_OFFSET_X + MAZE_COLS * TILE_SIZE
        txt = self._font_small.render(f"LEVEL {level}", True, HUD_TEXT_COLOR)
        surface.blit(txt, (right_edge - txt.get_width(), 70))

    # ── READY! overlay ────────────────────────────────────────────────────

    def _draw_ready(self, surface: pygame.Surface) -> None:
        # Pulsing "READY!" text in the centre of the maze
        pulse = (math.sin(self._ready_timer * 6) + 1) / 2
        alpha = int(180 + pulse * 75)
        text_surf = self._font_ready.render("READY!", True, READY_COLOR)
        text_surf.set_alpha(alpha)

        mx = MAZE_OFFSET_X + (MAZE_COLS * TILE_SIZE) // 2
        my = MAZE_OFFSET_Y + 17 * TILE_SIZE + TILE_SIZE // 2
        tw, th = text_surf.get_size()
        surface.blit(text_surf, (mx - tw // 2, my - th // 2))
