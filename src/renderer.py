"""
Renderer  –  central rendering orchestrator.

Composites every visual layer in the correct order:
  background → maze → entities → particles → HUD → screens → flash
"""

from __future__ import annotations

from typing import List, TYPE_CHECKING

import pygame

from src.constants import (
    WINDOW_WIDTH,
    WINDOW_HEIGHT,
    BG_COLOR,
    BG_GRADIENT_TOP,
    BG_GRADIENT_BOTTOM,
    GameState,
)
from src.effects import (
    ParticleSystem,
    ScreenFlash,
    ScreenShake,
    gradient_surface,
)
from src.maze_renderer import MazeRenderer
from src.entity_renderer import EntityRenderer
from src.hud import HUD
from src.screens import TitleScreen, PauseScreen, GameOverScreen

if TYPE_CHECKING:
    from src.maze import Maze
    from src.entities import PacMan, Ghost


class Renderer:
    """Owns every sub‑renderer and draws a single composited frame."""

    def __init__(self, screen: pygame.Surface, maze: Maze) -> None:
        self.screen = screen

        # Sub‑renderers
        self.maze_renderer = MazeRenderer(maze)
        self.entity_renderer = EntityRenderer()
        self.hud = HUD()
        self.title_screen = TitleScreen()
        self.pause_screen = PauseScreen()
        self.game_over_screen = GameOverScreen()

        # Effects
        self.particles = ParticleSystem()
        self.flash = ScreenFlash()
        self.shake = ScreenShake()

        # Pre‑render background gradient
        self._bg = gradient_surface(
            WINDOW_WIDTH, WINDOW_HEIGHT,
            BG_GRADIENT_TOP, BG_GRADIENT_BOTTOM,
        )

    # ══════════════════════════════════════════════════════════════════════
    #  FRAME UPDATE
    # ══════════════════════════════════════════════════════════════════════

    def update(self, dt: float, state: GameState, pac: PacMan) -> None:
        """Advance all animation timers."""
        self.maze_renderer.update(dt)
        self.particles.update()
        self.flash.update(dt)
        self.shake.update(dt)
        self.hud.update(dt, pac.score)

        if state == GameState.MENU:
            self.title_screen.update(dt)
        elif state == GameState.PAUSED:
            self.pause_screen.update(dt)
        elif state == GameState.GAME_OVER:
            self.game_over_screen.update(dt)

    # ══════════════════════════════════════════════════════════════════════
    #  FRAME DRAW
    # ══════════════════════════════════════════════════════════════════════

    def draw(
        self,
        state: GameState,
        pac: PacMan,
        ghosts: List[Ghost],
    ) -> None:
        """Composite all layers and flip the display."""
        # Apply screen shake offset
        sx, sy = self.shake.offset_x, self.shake.offset_y

        # 1) Background
        self.screen.blit(self._bg, (sx, sy))

        # 2) State‑specific rendering
        if state == GameState.MENU:
            self.title_screen.draw(self.screen)
        else:
            # Game‑world layers
            self.maze_renderer.draw(self.screen)

            # Entities
            for ghost in ghosts:
                self.entity_renderer.draw_ghost(self.screen, ghost)
            self.entity_renderer.draw_pacman(self.screen, pac)

            # Particles
            self.particles.draw(self.screen)

            # HUD (always visible during play)
            self.hud.draw(self.screen, pac)

            # Overlay screens
            if state == GameState.PAUSED:
                self.pause_screen.draw(self.screen)
            elif state == GameState.GAME_OVER:
                self.game_over_screen.draw(
                    self.screen, pac.score, self.hud.high_score,
                )

        # 3) Screen flash on top of everything
        self.flash.draw(self.screen)

        pygame.display.flip()
