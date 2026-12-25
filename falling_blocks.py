"""Falling Blocks: dodge the blue blocks for as long as you can.

python falling_blocks.py            play with the arrow keys, Esc to quit
python falling_blocks.py --demo     watch the autopilot play
"""

from __future__ import annotations

import argparse
import random
from dataclasses import dataclass, field

WIDTH, HEIGHT, SIZE = 800, 600, 50
FPS = 30
MAX_BLOCKS = 50
SPAWN_CHANCE = 0.1
MOVES = {"stay": (0, 0), "left": (-SIZE, 0), "right": (SIZE, 0), "up": (0, -SIZE), "down": (0, SIZE)}


@dataclass
class Game:
    """The rules, without any drawing, so that they can be tested and played by a program."""

    seed: int | None = None
    x: int = WIDTH // 2
    y: int = HEIGHT - 2 * SIZE
    score: int = 0
    over: bool = False
    blocks: list[list[int]] = field(default_factory=list)

    def __post_init__(self) -> None:
        self._random = random.Random(self.seed)

    @property
    def speed(self) -> int:
        """Pixels per frame: 10 at the start, 2 more for every 20 blocks dodged, 30 at most."""
        return min(10 + 2 * (self.score // 20), 30)

    def move(self, direction: str) -> None:
        dx, dy = MOVES[direction]
        self.x = min(max(self.x + dx, 0), WIDTH - SIZE)
        self.y = min(max(self.y + dy, 0), HEIGHT - SIZE)

    def hits(self, x: int, y: int) -> bool:
        """Does a player at (x, y) overlap any block?"""
        return any(abs(x - bx) < SIZE and abs(y - by) < SIZE for bx, by in self.blocks)

    def step(self) -> None:
        """Advance one frame: blocks fall, dodged ones score, new ones appear."""
        speed = self.speed
        for block in self.blocks:
            block[1] += speed
        falling = [b for b in self.blocks if b[1] < HEIGHT]
        self.score += len(self.blocks) - len(falling)
        self.blocks = falling
        if len(self.blocks) < MAX_BLOCKS and self._random.random() < SPAWN_CHANCE:
            self.blocks.append([self._random.randrange(0, WIDTH, SIZE), 0])
        self.over = self.hits(self.x, self.y)


def autopilot(game: Game) -> str:
    """Pick the neighbouring column whose next block is farthest away."""

    def free_height(x: int) -> int:
        above = [game.y - by for bx, by in game.blocks if abs(bx - x) < SIZE and by < game.y + SIZE]
        return min(above, default=HEIGHT)

    options = {"stay": game.x, "left": game.x - SIZE, "right": game.x + SIZE}
    safe = {m: x for m, x in options.items() if 0 <= x <= WIDTH - SIZE and not game.hits(x, game.y)}
    if not safe:
        return "stay"
    # on a tie prefer to stay, then to drift towards the middle, where there are two ways out
    return max(safe, key=lambda m: (free_height(safe[m]), m == "stay", -abs(safe[m] - WIDTH // 2)))


def draw(screen, font, game: Game) -> None:  # type: ignore[no-untyped-def]
    import pygame

    screen.fill((38, 42, 51))
    for x in range(0, WIDTH, SIZE):
        pygame.draw.line(screen, (48, 53, 64), (x, 0), (x, HEIGHT))
    for bx, by in game.blocks:
        pygame.draw.rect(screen, (37, 125, 224), (bx + 2, by + 2, SIZE - 4, SIZE - 4), border_radius=8)
    color = (120, 120, 120) if game.over else (244, 114, 48)
    pygame.draw.rect(screen, color, (game.x + 2, game.y + 2, SIZE - 4, SIZE - 4), border_radius=8)
    text = f"Score {game.score}   Speed {game.speed}" + ("   Game over" if game.over else "")
    screen.blit(font.render(text, True, (255, 255, 255)), (12, 10))


def play(demo: bool = False, seed: int | None = None) -> int:
    import pygame

    keys = {pygame.K_LEFT: "left", pygame.K_RIGHT: "right", pygame.K_UP: "up", pygame.K_DOWN: "down"}
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Falling Blocks")
    font, clock, game = pygame.font.Font(None, 40), pygame.time.Clock(), Game(seed)
    running = True
    while running and not game.over:
        for event in pygame.event.get():
            if event.type == pygame.QUIT or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
                running = False
            elif event.type == pygame.KEYDOWN and event.key in keys and not demo:
                game.move(keys[event.key])
        if demo:
            game.move(autopilot(game))
        game.step()
        draw(screen, font, game)
        pygame.display.flip()
        clock.tick(FPS)
    if game.over:
        pygame.time.wait(1500)
    pygame.quit()
    return game.score


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Dodge the falling blocks.")
    parser.add_argument("--demo", action="store_true", help="let the autopilot play")
    parser.add_argument("--seed", type=int, help="repeat the same sequence of blocks")
    arguments = parser.parse_args()
    print("Your score:", play(arguments.demo, arguments.seed))
