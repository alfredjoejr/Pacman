"""
Entity data classes  –  Pac‑Man and Ghosts.

These classes hold *state only* (position, direction, animation phase, …).
Rendering is handled separately by entity_renderer.py so the data layer
stays lightweight and easy to test.
"""

from __future__ import annotations

import math
from typing import Optional

from src.constants import (
    Direction,
    PACMAN_START,
    GHOST_STARTS,
    PACMAN_ANIM_SPEED,
    GHOST_WAVE_SPEED,
    GHOST_WAVE_AMPLITUDE,
    TILE_SIZE,
)


class PacMan:
    """Pac‑Man's game‑state representation."""

    def __init__(self) -> None:
        self.col, self.row = PACMAN_START
        # Pixel position for smooth interpolation
        self.x: float = self.col * TILE_SIZE + TILE_SIZE / 2
        self.y: float = self.row * TILE_SIZE + TILE_SIZE / 2
        self.direction: Direction = Direction.LEFT
        self.next_direction: Direction = Direction.NONE

        # Mouth animation
        self._anim_timer: float = 0.0
        self.mouth_angle: float = 45.0   # degrees, 0 = closed
        self.radius: int = TILE_SIZE // 2 - 1

        # State
        self.alive: bool = True
        self.death_anim_progress: float = 0.0  # 0→1 during death animation
        self.lives: int = 3
        self.score: int = 0
        self.level: int = 1

    # ── animation ─────────────────────────────────────────────────────────

    def update_animation(self, dt: float) -> None:
        """Advance the mouth open/close cycle."""
        if not self.alive:
            self.death_anim_progress = min(
                1.0, self.death_anim_progress + dt * 2.5
            )
            return

        self._anim_timer += dt * PACMAN_ANIM_SPEED
        # Sinusoidal open/close  →  smooth movement
        self.mouth_angle = abs(math.sin(self._anim_timer)) * 50.0

    # ── helpers ───────────────────────────────────────────────────────────

    def reset_position(self) -> None:
        """Move back to the starting tile."""
        self.col, self.row = PACMAN_START
        self.x = self.col * TILE_SIZE + TILE_SIZE / 2
        self.y = self.row * TILE_SIZE + TILE_SIZE / 2
        self.direction = Direction.LEFT
        self.next_direction = Direction.NONE
        self.alive = True
        self.death_anim_progress = 0.0
        self._anim_timer = 0.0

    @property
    def grid_pos(self) -> tuple[int, int]:
        return (self.col, self.row)

    @property
    def angle_offset(self) -> float:
        """Return the base rotation angle (degrees) for the current direction."""
        mapping = {
            Direction.RIGHT: 0,
            Direction.DOWN: 90,
            Direction.LEFT: 180,
            Direction.UP: 270,
            Direction.NONE: 0,
        }
        return mapping[self.direction]


class Ghost:
    """A single ghost's game‑state representation."""

    # Ghost modes
    MODE_SCATTER = "scatter"
    MODE_CHASE = "chase"
    MODE_FRIGHTENED = "frightened"
    MODE_EATEN = "eaten"

    def __init__(self, name: str) -> None:
        self.name: str = name
        start = GHOST_STARTS.get(name, (14, 14))
        self.col, self.row = start
        self.x: float = self.col * TILE_SIZE + TILE_SIZE / 2
        self.y: float = self.row * TILE_SIZE + TILE_SIZE / 2
        self.direction: Direction = Direction.UP
        self.mode: str = Ghost.MODE_SCATTER

        # Animation state
        self._wave_phase: float = 0.0
        self._frightened_flash: bool = False
        self._flash_timer: float = 0.0
        self.radius: int = TILE_SIZE // 2 - 1

    # ── animation ─────────────────────────────────────────────────────────

    def update_animation(self, dt: float) -> None:
        self._wave_phase += GHOST_WAVE_SPEED
        if self.mode == Ghost.MODE_FRIGHTENED:
            self._flash_timer += dt
            # Toggle flash every 0.2 s
            self._frightened_flash = (int(self._flash_timer * 5) % 2 == 0)

    @property
    def wave_offsets(self) -> list[float]:
        """Y‑offsets for the wavy bottom edge (6 sample points)."""
        return [
            math.sin(self._wave_phase + i * 1.0) * GHOST_WAVE_AMPLITUDE
            for i in range(6)
        ]

    @property
    def is_frightened(self) -> bool:
        return self.mode == Ghost.MODE_FRIGHTENED

    @property
    def is_eaten(self) -> bool:
        return self.mode == Ghost.MODE_EATEN

    @property
    def frightened_flash(self) -> bool:
        return self._frightened_flash

    # ── helpers ───────────────────────────────────────────────────────────

    def reset_position(self) -> None:
        start = GHOST_STARTS.get(self.name, (14, 14))
        self.col, self.row = start
        self.x = self.col * TILE_SIZE + TILE_SIZE / 2
        self.y = self.row * TILE_SIZE + TILE_SIZE / 2
        self.direction = Direction.UP
        self.mode = Ghost.MODE_SCATTER
        self._wave_phase = 0.0
        self._flash_timer = 0.0

    @property
    def grid_pos(self) -> tuple[int, int]:
        return (self.col, self.row)
