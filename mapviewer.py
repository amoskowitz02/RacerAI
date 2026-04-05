#!/usr/bin/env python3
"""Standalone map viewer — cycle through all maps with arrow keys."""

import pygame
import sys
from config import WIN_WIDTH, WIN_HEIGHT, TILESIZE, BLACK
from maps import MAPS
from sprites import SpriteSheet

FPS = 30


def render_map(screen, map_number, map_config, font):
    """Render a single map to the screen."""
    screen.fill(BLACK)
    spritesheet = SpriteSheet(map_config["tileset"])

    for i, row in enumerate(map_config["grid"]):
        for j, col in enumerate(row):
            tile_id = int(col)
            sprite = spritesheet.get_sprite(tile_id % 8, tile_id // 8, TILESIZE, TILESIZE)
            screen.blit(sprite, (j * TILESIZE, i * TILESIZE))

    # Draw start position marker
    start_x, start_y = map_config["start_pos"]
    cx = start_x * TILESIZE + TILESIZE // 2
    cy = start_y * TILESIZE + TILESIZE // 2
    pygame.draw.circle(screen, (255, 255, 0), (cx, cy), 10)
    pygame.draw.circle(screen, (0, 0, 0), (cx, cy), 10, 2)

    # Draw map info
    name = map_config["name"]
    label = font.render(f"Map {map_number}: {name}", True, (255, 255, 255))
    # Draw text background for readability
    bg_rect = pygame.Rect(WIN_WIDTH // 2 - label.get_width() // 2 - 10,
                          WIN_HEIGHT - 50, label.get_width() + 20, 40)
    pygame.draw.rect(screen, (0, 0, 0), bg_rect)
    screen.blit(label, (WIN_WIDTH // 2 - label.get_width() // 2, WIN_HEIGHT - 45))

    # Instructions
    hint = font.render("Arrow keys: navigate | ESC: quit", True, (180, 180, 180))
    screen.blit(hint, (10, 10))


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIN_WIDTH, WIN_HEIGHT))
    pygame.display.set_caption("RacerAI Map Viewer")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("Comic Sans MS", 28)

    map_keys = sorted(MAPS.keys())
    current_idx = 0

    render_map(screen, map_keys[current_idx], MAPS[map_keys[current_idx]], font)
    pygame.display.update()

    running = True
    while running:
        clock.tick(FPS)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key in (pygame.K_RIGHT, pygame.K_d):
                    current_idx = (current_idx + 1) % len(map_keys)
                    render_map(screen, map_keys[current_idx], MAPS[map_keys[current_idx]], font)
                    pygame.display.update()
                elif event.key in (pygame.K_LEFT, pygame.K_a):
                    current_idx = (current_idx - 1) % len(map_keys)
                    render_map(screen, map_keys[current_idx], MAPS[map_keys[current_idx]], font)
                    pygame.display.update()

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
