# PAC-MAN — Neon Arcade Edition 🕹️

A modern take on the classic Pac-Man game, built with **Python + Pygame** and featuring neon-glow visuals, smooth animations, and a premium arcade aesthetic.

![Python](https://img.shields.io/badge/Python-3.12+-blue)
![Pygame](https://img.shields.io/badge/Pygame-2.5+-green)
![Platform](https://img.shields.io/badge/Platform-Windows%2011-purple)

## Features

- 🌟 **Neon arcade visuals** — glowing maze walls, gradient characters, particle effects
- 🎮 **Classic 28×31 maze** — faithful to the original Pac-Man layout
- ✨ **Smooth animations** — 60 FPS with interpolated movement and mouth animation
- 🎨 **Modern color palette** — curated neon blue, warm yellows, vibrant ghost colors
- 💫 **Visual effects** — glow, particles, screen shake, pulsing power pellets
- 🖥️ **Responsive UI** — animated title screen, pause overlay, game over with score summary

## Quick Start

### Prerequisites
- Python 3.12 or later
- pip (Python package manager)

### Installation

```bash
# Clone the repository
cd Pacman

# Install dependencies
pip install -r requirements.txt

# Run the game
python main.py
```

## Controls

| Key | Action |
|-----|--------|
| **Arrow Keys** / **WASD** | Move Pac-Man |
| **Enter** / **Space** | Start game / Restart |
| **ESC** | Pause / Resume |

## Project Structure

```
Pacman/
├── main.py                 # Entry point
├── requirements.txt        # Dependencies
├── README.md               # This file
└── src/
    ├── __init__.py
    ├── constants.py        # Colors, dimensions, enums
    ├── game.py             # Game loop & state management
    ├── renderer.py         # Render orchestrator
    ├── effects.py          # Glow, particles, pulse effects
    ├── maze.py             # Maze data & layout
    ├── maze_renderer.py    # Maze drawing with neon effects
    ├── entities.py         # Pac-Man & Ghost data classes
    ├── entity_renderer.py  # Entity drawing with gradients
    ├── hud.py              # Score, lives, level display
    └── screens.py          # Title, pause, game over screens
```

## Architecture

The codebase separates **data** from **rendering**:
- `maze.py` and `entities.py` hold game state (positions, scores, tile types)
- `maze_renderer.py` and `entity_renderer.py` handle all visual output
- `renderer.py` orchestrates layers: background → maze → entities → particles → HUD → screens
- `game.py` runs the main loop and manages state transitions

## License

This project is for educational purposes.
