"""
UI screens  –  Title, Pause, and Game Over.

Each screen draws onto the main surface and handles its own
animation state.
"""

from __future__ import annotations

import math
import random
from typing import List, Tuple

import pygame

from src.constants import (
    WINDOW_WIDTH,
    WINDOW_HEIGHT,
    TILE_SIZE,
    TITLE_COLOR,
    TITLE_GLOW,
    GAME_OVER_COLOR,
    PAUSE_OVERLAY_ALPHA,
    MENU_TEXT_COLOR,
    PACMAN_COLOR,
    GHOST_COLORS,
    BG_COLOR,
    GHOST_FRIGHTENED_COLOR,
)
from src.effects import draw_glow_circle, gradient_surface


# ═══════════════════════════════════════════════════════════════════════════
#  TITLE SCREEN
# ═══════════════════════════════════════════════════════════════════════════

class TitleScreen:
    """Animated title screen with neon PAC‑MAN logo."""

    def __init__(self) -> None:
        pygame.font.init()
        self._font_title = pygame.font.SysFont("Impact", 72, bold=True)
        self._font_sub = pygame.font.SysFont("Consolas", 22)
        self._font_credit = pygame.font.SysFont("Consolas", 14)

        self._timer: float = 0.0
        self._bg: pygame.Surface = gradient_surface(
            WINDOW_WIDTH, WINDOW_HEIGHT, (5, 2, 20), (10, 5, 35),
        )

        # Starfield
        self._stars: List[Tuple[int, int, int]] = [
            (random.randint(0, WINDOW_WIDTH),
             random.randint(0, WINDOW_HEIGHT),
             random.randint(1, 3))
            for _ in range(60)
        ]

        # Pac‑Man chase animation across the screen
        self._chase_x: float = -100.0
        self._chase_speed: float = 120.0   # px/sec

    def update(self, dt: float) -> None:
        self._timer += dt
        self._chase_x += self._chase_speed * dt
        if self._chase_x > WINDOW_WIDTH + 200:
            self._chase_x = -200.0

    def draw(self, surface: pygame.Surface) -> None:
        # ── background ────────────────────────────────────────────────────
        surface.blit(self._bg, (0, 0))

        # ── twinkling stars ───────────────────────────────────────────────
        for sx, sy, sr in self._stars:
            flicker = int(100 + 155 * abs(math.sin(self._timer * 2 + sx * 0.1)))
            blue = min(255, flicker + 30)
            flicker = min(255, flicker)
            pygame.draw.circle(surface, (flicker, flicker, blue), (sx, sy), sr)

        # ── PAC‑MAN title with glow ───────────────────────────────────────
        title_text = "PAC-MAN"
        title_y = 180
        cx = WINDOW_WIDTH // 2

        # Glow layers
        for layer in range(5, 0, -1):
            glow_font = self._font_title
            glow_surf = glow_font.render(title_text, True, TITLE_GLOW)
            glow_surf.set_alpha(int(20 + 10 * layer * abs(math.sin(self._timer * 2))))
            gw, gh = glow_surf.get_size()
            surface.blit(
                glow_surf,
                (cx - gw // 2 + random.randint(-layer, layer),
                 title_y - gh // 2 + random.randint(-layer, layer)),
            )

        # Main text
        title_surf = self._font_title.render(title_text, True, TITLE_COLOR)
        tw, th = title_surf.get_size()
        surface.blit(title_surf, (cx - tw // 2, title_y - th // 2))

        # ── chase animation ───────────────────────────────────────────────
        chase_y = 340
        # Ghosts chasing (or being chased)
        ghost_names = ["blinky", "pinky", "inky", "clyde"]
        for i, name in enumerate(ghost_names):
            gx = int(self._chase_x - 40 * (i + 1))
            palette = GHOST_COLORS[name]
            self._draw_mini_ghost(surface, gx, chase_y, palette["body"])

        # Pac‑Man leading
        px = int(self._chase_x)
        self._draw_mini_pacman(surface, px, chase_y)

        # ── prompt ────────────────────────────────────────────────────────
        blink = abs(math.sin(self._timer * 2.5))
        prompt = self._font_sub.render("Press ENTER to Start", True, MENU_TEXT_COLOR)
        prompt.set_alpha(int(80 + 175 * blink))
        pw, ph = prompt.get_size()
        surface.blit(prompt, (cx - pw // 2, 480))

        # ── controls hint ─────────────────────────────────────────────────
        hint = self._font_credit.render(
            "Arrow Keys to Move  •  ESC to Pause", True, (120, 120, 160),
        )
        hw, _ = hint.get_size()
        surface.blit(hint, (cx - hw // 2, 540))

        # ── credit line ──────────────────────────────────────────────────
        credit = self._font_credit.render(
            "Built with Pygame  •  Neon Arcade Edition", True, (80, 80, 120),
        )
        cw, _ = credit.get_size()
        surface.blit(credit, (cx - cw // 2, WINDOW_HEIGHT - 40))

    # ── mini entities for chase animation ─────────────────────────────────

    @staticmethod
    def _draw_mini_pacman(surface: pygame.Surface, x: int, y: int) -> None:
        r = 14
        points = [(x, y)]
        for i in range(20):
            a = math.radians(35 + 290 * i / 19)
            points.append((x + math.cos(a) * r, y + math.sin(a) * r))
        points.append((x, y))
        if len(points) >= 3:
            pygame.draw.polygon(surface, PACMAN_COLOR, points)

    @staticmethod
    def _draw_mini_ghost(
        surface: pygame.Surface, x: int, y: int,
        colour: Tuple[int, int, int],
    ) -> None:
        r = 12
        # Body
        points = []
        for i in range(13):
            a = math.pi + math.pi * i / 12
            points.append((x + math.cos(a) * r, y - 2 + math.sin(a) * r))
        points.append((x + r, y + r))
        # Wavy bottom
        for i in range(5):
            wx = x + r - (i + 0.5) * (r * 2 / 5)
            wy = y + r + (3 if i % 2 == 0 else -2)
            points.append((wx, wy))
        points.append((x - r, y + r))
        if len(points) >= 3:
            pygame.draw.polygon(surface, colour, points)
        # Eyes
        for side in (-1, 1):
            pygame.draw.circle(surface, (255, 255, 255), (x + side * 4, y - 2), 3)
            pygame.draw.circle(surface, (40, 40, 180), (x + side * 4 + 1, y - 2), 2)


# ═══════════════════════════════════════════════════════════════════════════
#  PAUSE SCREEN
# ═══════════════════════════════════════════════════════════════════════════

class PauseScreen:
    """Semi‑transparent overlay with pulsing "PAUSED" text."""

    def __init__(self) -> None:
        pygame.font.init()
        self._font = pygame.font.SysFont("Impact", 52, bold=True)
        self._font_hint = pygame.font.SysFont("Consolas", 18)
        self._timer: float = 0.0

    def update(self, dt: float) -> None:
        self._timer += dt

    def draw(self, surface: pygame.Surface) -> None:
        # Dark overlay
        overlay = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, PAUSE_OVERLAY_ALPHA))
        surface.blit(overlay, (0, 0))

        cx = WINDOW_WIDTH // 2
        cy = WINDOW_HEIGHT // 2

        # "PAUSED" text
        pulse = (math.sin(self._timer * 3) + 1) / 2
        alpha = int(160 + 95 * pulse)
        text = self._font.render("PAUSED", True, (200, 200, 255))
        text.set_alpha(alpha)
        tw, th = text.get_size()
        surface.blit(text, (cx - tw // 2, cy - th // 2 - 20))

        # Hint
        hint = self._font_hint.render("Press ESC to Resume", True, (150, 150, 200))
        hw, hh = hint.get_size()
        surface.blit(hint, (cx - hw // 2, cy + 30))


# ═══════════════════════════════════════════════════════════════════════════
#  GAME OVER SCREEN
# ═══════════════════════════════════════════════════════════════════════════

class GameOverScreen:
    """Dramatic "GAME OVER" overlay with score summary."""

    def __init__(self) -> None:
        pygame.font.init()
        self._font_title = pygame.font.SysFont("Impact", 56, bold=True)
        self._font_score = pygame.font.SysFont("Consolas", 28, bold=True)
        self._font_hint = pygame.font.SysFont("Consolas", 18)
        self._timer: float = 0.0

    def reset(self) -> None:
        self._timer = 0.0

    def update(self, dt: float) -> None:
        self._timer += dt

    def draw(self, surface: pygame.Surface, score: int, high_score: int) -> None:
        # Dark overlay (fades in)
        fade = min(1.0, self._timer / 1.0)
        overlay = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, int(180 * fade)))
        surface.blit(overlay, (0, 0))

        if self._timer < 0.3:
            return  # brief delay before text appears

        cx = WINDOW_WIDTH // 2

        # "GAME OVER" with glow
        shake = max(0, 5 - self._timer * 5)
        ox = random.randint(int(-shake), int(max(1, shake))) if shake > 0.5 else 0
        oy_offset = random.randint(int(-shake), int(max(1, shake))) if shake > 0.5 else 0

        title = self._font_title.render("GAME OVER", True, GAME_OVER_COLOR)
        tw, th = title.get_size()
        ty = WINDOW_HEIGHT // 2 - 80
        surface.blit(title, (cx - tw // 2 + ox, ty + oy_offset))

        # Score
        if self._timer > 0.8:
            score_txt = self._font_score.render(
                f"Score: {score}", True, (255, 255, 100),
            )
            sw, _ = score_txt.get_size()
            surface.blit(score_txt, (cx - sw // 2, ty + 70))

            hi_txt = self._font_score.render(
                f"High Score: {high_score}", True, (200, 200, 200),
            )
            hiw, _ = hi_txt.get_size()
            surface.blit(hi_txt, (cx - hiw // 2, ty + 110))

        # Restart prompt
        if self._timer > 2.0:
            blink = abs(math.sin(self._timer * 2.5))
            hint = self._font_hint.render(
                "Press ENTER to Restart", True, MENU_TEXT_COLOR,
            )
            hint.set_alpha(int(80 + 175 * blink))
            hw, _ = hint.get_size()
            surface.blit(hint, (cx - hw // 2, ty + 170))
