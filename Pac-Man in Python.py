#!/usr/bin/env python3
"""
PAC-MAN in Python
A faithful recreation of the classic arcade game using Pygame.
"""

import pygame
import random
import math
from enum import Enum
from collections import deque

# Initialize Pygame
pygame.init()
pygame.mixer.init()

# Constants
TILE_SIZE = 24
MAZE_WIDTH = 28
MAZE_HEIGHT = 31
SCREEN_WIDTH = TILE_SIZE * MAZE_WIDTH
SCREEN_HEIGHT = TILE_SIZE * MAZE_HEIGHT + 80  # Extra space for score

FPS = 60

# Colors
BLACK = (0, 0, 0)
YELLOW = (255, 255, 0)
WHITE = (255, 255, 255)
BLUE = (33, 33, 222)
RED = (255, 0, 0)
PINK = (255, 184, 222)
CYAN = (0, 255, 255)
ORANGE = (255, 184, 82)
FRIGHTENED_BLUE = (33, 33, 222)
FRIGHTENED_WHITE = (255, 255, 255)
WALL_BLUE = (33, 33, 222)
DOT_COLOR = (255, 184, 174)

# Directions
class Direction(Enum):
    NONE = 0
    UP = 1
    DOWN = 2
    LEFT = 3
    RIGHT = 4

DIRECTION_VECTORS = {
    Direction.NONE: (0, 0),
    Direction.UP: (0, -1),
    Direction.DOWN: (0, 1),
    Direction.LEFT: (-1, 0),
    Direction.RIGHT: (1, 0),
}

OPPOSITE_DIRECTION = {
    Direction.NONE: Direction.NONE,
    Direction.UP: Direction.DOWN,
    Direction.DOWN: Direction.UP,
    Direction.LEFT: Direction.RIGHT,
    Direction.RIGHT: Direction.LEFT,
}

# Ghost modes
class GhostMode(Enum):
    SCATTER = 0
    CHASE = 1
    FRIGHTENED = 2
    EATEN = 3

# Maze layout (0=empty, 1=wall, 2=dot, 3=power pellet, 4=ghost house door)
MAZE_TEMPLATE = [
    "1111111111111111111111111111",
    "1222222222222112222222222221",
    "1311112111112112111121111131",
    "1211112111112112111121111121",
    "1211112111112112111121111121",
    "1222222222222222222222222221",
    "1211112112111111112112111121",
    "1211112112111111112112111121",
    "1222222112222112222112222221",
    "1111112111110110111112111111",
    "0000012111110110111112100000",
    "0000012110000000001112100000",
    "0000012110111441110112100000",
    "1111112110100000010112111111",
    "0000002000100000010002000000",
    "1111112110100000010112111111",
    "0000012110111111110112100000",
    "0000012110000000001112100000",
    "0000012110111111110112100000",
    "1111112110111111110112111111",
    "1222222222222112222222222221",
    "1211112111112112111121111121",
    "1211112111112112111121111121",
    "1322112222222002222222112231",
    "1112112112111111112112112111",
    "1112112112111111112112112111",
    "1222222112222112222112222221",
    "1211111111112112111111111121",
    "1211111111112112111111111121",
    "1222222222222222222222222221",
    "1111111111111111111111111111",
]


