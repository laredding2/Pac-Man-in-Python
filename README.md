# 🟡 PAC-MAN in Python

A faithful recreation of the classic 1980 arcade game built with Python and Pygame.

![Python](https://img.shields.io/badge/Python-3.7+-blue.svg)
![Pygame](https://img.shields.io/badge/Pygame-2.0+-green.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

## Features

- **Classic Gameplay** — Navigate the maze, eat dots, avoid ghosts, and chase high scores
- **Authentic Ghost AI** — Each ghost has unique behavior patterns:
  - 🔴 **Blinky** — Directly chases Pac-Man
  - 🩷 **Pinky** — Targets 4 tiles ahead of Pac-Man
  - 🩵 **Inky** — Uses Blinky's position for complex flanking maneuvers
  - 🟠 **Clyde** — Chases when far, retreats when close
- **Power Pellets** — Turn the tables and eat frightened ghosts for bonus points
- **Ghost Modes** — Scatter/Chase cycles just like the arcade original
- **Death Animation** — Classic Pac-Man deflating death cutscene
- **Score System** — Dots (10 pts), Power Pellets (50 pts), Ghosts (200-1600 pts)

## Installation

### Prerequisites

- Python 3.7 or higher
- pip (Python package manager)

### Setup

1. Clone the repository:
   ```bash
   git clone https://github.com/laredding2/Pac-Man-in-Python.git
   cd Pac-Man-in-Python
   ```

2. Install dependencies:
   ```bash
   pip install pygame
   ```

3. Run the game:
   ```bash
   python "Pac-Man in Python.py"
   ```

## Controls

| Key | Action |
|-----|--------|
| `↑` / `W` | Move Up |
| `↓` / `S` | Move Down |
| `←` / `A` | Move Left |
| `→` / `D` | Move Right |
| `R` | Restart (after game over) |
| `ESC` | Quit |

## Gameplay

### Objective
Clear the maze by eating all dots while avoiding the ghosts. Eat power pellets to temporarily turn ghosts blue and vulnerable.

### Scoring
| Item | Points |
|------|--------|
| Dot | 10 |
| Power Pellet | 50 |
| 1st Ghost | 200 |
| 2nd Ghost | 400 |
| 3rd Ghost | 800 |
| 4th Ghost | 1600 |

### Ghost Behavior

Ghosts alternate between **Scatter** mode (heading to their corner) and **Chase** mode (pursuing Pac-Man). When Pac-Man eats a power pellet, ghosts enter **Frightened** mode and can be eaten for bonus points.

## Project Structure

```
pacman-python/
├── Pac-Man in Python.py      # Main game file
└── README.md                 # This file
└── LICENSE.md                # MIT License file
```

## Technical Details

- **Resolution:** 672 × 824 pixels
- **Maze:** 28 × 31 tiles
- **Frame Rate:** 60 FPS
- **Tile Size:** 24 × 24 pixels

## Customization

You can modify the game by editing constants at the top of `Pac-Man in Python.py`:

```python
TILE_SIZE = 24      # Size of each maze tile
FPS = 60            # Game frame rate
```

Ghost behavior can be tweaked by modifying the `Ghost` class chase targets and timing values in the `Game` class.

## To-Do List

- Add a cheat menu.
- Make the game look prettier.
- Compile the project into a Windows binary.
- Optimize the project.


## License

This project is licensed under the MIT License. See [LICENSE](LICENSE) for details.

## Acknowledgments

- Original Pac-Man by Toru Iwatani / Namco (1980)
- Built with [Pygame](https://www.pygame.org/)

---

*This is a fan recreation for educational purposes. Pac-Man™ is a trademark of Bandai Namco Entertainment Inc.*
