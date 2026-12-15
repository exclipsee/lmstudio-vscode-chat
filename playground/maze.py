"""Animated terminal maze: watch a maze get carved, then solved.

Run it:
    python3 playground/maze.py                 # fill the terminal
    python3 playground/maze.py -W 20 -H 10     # a small maze
    python3 playground/maze.py --seed 42       # the same maze every time
    python3 playground/maze.py --instant       # skip the animation

Concepts on display:
    - Depth-first search with an explicit stack (maze generation)
    - Breadth-first search with a deque (shortest-path solving)
    - Generators (`yield`) to pause an algorithm after each step
    - ANSI escape codes to draw colors and redraw the screen in place
"""

import argparse
import random
import shutil
import sys
import time
from collections import deque

# Cell states in the drawing grid.
WALL, OPEN, HEAD, EXPLORED, PATH = range(5)

# 256-color codes that sweep around the color wheel, used for the solver's wave.
RAINBOW = [196, 202, 208, 214, 220, 226, 190, 154, 118, 82, 46, 47, 48, 49, 50,
           51, 45, 39, 33, 27, 21, 57, 93, 129, 165, 201, 200, 199, 198, 197]

RESET = "\x1b[0m"
HOME = "\x1b[H"
CLEAR = "\x1b[2J"
HIDE_CURSOR = "\x1b[?25l"
SHOW_CURSOR = "\x1b[?25h"

DIRECTIONS = [(-1, 0), (1, 0), (0, -1), (0, 1)]


def block(color: int) -> str:
    """Two spaces with a background color: one square 'pixel' in the terminal."""
    return f"\x1b[48;5;{color}m  "


class Maze:
    """A maze of `width` x `height` rooms, drawn on a (2h+1) x (2w+1) grid.

    Rooms sit at odd grid coordinates; the even squares between them are
    walls that get knocked down to connect neighboring rooms.
    """

    def __init__(self, width: int, height: int, rng: random.Random):
        self.width = width
        self.height = height
        self.rng = rng
        self.rows = 2 * height + 1
        self.cols = 2 * width + 1
        self.grid = [[WALL] * self.cols for _ in range(self.rows)]
        self.distance: dict[tuple[int, int], int] = {}

    # ---- generation -------------------------------------------------------

    def carve(self):
        """Randomized depth-first search. Yields after every move."""
        start = (0, 0)
        visited = {start}
        stack = [start]
        self.grid[1][1] = HEAD

        while stack:
            y, x = stack[-1]
            unvisited = [
                (y + dy, x + dx)
                for dy, dx in DIRECTIONS
                if 0 <= y + dy < self.height
                and 0 <= x + dx < self.width
                and (y + dy, x + dx) not in visited
            ]
            self.grid[2 * y + 1][2 * x + 1] = OPEN

            if not unvisited:
                stack.pop()  # dead end: back up
                if stack:
                    py, px = stack[-1]
                    self.grid[2 * py + 1][2 * px + 1] = HEAD
                yield
                continue

            ny, nx = self.rng.choice(unvisited)
            self.grid[y + ny + 1][x + nx + 1] = OPEN  # the wall between the two rooms
            self.grid[2 * ny + 1][2 * nx + 1] = HEAD
            visited.add((ny, nx))
            stack.append((ny, nx))
            yield

    # ---- solving ----------------------------------------------------------

    def solve(self):
        """Breadth-first search from top-left to bottom-right. Yields per step."""
        start = (1, 1)
        goal = (self.rows - 2, self.cols - 2)
        came_from = {start: None}
        self.distance = {start: 0}
        queue = deque([start])
        self.grid[1][1] = EXPLORED

        while queue:
            current = queue.popleft()
            if current == goal:
                break
            r, c = current
            for dr, dc in DIRECTIONS:
                nxt = (r + dr, c + dc)
                if self.grid[nxt[0]][nxt[1]] == OPEN and nxt not in came_from:
                    came_from[nxt] = current
                    self.distance[nxt] = self.distance[current] + 1
                    self.grid[nxt[0]][nxt[1]] = EXPLORED
                    queue.append(nxt)
            yield

        # Walk backwards from the goal to draw the shortest path.
        node = goal
        while node is not None:
            self.grid[node[0]][node[1]] = PATH
            node = came_from[node]
            yield

    # ---- drawing ----------------------------------------------------------

    def render(self, status: str = "") -> str:
        band = max(1, (self.width + self.height) // 12)  # how wide each color stripe is
        lines = []
        for r, row in enumerate(self.grid):
            parts = []
            for c, state in enumerate(row):
                if state == WALL:
                    parts.append(block(236))
                elif state == OPEN:
                    parts.append(block(252))
                elif state == HEAD:
                    parts.append(block(201))
                elif state == EXPLORED:
                    d = self.distance.get((r, c), 0)
                    parts.append(block(RAINBOW[(d // band) % len(RAINBOW)]))
                else:  # PATH
                    parts.append(block(231))
            lines.append("".join(parts) + RESET)
        lines.append(f"{status}\x1b[K")
        return "\n".join(lines)


def animate(maze: Maze, steps, label: str, per_frame: int, delay: float, instant: bool) -> int:
    """Drive a generator, redrawing every `per_frame` steps. Returns step count."""
    count = 0
    for count, _ in enumerate(steps, start=1):
        if not instant and count % per_frame == 0:
            sys.stdout.write(HOME + maze.render(f" {label}  step {count}"))
            sys.stdout.flush()
            time.sleep(delay)
    return count


def fit_to_terminal() -> tuple[int, int]:
    cols, rows = shutil.get_terminal_size((80, 24))
    width = max(2, (cols // 2 - 1) // 2)
    height = max(2, (rows - 2) // 2)
    return width, height


def main() -> None:
    auto_w, auto_h = fit_to_terminal()
    parser = argparse.ArgumentParser(description="Generate and solve a maze, animated.")
    parser.add_argument("-W", "--width", type=int, default=auto_w, help="rooms across")
    parser.add_argument("-H", "--height", type=int, default=auto_h, help="rooms down")
    parser.add_argument("--seed", type=int, help="random seed, for repeatable mazes")
    parser.add_argument("--delay", type=float, default=0.01, help="seconds between frames")
    parser.add_argument("--instant", action="store_true", help="skip the animation")
    args = parser.parse_args()

    seed = args.seed if args.seed is not None else random.randrange(1_000_000)
    maze = Maze(max(2, args.width), max(2, args.height), random.Random(seed))
    # Bigger mazes take more steps per frame so the show lasts a few seconds.
    per_frame = max(1, (maze.width * maze.height) // 250)

    sys.stdout.write(CLEAR + HIDE_CURSOR)
    try:
        carve_steps = animate(maze, maze.carve(), "carving...", per_frame, args.delay, args.instant)
        solve_steps = animate(maze, maze.solve(), "solving...", per_frame, args.delay, args.instant)
        path_len = sum(row.count(PATH) for row in maze.grid)
        explored = len(maze.distance)
        sys.stdout.write(HOME + maze.render(
            f" {maze.width}x{maze.height} maze, seed {seed}: "
            f"carved in {carve_steps} steps, explored {explored} squares, "
            f"shortest path {path_len} squares"
        ) + "\n")
    except KeyboardInterrupt:
        sys.stdout.write(RESET + "\n")
    finally:
        sys.stdout.write(SHOW_CURSOR)
        sys.stdout.flush()


if __name__ == "__main__":
    main()