class Maze:
    def __init__(self):
        self.grid = []
        self.dots_remaining = 0
        self.reset()

    def reset(self):
        self.grid = []
        self.dots_remaining = 0
        for row in MAZE_TEMPLATE:
            maze_row = []
            for char in row:
                cell = int(char)
                maze_row.append(cell)
                if cell == 2 or cell == 3:
                    self.dots_remaining += 1
            self.grid.append(maze_row)

    def get_cell(self, x, y):
        if 0 <= x < MAZE_WIDTH and 0 <= y < MAZE_HEIGHT:
            return self.grid[y][x]
        return 0

    def is_wall(self, x, y):
        cell = self.get_cell(x, y)
        return cell == 1

    def is_ghost_house_door(self, x, y):
        return self.get_cell(x, y) == 4

    def eat_dot(self, x, y):
        cell = self.get_cell(x, y)
        if cell == 2:
            self.grid[y][x] = 0
            self.dots_remaining -= 1
            return 10
        elif cell == 3:
            self.grid[y][x] = 0
            self.dots_remaining -= 1
            return 50
        return 0

    def draw(self, screen):
        for y, row in enumerate(self.grid):
            for x, cell in enumerate(row):
                px, py = x * TILE_SIZE, y * TILE_SIZE + 40

                if cell == 1:
                    # Draw wall
                    self._draw_wall_tile(screen, x, y, px, py)
                elif cell == 2:
                    # Draw dot
                    pygame.draw.circle(
                        screen, DOT_COLOR,
                        (px + TILE_SIZE // 2, py + TILE_SIZE // 2), 2
                    )
                elif cell == 3:
                    # Draw power pellet (blinking)
                    if pygame.time.get_ticks() % 400 < 200:
                        pygame.draw.circle(
                            screen, DOT_COLOR,
                            (px + TILE_SIZE // 2, py + TILE_SIZE // 2), 6
                        )
                elif cell == 4:
                    # Draw ghost house door
                    pygame.draw.rect(
                        screen, PINK,
                        (px, py + TILE_SIZE // 2 - 2, TILE_SIZE, 4)
                    )

    def _draw_wall_tile(self, screen, x, y, px, py):
        # Simple wall drawing with rounded corners effect
        neighbors = {
            'up': self.is_wall(x, y - 1) or y == 0,
            'down': self.is_wall(x, y + 1) or y == MAZE_HEIGHT - 1,
            'left': self.is_wall(x - 1, y) or x == 0,
            'right': self.is_wall(x + 1, y) or x == MAZE_WIDTH - 1,
        }

        # Draw blue walls with thickness
        center_x = px + TILE_SIZE // 2
        center_y = py + TILE_SIZE // 2
        half = TILE_SIZE // 2

        if neighbors['up']:
            pygame.draw.line(screen, WALL_BLUE, (center_x, center_y), (center_x, py), 3)
        if neighbors['down']:
            pygame.draw.line(screen, WALL_BLUE, (center_x, center_y), (center_x, py + TILE_SIZE), 3)
        if neighbors['left']:
            pygame.draw.line(screen, WALL_BLUE, (center_x, center_y), (px, center_y), 3)
        if neighbors['right']:
            pygame.draw.line(screen, WALL_BLUE, (center_x, center_y), (px + TILE_SIZE, center_y), 3)

        # Fill center if surrounded
        if all(neighbors.values()):
            pygame.draw.rect(screen, WALL_BLUE, (px + 2, py + 2, TILE_SIZE - 4, TILE_SIZE - 4))


class PacMan:
    def __init__(self):
        self.reset()
        self.animation_frame = 0
        self.animation_timer = 0
        self.dying = False
        self.death_frame = 0
        self.death_timer = 0
        self.death_complete = False

    def reset(self):
        self.x = 13.5
        self.y = 23
        self.direction = Direction.LEFT
        self.next_direction = Direction.LEFT
        self.speed = 0.11
        self.animation_frame = 0
        self.dying = False
        self.death_frame = 0
        self.death_timer = 0
        self.death_complete = False

    def start_death(self):
        """Begin the death animation"""
        self.dying = True
        self.death_frame = 0
        self.death_timer = 0
        self.death_complete = False

    def update_death(self):
        """Update death animation, returns True when complete"""
        if not self.dying:
            return False
        
        self.death_timer += 1
        # Each frame lasts about 6 game ticks
        if self.death_timer >= 6:
            self.death_timer = 0
            self.death_frame += 1
            if self.death_frame >= 12:  # 12 frames of death animation
                self.death_complete = True
                return True
        return False

    def update(self, maze):
        # Get current tile
        tile_x = round(self.x)
        tile_y = round(self.y)
        
        # Check if we're close to tile center
        at_tile_center_x = abs(self.x - tile_x) < 0.15
        at_tile_center_y = abs(self.y - tile_y) < 0.15
        
        # Try to change direction
        if self.next_direction != self.direction:
            dx, dy = DIRECTION_VECTORS[self.next_direction]
            next_tile_x = tile_x + dx
            next_tile_y = tile_y + dy
            
            # For turning, we need to be aligned on the perpendicular axis
            can_turn = False
            if self.next_direction in [Direction.UP, Direction.DOWN]:
                # Vertical movement - need to be centered horizontally
                if at_tile_center_x and not maze.is_wall(next_tile_x, next_tile_y):
                    can_turn = True
                    self.x = tile_x  # Snap to center
            else:
                # Horizontal movement - need to be centered vertically
                if at_tile_center_y and not maze.is_wall(next_tile_x, next_tile_y):
                    can_turn = True
                    self.y = tile_y  # Snap to center
            
            if can_turn:
                self.direction = self.next_direction

        # Move in current direction
        dx, dy = DIRECTION_VECTORS[self.direction]
        new_x = self.x + dx * self.speed
        new_y = self.y + dy * self.speed
        
        # Check if we can move to the new position
        # Look at the tile we're moving into
        if dx != 0:  # Horizontal movement
            check_x = tile_x + dx if abs(new_x - tile_x) > 0.5 or dx == (1 if new_x > self.x else -1) else tile_x
            if not maze.is_wall(tile_x + dx, tile_y):
                self.x = new_x
            else:
                # Stop at tile center
                self.x = tile_x
        elif dy != 0:  # Vertical movement
            if not maze.is_wall(tile_x, tile_y + dy):
                self.y = new_y
            else:
                # Stop at tile center
                self.y = tile_y

        # Tunnel wrap-around
        if self.x < -0.5:
            self.x = MAZE_WIDTH - 0.5
        elif self.x > MAZE_WIDTH - 0.5:
            self.x = -0.5

        # Update animation only when moving
        if self.direction != Direction.NONE:
            self.animation_timer += 1
            if self.animation_timer >= 3:
                self.animation_timer = 0
                self.animation_frame = (self.animation_frame + 1) % 4

    def _can_move(self, direction, maze):
        """Check if Pac-Man can move in a direction from current tile"""
        tile_x = round(self.x)
        tile_y = round(self.y)
        dx, dy = DIRECTION_VECTORS[direction]
        return not maze.is_wall(tile_x + dx, tile_y + dy)

    def get_tile(self):
        return int(self.x + 0.5), int(self.y + 0.5)

    def draw(self, screen):
        px = int(self.x * TILE_SIZE) + TILE_SIZE // 2
        py = int(self.y * TILE_SIZE) + TILE_SIZE // 2 + 40
        radius = int(TILE_SIZE * 0.6)

        if self.dying:
            # Death animation - Pac-Man shrinks and spins
            if self.death_frame < 11:
                # Calculate the angle sweep for death animation
                # Start as full circle, end as nothing
                progress = self.death_frame / 10.0
                
                # First pause with mouth open, then shrink from bottom
                if self.death_frame < 2:
                    # Initial pause - mouth wide open facing up
                    start_angle = 70
                    end_angle = 290
                else:
                    # Shrinking animation - the "mouth" expands from bottom
                    shrink_progress = (self.death_frame - 2) / 8.0
                    start_angle = 90 + shrink_progress * 180
                    end_angle = 90 + 360 - shrink_progress * 180
                    
                    if end_angle <= start_angle:
                        return  # Fully consumed
                
                # Draw the shrinking Pac-Man
                points = [(px, py)]
                for angle in range(int(start_angle), int(end_angle) + 1, 5):
                    rad = math.radians(angle)
                    points.append((
                        px + int(radius * math.cos(rad)),
                        py - int(radius * math.sin(rad))
                    ))
                points.append((px, py))

                if len(points) > 2:
                    pygame.draw.polygon(screen, YELLOW, points)
            
            elif self.death_frame == 11:
                # Final frame - small burst/poof effect
                for i in range(8):
                    angle = math.radians(i * 45)
                    burst_x = px + int(10 * math.cos(angle))
                    burst_y = py - int(10 * math.sin(angle))
                    pygame.draw.circle(screen, YELLOW, (burst_x, burst_y), 3)
            
            return

        # Normal Pac-Man drawing
        # Mouth animation angles
        mouth_angles = [45, 30, 10, 30]
        mouth_angle = mouth_angles[self.animation_frame]

        # Direction angles
        direction_angles = {
            Direction.RIGHT: 0,
            Direction.UP: 90,
            Direction.LEFT: 180,
            Direction.DOWN: 270,
            Direction.NONE: 0,
        }
        base_angle = direction_angles[self.direction]

        # Draw Pac-Man as a pie slice
        start_angle = math.radians(base_angle + mouth_angle)
        end_angle = math.radians(base_angle + 360 - mouth_angle)

        points = [(px, py)]
        for angle in range(int(math.degrees(start_angle)), int(math.degrees(end_angle)) + 1, 5):
            rad = math.radians(angle)
            points.append((
                px + int(radius * math.cos(rad)),
                py - int(radius * math.sin(rad))
            ))
        points.append((px, py))

        if len(points) > 2:
            pygame.draw.polygon(screen, YELLOW, points)


class Ghost:
    def __init__(self, name, color, scatter_target, start_x, start_y):
        self.name = name
        self.color = color
        self.scatter_target = scatter_target
        self.start_x = start_x
        self.start_y = start_y
        self.reset()

    def reset(self):
        self.x = self.start_x
        self.y = self.start_y
        self.direction = Direction.LEFT
        self.mode = GhostMode.SCATTER
        self.speed = 0.08
        self.frightened_timer = 0
        self.in_house = self.start_y >= 12 and self.name != "Blinky"  # Blinky starts outside
        self.exit_timer = 0

    def update(self, maze, pacman, blinky=None):
        if self.mode == GhostMode.FRIGHTENED:
            self.frightened_timer -= 1
            if self.frightened_timer <= 0:
                self.mode = GhostMode.CHASE

        # Handle ghost house exit
        if self.in_house:
            self.exit_timer += 1
            # Stagger ghost exits
            exit_delay = {"Blinky": 0, "Pinky": 60, "Inky": 180, "Clyde": 300}
            if self.exit_timer < exit_delay.get(self.name, 0):
                return
            
            # Move up to exit the house
            target_x = 13.5
            target_y = 11.0
            
            # First center horizontally
            if abs(self.x - target_x) > 0.1:
                if self.x < target_x:
                    self.x += self.speed
                else:
                    self.x -= self.speed
            # Then move up
            elif self.y > target_y:
                self.y -= self.speed
            else:
                self.in_house = False
                self.y = target_y
                self.x = target_x
                self.direction = Direction.LEFT
            return

        # Get target based on mode
        if self.mode == GhostMode.SCATTER:
            target = self.scatter_target
        elif self.mode == GhostMode.FRIGHTENED:
            # Random movement when frightened
            target = (random.randint(0, MAZE_WIDTH - 1), random.randint(0, MAZE_HEIGHT - 1))
        elif self.mode == GhostMode.EATEN:
            target = (13, 14)  # Ghost house center
            self.speed = 0.16
            # Check if reached ghost house
            if abs(self.x - 13.5) < 0.5 and abs(self.y - 14) < 0.5:
                self.mode = GhostMode.CHASE
                self.speed = 0.08
                self.x = 13.5
                self.y = 14
        else:
            target = self._get_chase_target(pacman, blinky)

        # Move towards target
        self._move_towards_target(target, maze)

        # Tunnel wrap-around
        if self.x < -0.5:
            self.x = MAZE_WIDTH - 0.5
        elif self.x > MAZE_WIDTH - 0.5:
            self.x = -0.5

    def _get_chase_target(self, pacman, blinky):
        px, py = pacman.get_tile()

        if self.name == "Blinky":
            # Blinky directly targets Pac-Man
            return (px, py)
        elif self.name == "Pinky":
            # Pinky targets 4 tiles ahead of Pac-Man
            dx, dy = DIRECTION_VECTORS[pacman.direction]
            return (px + dx * 4, py + dy * 4)
        elif self.name == "Inky":
            # Inky uses Blinky's position for complex targeting
            dx, dy = DIRECTION_VECTORS[pacman.direction]
            ahead_x, ahead_y = px + dx * 2, py + dy * 2
            if blinky:
                return (2 * ahead_x - int(blinky.x), 2 * ahead_y - int(blinky.y))
            return (px, py)
        else:  # Clyde
            # Clyde chases when far, scatters when close
            dist = math.sqrt((self.x - px) ** 2 + (self.y - py) ** 2)
            if dist > 8:
                return (px, py)
            return self.scatter_target

    def _move_towards_target(self, target, maze):
        # Get current tile position
        current_tile_x = round(self.x)
        current_tile_y = round(self.y)
        
        # Check if we're at a tile center (decision point)
        at_tile_center = abs(self.x - current_tile_x) < 0.05 and abs(self.y - current_tile_y) < 0.05
        
        if at_tile_center:
            # Snap to tile center
            self.x = current_tile_x
            self.y = current_tile_y
            
            # Get possible directions (can't reverse unless no other option)
            possible = []
            for direction in [Direction.UP, Direction.LEFT, Direction.DOWN, Direction.RIGHT]:
                if direction == OPPOSITE_DIRECTION[self.direction]:
                    continue

                dx, dy = DIRECTION_VECTORS[direction]
                next_tile_x = current_tile_x + dx
                next_tile_y = current_tile_y + dy

                # Check if the next tile is walkable
                if not maze.is_wall(next_tile_x, next_tile_y):
                    # Ghosts can't enter ghost house door unless eaten
                    if maze.is_ghost_house_door(next_tile_x, next_tile_y) and self.mode != GhostMode.EATEN:
                        continue
                    possible.append(direction)

            if not possible:
                # Dead end, must reverse
                possible = [OPPOSITE_DIRECTION[self.direction]]

            # Choose direction closest to target
            best_direction = possible[0]
            best_distance = float('inf')

            for direction in possible:
                dx, dy = DIRECTION_VECTORS[direction]
                next_x = current_tile_x + dx
                next_y = current_tile_y + dy
                dist = (next_x - target[0]) ** 2 + (next_y - target[1]) ** 2

                if dist < best_distance:
                    best_distance = dist
                    best_direction = direction

            self.direction = best_direction

        # Move in current direction
        dx, dy = DIRECTION_VECTORS[self.direction]
        new_x = self.x + dx * self.speed
        new_y = self.y + dy * self.speed
        
        # Check if the move is valid (not going into a wall)
        next_tile_x = round(new_x + dx * 0.5)
        next_tile_y = round(new_y + dy * 0.5)
        
        if not maze.is_wall(next_tile_x, next_tile_y) or (maze.is_ghost_house_door(next_tile_x, next_tile_y) and self.mode == GhostMode.EATEN):
            self.x = new_x
            self.y = new_y
        else:
            # Snap to tile center if we can't move further
            self.x = round(self.x)
            self.y = round(self.y)

    def set_frightened(self):
        if self.mode != GhostMode.EATEN:
            self.mode = GhostMode.FRIGHTENED
            self.frightened_timer = 420  # 7 seconds at 60 FPS
            self.direction = OPPOSITE_DIRECTION[self.direction]

    def get_tile(self):
        return int(self.x + 0.5), int(self.y + 0.5)

    def draw(self, screen):
        px = int(self.x * TILE_SIZE) + TILE_SIZE // 2
        py = int(self.y * TILE_SIZE) + TILE_SIZE // 2 + 40

        # Determine color
        if self.mode == GhostMode.FRIGHTENED:
            if self.frightened_timer < 120 and (self.frightened_timer // 10) % 2 == 0:
                color = FRIGHTENED_WHITE
            else:
                color = FRIGHTENED_BLUE
        elif self.mode == GhostMode.EATEN:
            # Just draw eyes
            self._draw_eyes(screen, px, py)
            return
        else:
            color = self.color

        # Draw ghost body
        radius = int(TILE_SIZE * 0.55)

        # Top half circle
        pygame.draw.circle(screen, color, (px, py - 2), radius)

        # Bottom rectangle with wavy edge
        rect_top = py - 2
        rect_bottom = py + radius - 2
        pygame.draw.rect(screen, color, (px - radius, rect_top, radius * 2, radius))

        # Wavy bottom
        wave_height = 4
        wave_count = 3
        wave_width = (radius * 2) // wave_count

        for i in range(wave_count):
            wave_x = px - radius + i * wave_width + wave_width // 2
            pygame.draw.circle(screen, BLACK, (wave_x, rect_bottom), wave_width // 2)

        # Draw eyes
        self._draw_eyes(screen, px, py)

    def _draw_eyes(self, screen, px, py):
        # Eye positions
        left_eye_x = px - 5
        right_eye_x = px + 5
        eye_y = py - 4

        # White of eyes
        pygame.draw.circle(screen, WHITE, (left_eye_x, eye_y), 5)
        pygame.draw.circle(screen, WHITE, (right_eye_x, eye_y), 5)

        # Pupils - look in direction of movement
        dx, dy = DIRECTION_VECTORS[self.direction]
        pupil_offset_x = dx * 2
        pupil_offset_y = dy * 2

        pygame.draw.circle(screen, BLUE, (left_eye_x + pupil_offset_x, eye_y + pupil_offset_y), 2)
        pygame.draw.circle(screen, BLUE, (right_eye_x + pupil_offset_x, eye_y + pupil_offset_y), 2)


class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("PAC-MAN")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 36)
        self.small_font = pygame.font.Font(None, 24)

        self.maze = Maze()
        self.pacman = PacMan()
        self.ghosts = [
            Ghost("Blinky", RED, (MAZE_WIDTH - 3, 0), 13.5, 11),      # Starts outside
            Ghost("Pinky", PINK, (2, 0), 13.5, 14),                    # Starts in house center
            Ghost("Inky", CYAN, (MAZE_WIDTH - 1, MAZE_HEIGHT - 1), 11.5, 14),  # Starts in house left
            Ghost("Clyde", ORANGE, (0, MAZE_HEIGHT - 1), 15.5, 14),   # Starts in house right
        ]

        self.score = 0
        self.lives = 3
        self.level = 1
        self.game_over = False
        self.game_won = False
        self.ghost_eaten_score = 200
        
        # Death cutscene state
        self.death_cutscene = False
        self.death_pause_timer = 0

        # Mode timing
        self.mode_timer = 0
        self.scatter_mode = True
        self.scatter_times = [420, 420, 300, 300]  # 7, 7, 5, 5 seconds
        self.chase_times = [1200, 1200, 1200, float('inf')]  # 20, 20, 20, inf seconds
        self.mode_index = 0

    def reset_positions(self):
        self.pacman.reset()
        for ghost in self.ghosts:
            ghost.reset()
        self.mode_timer = 0
        self.scatter_mode = True
        self.mode_index = 0

    def reset_level(self):
        self.maze.reset()
        self.reset_positions()
        self.ghost_eaten_score = 200

    def handle_input(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return False
                elif event.key == pygame.K_r and (self.game_over or self.game_won):
                    self.__init__()
                elif event.key == pygame.K_UP or event.key == pygame.K_w:
                    self.pacman.next_direction = Direction.UP
                elif event.key == pygame.K_DOWN or event.key == pygame.K_s:
                    self.pacman.next_direction = Direction.DOWN
                elif event.key == pygame.K_LEFT or event.key == pygame.K_a:
                    self.pacman.next_direction = Direction.LEFT
                elif event.key == pygame.K_RIGHT or event.key == pygame.K_d:
                    self.pacman.next_direction = Direction.RIGHT
        return True

    def update(self):
        if self.game_over or self.game_won:
            return

        # Handle death cutscene
        if self.death_cutscene:
            if self.death_pause_timer > 0:
                # Initial pause before death animation
                self.death_pause_timer -= 1
                return
            
            # Run death animation
            if self.pacman.update_death():
                # Death animation complete
                self.death_cutscene = False
                self.lives -= 1
                if self.lives <= 0:
                    self.game_over = True
                else:
                    # Short pause then reset positions
                    self.reset_positions()
            return

        # Update mode timer
        self.mode_timer += 1
        if self.scatter_mode:
            if self.mode_timer >= self.scatter_times[min(self.mode_index, len(self.scatter_times) - 1)]:
                self.scatter_mode = False
                self.mode_timer = 0
        else:
            if self.mode_timer >= self.chase_times[min(self.mode_index, len(self.chase_times) - 1)]:
                self.scatter_mode = True
                self.mode_timer = 0
                self.mode_index += 1

        # Update ghost modes
        for ghost in self.ghosts:
            if ghost.mode not in [GhostMode.FRIGHTENED, GhostMode.EATEN]:
                ghost.mode = GhostMode.SCATTER if self.scatter_mode else GhostMode.CHASE

        # Update Pac-Man
        self.pacman.update(self.maze)

        # Check for dot eating
        tile_x, tile_y = self.pacman.get_tile()
        cell = self.maze.get_cell(tile_x, tile_y)

        if cell == 3:  # Power pellet
            points = self.maze.eat_dot(tile_x, tile_y)
            self.score += points
            self.ghost_eaten_score = 200
            for ghost in self.ghosts:
                ghost.set_frightened()
        elif cell == 2:  # Regular dot
            points = self.maze.eat_dot(tile_x, tile_y)
            self.score += points

        # Check win condition
        if self.maze.dots_remaining == 0:
            self.game_won = True
            return

        # Update ghosts
        blinky = self.ghosts[0]
        for ghost in self.ghosts:
            ghost.update(self.maze, self.pacman, blinky)

        # Check collisions
        for ghost in self.ghosts:
            if abs(self.pacman.x - ghost.x) < 0.8 and abs(self.pacman.y - ghost.y) < 0.8:
                if ghost.mode == GhostMode.FRIGHTENED:
                    ghost.mode = GhostMode.EATEN
                    self.score += self.ghost_eaten_score
                    self.ghost_eaten_score *= 2
                elif ghost.mode != GhostMode.EATEN:
                    # Start death cutscene
                    self.death_cutscene = True
                    self.death_pause_timer = 60  # 1 second pause before animation
                    self.pacman.start_death()
                    return

    def draw(self):
        self.screen.fill(BLACK)

        # Draw header
        score_text = self.font.render(f"SCORE: {self.score}", True, WHITE)
        self.screen.blit(score_text, (10, 8))

        lives_text = self.font.render(f"LIVES: {self.lives}", True, WHITE)
        self.screen.blit(lives_text, (SCREEN_WIDTH - 120, 8))

        # Draw maze
        self.maze.draw(self.screen)

        # Draw Pac-Man
        self.pacman.draw(self.screen)

        # Draw ghosts (hide during death animation, but show during initial pause)
        if not self.death_cutscene or self.death_pause_timer > 0:
            for ghost in self.ghosts:
                ghost.draw(self.screen)

        # Draw "READY!" text during death pause
        if self.death_cutscene and self.death_pause_timer > 0:
            pass  # Just freeze frame, no text needed

        # Draw game over / win message
        if self.game_over:
            self._draw_centered_text("GAME OVER", RED)
            self._draw_centered_text("Press R to restart", WHITE, 40)
        elif self.game_won:
            self._draw_centered_text("YOU WIN!", YELLOW)
            self._draw_centered_text("Press R to restart", WHITE, 40)

        # Draw controls hint
        controls = self.small_font.render("Arrow keys or WASD to move | ESC to quit", True, (100, 100, 100))
        self.screen.blit(controls, (SCREEN_WIDTH // 2 - controls.get_width() // 2, SCREEN_HEIGHT - 25))

        pygame.display.flip()

    def _draw_centered_text(self, text, color, y_offset=0):
        text_surface = self.font.render(text, True, color)
        x = SCREEN_WIDTH // 2 - text_surface.get_width() // 2
        y = SCREEN_HEIGHT // 2 - text_surface.get_height() // 2 + y_offset
        # Draw background box
        padding = 10
        pygame.draw.rect(self.screen, BLACK, (
            x - padding, y - padding,
            text_surface.get_width() + padding * 2,
            text_surface.get_height() + padding * 2
        ))
        self.screen.blit(text_surface, (x, y))

    def run(self):
        running = True
        while running:
            running = self.handle_input()
            self.update()
            self.draw()
            self.clock.tick(FPS)

        pygame.quit()


def main():
    game = Game()
    game.run()


if __name__ == "__main__":
    main()
