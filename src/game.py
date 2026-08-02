"""
Game  –  main game class.

Owns the Pygame window, the game loop, state machine,
and all entities.  Delegates rendering to the Renderer.
"""

from __future__ import annotations

import sys
from typing import List

import pygame

from src.constants import (
    WINDOW_TITLE,
    WINDOW_WIDTH,
    WINDOW_HEIGHT,
    FPS,
    GameState,
    Direction,
)
from src.maze import Maze
from src.entities import PacMan, Ghost
from src.renderer import Renderer


class Game:
    """Top‑level game controller."""

    def __init__(self) -> None:
        pygame.init()
        pygame.display.set_caption(WINDOW_TITLE)
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        self.clock = pygame.time.Clock()

        # Core objects
        self.maze = Maze()
        self.pac = PacMan()
        self.ghosts: List[Ghost] = [
            Ghost("blinky"),
            Ghost("pinky"),
            Ghost("inky"),
            Ghost("clyde"),
        ]

        # Renderer
        self.renderer = Renderer(self.screen, self.maze)

        # State
        self.state = GameState.MENU
        self.running = True

    # ══════════════════════════════════════════════════════════════════════
    #  PUBLIC API
    # ══════════════════════════════════════════════════════════════════════

    def run(self) -> None:
        """Enter the main loop.  Blocks until the player quits."""
        while self.running:
            dt = self.clock.tick(FPS) / 1000.0  # seconds
            self._handle_events()
            self._update(dt)
            self._draw()
        pygame.quit()
        sys.exit()

    # ══════════════════════════════════════════════════════════════════════
    #  EVENT HANDLING
    # ══════════════════════════════════════════════════════════════════════

    def _handle_events(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                return

            if event.type == pygame.KEYDOWN:
                self._on_key_down(event.key)

    def _on_key_down(self, key: int) -> None:
        # ── Menu ──────────────────────────────────────────────────────────
        if self.state == GameState.MENU:
            if key in (pygame.K_RETURN, pygame.K_SPACE):
                self._start_game()
            return

        # ── Game Over ─────────────────────────────────────────────────────
        if self.state == GameState.GAME_OVER:
            if key in (pygame.K_RETURN, pygame.K_SPACE):
                self._restart()
            return

        # ── Playing / Ready ───────────────────────────────────────────────
        if self.state in (GameState.PLAYING, GameState.READY):
            if key == pygame.K_ESCAPE:
                self.state = GameState.PAUSED
                return

            direction_map = {
                pygame.K_UP: Direction.UP,
                pygame.K_w: Direction.UP,
                pygame.K_DOWN: Direction.DOWN,
                pygame.K_s: Direction.DOWN,
                pygame.K_LEFT: Direction.LEFT,
                pygame.K_a: Direction.LEFT,
                pygame.K_RIGHT: Direction.RIGHT,
                pygame.K_d: Direction.RIGHT,
            }
            if key in direction_map:
                self.pac.next_direction = direction_map[key]
            return

        # ── Paused ────────────────────────────────────────────────────────
        if self.state == GameState.PAUSED:
            if key == pygame.K_ESCAPE:
                self.state = GameState.PLAYING
            return

    # ══════════════════════════════════════════════════════════════════════
    #  UPDATE
    # ══════════════════════════════════════════════════════════════════════

    def _update(self, dt: float) -> None:
        # Always update renderer (animations should stay alive)
        self.renderer.update(dt, self.state, self.pac)

        if self.state == GameState.READY:
            # Wait for "READY!" text to finish
            if self.renderer.hud.ready_done:
                self.state = GameState.PLAYING

        if self.state == GameState.PLAYING:
            self._update_entities(dt)

    def _update_entities(self, dt: float) -> None:
        """Advance entity animations (movement/AI will be added later)."""
        self.pac.update_animation(dt)
        for ghost in self.ghosts:
            ghost.update_animation(dt)

    # ══════════════════════════════════════════════════════════════════════
    #  DRAW
    # ══════════════════════════════════════════════════════════════════════

    def _draw(self) -> None:
        self.renderer.draw(self.state, self.pac, self.ghosts)

    # ══════════════════════════════════════════════════════════════════════
    #  STATE TRANSITIONS
    # ══════════════════════════════════════════════════════════════════════

    def _start_game(self) -> None:
        """Transition from menu → ready → playing."""
        self.maze.reset()
        self.pac = PacMan()
        self.ghosts = [
            Ghost("blinky"),
            Ghost("pinky"),
            Ghost("inky"),
            Ghost("clyde"),
        ]
        self.renderer.maze_renderer.maze = self.maze
        self.renderer.maze_renderer.rebuild()
        self.renderer.hud.show_ready()
        self.state = GameState.READY

    def _restart(self) -> None:
        """Reset everything and go back to ready state."""
        self.renderer.game_over_screen.reset()
        self._start_game()
