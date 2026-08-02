"""
Visual effects  –  glow, particles, pulse, and colour utilities.

Everything here works on Pygame surfaces and is designed to be
composited by the Renderer each frame.
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass, field
from typing import List, Tuple

import pygame

from src.constants import (
    PARTICLE_LIFETIME,
    PARTICLE_COUNT,
    PELLET_PULSE_SPEED,
)


# ═══════════════════════════════════════════════════════════════════════════
#  GLOW HELPERS
# ═══════════════════════════════════════════════════════════════════════════

def draw_glow_circle(
    surface: pygame.Surface,
    colour: Tuple[int, ...],
    center: Tuple[int, int],
    radius: int,
    layers: int = 4,
    alpha_start: int = 60,
) -> None:
    """Draw concentric, semi‑transparent circles to simulate a soft glow."""
    for i in range(layers, 0, -1):
        r = radius + i * 3
        alpha = max(5, alpha_start // i)
        glow_surf = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
        c = (*colour[:3], alpha)
        pygame.draw.circle(glow_surf, c, (r, r), r)
        surface.blit(
            glow_surf,
            (center[0] - r, center[1] - r),
            special_flags=pygame.BLEND_ALPHA_SDL2,
        )


def draw_glow_rect(
    surface: pygame.Surface,
    colour: Tuple[int, ...],
    rect: pygame.Rect,
    layers: int = 3,
    alpha_start: int = 50,
) -> None:
    """Draw expanding, semi‑transparent rectangles for a rectangular glow."""
    for i in range(layers, 0, -1):
        expanded = rect.inflate(i * 4, i * 4)
        alpha = max(5, alpha_start // i)
        glow_surf = pygame.Surface(expanded.size, pygame.SRCALPHA)
        c = (*colour[:3], alpha)
        glow_surf.fill(c)
        surface.blit(glow_surf, expanded.topleft)


def create_glow_surface(
    width: int, height: int,
    colour: Tuple[int, ...],
    alpha: int = 40,
) -> pygame.Surface:
    """Return a surface filled with a single semi‑transparent colour."""
    s = pygame.Surface((width, height), pygame.SRCALPHA)
    s.fill((*colour[:3], alpha))
    return s


# ═══════════════════════════════════════════════════════════════════════════
#  COLOUR UTILITIES
# ═══════════════════════════════════════════════════════════════════════════

def lerp_colour(
    a: Tuple[int, ...], b: Tuple[int, ...], t: float,
) -> Tuple[int, ...]:
    """Linearly interpolate between two RGB(A) colours (t in 0..1)."""
    t = max(0.0, min(1.0, t))
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(min(len(a), len(b))))


def gradient_surface(
    width: int, height: int,
    top_colour: Tuple[int, int, int],
    bottom_colour: Tuple[int, int, int],
) -> pygame.Surface:
    """Create a vertical gradient surface from *top_colour* → *bottom_colour*."""
    surf = pygame.Surface((width, height))
    for y in range(height):
        t = y / max(1, height - 1)
        colour = lerp_colour(top_colour, bottom_colour, t)
        pygame.draw.line(surf, colour, (0, y), (width - 1, y))
    return surf


# ═══════════════════════════════════════════════════════════════════════════
#  PULSE EFFECT  –  used for power pellets
# ═══════════════════════════════════════════════════════════════════════════

class PulseEffect:
    """Sinusoidal pulsing for scale and/or alpha."""

    def __init__(self, speed: float = PELLET_PULSE_SPEED) -> None:
        self._phase: float = random.uniform(0, math.pi * 2)
        self._speed: float = speed

    def update(self, dt: float) -> None:
        self._phase += dt * self._speed

    @property
    def value(self) -> float:
        """Returns a value oscillating between 0 and 1."""
        return (math.sin(self._phase) + 1.0) / 2.0

    @property
    def scale(self) -> float:
        """Returns a scale factor oscillating between 0.7 and 1.3."""
        return 0.7 + self.value * 0.6

    @property
    def alpha(self) -> int:
        """Alpha oscillating between 120 and 255."""
        return int(120 + self.value * 135)


# ═══════════════════════════════════════════════════════════════════════════
#  PARTICLE SYSTEM
# ═══════════════════════════════════════════════════════════════════════════

@dataclass
class Particle:
    x: float
    y: float
    vx: float
    vy: float
    colour: Tuple[int, int, int]
    size: float
    lifetime: int = PARTICLE_LIFETIME
    age: int = 0

    @property
    def alive(self) -> bool:
        return self.age < self.lifetime

    @property
    def alpha(self) -> int:
        return max(0, int(255 * (1.0 - self.age / self.lifetime)))

    @property
    def current_size(self) -> float:
        return max(0.5, self.size * (1.0 - self.age / self.lifetime))


class ParticleSystem:
    """Manages a pool of short‑lived particles for sparkle / burst effects."""

    def __init__(self) -> None:
        self.particles: List[Particle] = []

    def emit(
        self,
        x: float, y: float,
        colour: Tuple[int, int, int],
        count: int = PARTICLE_COUNT,
        speed: float = 2.0,
        size: float = 3.0,
    ) -> None:
        """Emit *count* particles at (x, y) with random velocities."""
        for _ in range(count):
            angle = random.uniform(0, math.pi * 2)
            spd = random.uniform(speed * 0.3, speed)
            self.particles.append(
                Particle(
                    x=x, y=y,
                    vx=math.cos(angle) * spd,
                    vy=math.sin(angle) * spd,
                    colour=colour,
                    size=random.uniform(size * 0.4, size),
                )
            )

    def update(self) -> None:
        """Advance every particle by one frame and cull dead ones."""
        alive: List[Particle] = []
        for p in self.particles:
            p.x += p.vx
            p.y += p.vy
            p.vy += 0.05           # tiny gravity
            p.vx *= 0.97           # drag
            p.vy *= 0.97
            p.age += 1
            if p.alive:
                alive.append(p)
        self.particles = alive

    def draw(self, surface: pygame.Surface) -> None:
        """Render all living particles onto *surface*."""
        for p in self.particles:
            s = max(1, int(p.current_size))
            alpha = p.alpha
            if alpha <= 0:
                continue
            # Tiny per‑particle surface for alpha blending
            ps = pygame.Surface((s * 2, s * 2), pygame.SRCALPHA)
            pygame.draw.circle(
                ps, (*p.colour, alpha), (s, s), s,
            )
            surface.blit(ps, (int(p.x) - s, int(p.y) - s))

    def clear(self) -> None:
        self.particles.clear()


# ═══════════════════════════════════════════════════════════════════════════
#  SCREEN FLASH / SHAKE  (lightweight state holders)
# ═══════════════════════════════════════════════════════════════════════════

class ScreenFlash:
    """Overlay the screen with a colour that fades out quickly."""

    def __init__(self) -> None:
        self.colour: Tuple[int, int, int] = (255, 255, 255)
        self.alpha: float = 0.0
        self.active: bool = False

    def trigger(
        self, colour: Tuple[int, int, int] = (255, 255, 255), intensity: int = 200,
    ) -> None:
        self.colour = colour
        self.alpha = float(intensity)
        self.active = True

    def update(self, dt: float) -> None:
        if not self.active:
            return
        self.alpha -= dt * 600
        if self.alpha <= 0:
            self.alpha = 0.0
            self.active = False

    def draw(self, surface: pygame.Surface) -> None:
        if not self.active or self.alpha <= 0:
            return
        overlay = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
        overlay.fill((*self.colour, int(self.alpha)))
        surface.blit(overlay, (0, 0))


class ScreenShake:
    """Apply a brief camera‑shake offset."""

    def __init__(self) -> None:
        self.intensity: float = 0.0
        self.offset_x: int = 0
        self.offset_y: int = 0

    def trigger(self, intensity: float = 5.0) -> None:
        self.intensity = intensity

    def update(self, dt: float) -> None:
        if self.intensity <= 0.2:
            self.intensity = 0.0
            self.offset_x = 0
            self.offset_y = 0
            return
        self.offset_x = random.randint(int(-self.intensity), int(self.intensity))
        self.offset_y = random.randint(int(-self.intensity), int(self.intensity))
        self.intensity *= 0.85
