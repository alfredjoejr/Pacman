"""
Entity renderer  –  draws Pac‑Man and Ghosts with gradients,
anti‑aliased arcs, wavy ghost bottoms, and expressive eyes.
"""

from __future__ import annotations

import math
from typing import TYPE_CHECKING, Tuple

import pygame

from src.constants import (
    TILE_SIZE,
    MAZE_OFFSET_X,
    MAZE_OFFSET_Y,
    PACMAN_COLOR,
    PACMAN_DARK,
    GHOST_COLORS,
    GHOST_EYE_WHITE,
    GHOST_EYE_PUPIL,
    GHOST_FRIGHTENED_COLOR,
    GHOST_FRIGHTENED_DARK,
    GHOST_FRIGHTENED_FLASH,
    BG_COLOR,
    Direction,
)
from src.effects import draw_glow_circle

if TYPE_CHECKING:
    from src.entities import PacMan, Ghost


class EntityRenderer:
    """Draws Pac‑Man and ghosts with modern arcade visuals."""

    def __init__(self) -> None:
        # Cache a few small surfaces
        self._pac_glow_cache: dict = {}

    # ══════════════════════════════════════════════════════════════════════
    #  PAC‑MAN
    # ══════════════════════════════════════════════════════════════════════

    def draw_pacman(self, surface: pygame.Surface, pac: PacMan) -> None:
        if not pac.alive and pac.death_anim_progress >= 1.0:
            return  # fully dead – invisible

        ox, oy = MAZE_OFFSET_X, MAZE_OFFSET_Y
        cx = ox + int(pac.x)
        cy = oy + int(pac.y)
        r = pac.radius

        if not pac.alive:
            self._draw_pacman_death(surface, cx, cy, r, pac.death_anim_progress)
            return

        # ── glow ──────────────────────────────────────────────────────────
        draw_glow_circle(surface, PACMAN_COLOR, (cx, cy), r + 3, layers=3, alpha_start=40)

        # ── body (filled circle minus mouth wedge) ────────────────────────
        mouth_half = pac.mouth_angle  # degrees from centre axis
        base_angle = pac.angle_offset  # rotation for direction

        # Draw filled Pac‑Man as a pie slice (full circle minus mouth)
        start_deg = base_angle + mouth_half
        end_deg = base_angle + 360 - mouth_half

        # Build a polygon for the pie
        points = [(cx, cy)]
        steps = 30
        for i in range(steps + 1):
            a = math.radians(start_deg + (end_deg - start_deg) * i / steps)
            points.append((cx + math.cos(a) * r, cy + math.sin(a) * r))
        points.append((cx, cy))

        if len(points) >= 3:
            # Body fill – bright yellow
            pygame.draw.polygon(surface, PACMAN_COLOR, points)
            # Darker edge ring
            pygame.draw.polygon(surface, PACMAN_DARK, points, 2)

        # ── eye ───────────────────────────────────────────────────────────
        eye_offset_angle = math.radians(base_angle - 35)
        ex = cx + math.cos(eye_offset_angle) * (r * 0.45)
        ey = cy + math.sin(eye_offset_angle) * (r * 0.45)
        pygame.draw.circle(surface, (30, 30, 30), (int(ex), int(ey)), max(1, r // 5))

    def _draw_pacman_death(
        self, surface: pygame.Surface,
        cx: int, cy: int, r: int, progress: float,
    ) -> None:
        """Deflation / spiral death animation."""
        # Mouth opens wider and wider until Pac‑Man disappears
        mouth_half = progress * 180  # 0→180°
        start_deg = 90 + mouth_half  # opening upward
        end_deg = 90 + 360 - mouth_half
        remaining_r = int(r * (1.0 - progress * 0.3))

        if remaining_r <= 1 or mouth_half >= 179:
            return

        points = [(cx, cy)]
        steps = 24
        for i in range(steps + 1):
            a = math.radians(start_deg + (end_deg - start_deg) * i / steps)
            points.append((cx + math.cos(a) * remaining_r,
                           cy + math.sin(a) * remaining_r))
        points.append((cx, cy))

        if len(points) >= 3:
            pygame.draw.polygon(surface, PACMAN_COLOR, points)

    # ══════════════════════════════════════════════════════════════════════
    #  GHOSTS
    # ══════════════════════════════════════════════════════════════════════

    def draw_ghost(self, surface: pygame.Surface, ghost: Ghost) -> None:
        ox, oy = MAZE_OFFSET_X, MAZE_OFFSET_Y
        cx = ox + int(ghost.x)
        cy = oy + int(ghost.y)
        r = ghost.radius

        if ghost.is_eaten:
            self._draw_ghost_eyes(surface, cx, cy, r, ghost.direction)
            return

        # Choose colours
        if ghost.is_frightened:
            if ghost.frightened_flash:
                body_col = GHOST_FRIGHTENED_FLASH
                dark_col = (200, 200, 200)
            else:
                body_col = GHOST_FRIGHTENED_COLOR
                dark_col = GHOST_FRIGHTENED_DARK
        else:
            palette = GHOST_COLORS.get(ghost.name, GHOST_COLORS["blinky"])
            body_col = palette["body"]
            dark_col = palette["dark"]

        # ── glow ──────────────────────────────────────────────────────────
        draw_glow_circle(surface, body_col, (cx, cy), r + 3, layers=3, alpha_start=35)

        # ── body: rounded top + wavy bottom ───────────────────────────────
        self._draw_ghost_body(surface, cx, cy, r, body_col, dark_col, ghost.wave_offsets)

        # ── face ──────────────────────────────────────────────────────────
        if ghost.is_frightened:
            self._draw_frightened_face(surface, cx, cy, r)
        else:
            self._draw_ghost_eyes(surface, cx, cy, r, ghost.direction)

    def _draw_ghost_body(
        self,
        surface: pygame.Surface,
        cx: int, cy: int, r: int,
        body_col: Tuple[int, int, int],
        dark_col: Tuple[int, int, int],
        wave_offsets: list[float],
    ) -> None:
        """Ghost shape: semicircle top + rectangular middle + wavy bottom."""
        # Build the outline polygon
        points = []

        # Top semicircle (left → right)
        for i in range(17):
            a = math.pi + math.pi * i / 16
            points.append((cx + math.cos(a) * r, cy - 2 + math.sin(a) * r))

        # Right side going down
        bottom_y = cy + r
        points.append((cx + r, bottom_y))

        # Wavy bottom edge (right → left)
        num_waves = len(wave_offsets)
        wave_width = (r * 2) / max(1, num_waves)
        for i in range(num_waves):
            wx = cx + r - (i + 0.5) * wave_width
            wy = bottom_y + wave_offsets[num_waves - 1 - i]
            points.append((wx, wy))

        # Left side going up
        points.append((cx - r, bottom_y))

        # Close back to start
        points.append(points[0])

        if len(points) >= 3:
            pygame.draw.polygon(surface, body_col, points)
            pygame.draw.polygon(surface, dark_col, points, 2)

    def _draw_ghost_eyes(
        self,
        surface: pygame.Surface,
        cx: int, cy: int, r: int,
        direction: Direction,
    ) -> None:
        """Two white ovals with blue pupils looking in *direction*."""
        eye_r = max(2, int(r * 0.32))
        pupil_r = max(1, int(eye_r * 0.55))
        eye_y = cy - int(r * 0.15)
        spacing = int(r * 0.45)

        # Pupil offset based on direction
        dx, dy = direction.value
        pd = int(pupil_r * 0.5)

        for side in (-1, 1):
            ex = cx + side * spacing
            # White
            pygame.draw.circle(surface, GHOST_EYE_WHITE, (ex, eye_y), eye_r)
            # Pupil
            pygame.draw.circle(
                surface, GHOST_EYE_PUPIL,
                (ex + dx * pd, eye_y + dy * pd), pupil_r,
            )

    def _draw_frightened_face(
        self,
        surface: pygame.Surface,
        cx: int, cy: int, r: int,
    ) -> None:
        """Simple scared face: small eyes + squiggly mouth."""
        eye_r = max(1, int(r * 0.15))
        eye_y = cy - int(r * 0.2)
        spacing = int(r * 0.35)

        # Dot eyes
        for side in (-1, 1):
            pygame.draw.circle(
                surface, (220, 220, 255),
                (cx + side * spacing, eye_y), eye_r,
            )

        # Squiggly mouth
        mouth_y = cy + int(r * 0.3)
        mouth_points = []
        segs = 6
        mouth_w = r * 1.2
        for i in range(segs + 1):
            mx = cx - mouth_w / 2 + mouth_w * i / segs
            my = mouth_y + (3 if i % 2 == 0 else -3)
            mouth_points.append((int(mx), int(my)))
        if len(mouth_points) >= 2:
            pygame.draw.lines(surface, (220, 220, 255), False, mouth_points, 2)
