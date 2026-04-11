#!/usr/bin/env python3
"""Visual map editor for RacerAI tracks.

Controls:
  Left-click:  Place selected tile (2x2 corners auto-place all 4 sub-tiles)
  Right-click: Erase tile (set to 0). For 2x2 corners, erases all 4 sub-tiles.
  1: Select horizontal road
  2: Select vertical road
  3: Select 1x1 BL corner
  4: Select 1x1 BR corner
  5: Select 1x1 TL corner
  6: Select 1x1 TR corner
  7: Select start/finish (horizontal)
  Q: Select wide TL corner (2x2)
  W: Select wide TR corner (2x2)
  A: Select wide BL corner (2x2)
  S: Select wide BR corner (2x2)
  Arrow keys: Switch between maps
  Ctrl+S: Save all maps to maps.py
  ESC: Quit
"""

import pygame
import sys
import copy
from config import WIN_WIDTH, WIN_HEIGHT, TILESIZE, BLACK
from maps import MAPS
from sprites import SpriteSheet

FPS = 30
COLS = 14
ROWS = 8

# 2x2 corner tile groups: base_id -> (name, sub-tile offsets as (dc, dr))
WIDE_CORNERS = {
    16: ("Wide TL", [(0,0),(1,0),(0,1),(1,1)]),  # 16,17,18,19
    20: ("Wide TR", [(0,0),(1,0),(0,1),(1,1)]),  # 20,21,22,23
    24: ("Wide BL", [(0,0),(1,0),(0,1),(1,1)]),  # 24,25,26,27
    28: ("Wide BR", [(0,0),(1,0),(0,1),(1,1)]),  # 28,29,30,31
}

# Map from any sub-tile to its base and offset
SUBTILE_TO_BASE = {}
for base, (name, offsets) in WIDE_CORNERS.items():
    for i, (dc, dr) in enumerate(offsets):
        SUBTILE_TO_BASE[base + i] = (base, dc, dr)


def grid_deep_copy(grid):
    return [row[:] for row in grid]


def render_map(screen, grid, tileset_path, font, selected_tile, map_num, map_name):
    screen.fill(BLACK)
    spritesheet = SpriteSheet(tileset_path)

    for r, row in enumerate(grid):
        for c, tid in enumerate(row):
            sprite = spritesheet.get_sprite(tid % 8, tid // 8, TILESIZE, TILESIZE)
            screen.blit(sprite, (c * TILESIZE, r * TILESIZE))

    # Draw grid lines
    for c in range(COLS + 1):
        pygame.draw.line(screen, (40, 40, 40), (c * TILESIZE, 0), (c * TILESIZE, ROWS * TILESIZE))
    for r in range(ROWS + 1):
        pygame.draw.line(screen, (40, 40, 40), (0, r * TILESIZE), (COLS * TILESIZE, r * TILESIZE))

    # Legend panel on the right side (below the grid if grid doesn't fill screen)
    # or overlay at the bottom
    tile_names = {
        0: "Erase", 1: "Horiz", 2: "Vert", 3: "1x1 BL", 4: "1x1 BR",
        5: "1x1 TL", 6: "1x1 TR", 7: "Start", 8: "Start V",
        9: "TL-BR ╲", 10: "TR-BL ╱",
        13: "BL-TR ╲", 14: "BR-TL ╱",
        16: "Wide TL", 20: "Wide TR", 24: "Wide BL", 28: "Wide BR",
    }
    name = tile_names.get(selected_tile, f"Tile {selected_tile}")

    px = COLS * TILESIZE + 15
    pygame.draw.rect(screen, (20, 20, 20), pygame.Rect(COLS * TILESIZE, 0, 350, WIN_HEIGHT))

    title = font.render(f"Map {map_num}: {map_name}", True, (255, 255, 0))
    screen.blit(title, (px, 10))

    sel = font.render(f"Selected: [{name}]", True, (0, 255, 100))
    screen.blit(sel, (px, 40))

    controls = [
        "",
        "--- Tiles ---",
        "0: Erase",
        "1: Horizontal road",
        "2: Vertical road",
        "3: 1x1 BL corner",
        "4: 1x1 BR corner",
        "5: 1x1 TL corner",
        "6: 1x1 TR corner",
        "7: Start/finish",
        "",
        "--- Wide Connectors ---",
        "D: BL-TR \\ connector",
        "F: BR-TL / connector",
        "G: TL-BR \\ connector",
        "H: TR-BL / connector",
        "",
        "--- Wide 2x2 ---",
        "Q: Wide TL corner",
        "W: Wide TR corner",
        "A: Wide BL corner",
        "S: Wide BR corner",
        "",
        "--- Controls ---",
        "Left-click: Place tile",
        "Right-click: Erase tile",
        "Arrows: Switch map",
        "Ctrl+S: Save maps.py",
        "ESC: Quit",
    ]
    for i, line in enumerate(controls):
        color = (180, 180, 180) if not line.startswith("---") else (100, 100, 255)
        surf = font.render(line, True, color)
        screen.blit(surf, (px, 70 + i * 24))

    # Highlight hovered cell
    mx, my = pygame.mouse.get_pos()
    hc, hr = mx // TILESIZE, my // TILESIZE
    if 0 <= hc < COLS and 0 <= hr < ROWS:
        rect = pygame.Rect(hc * TILESIZE, hr * TILESIZE, TILESIZE, TILESIZE)
        if selected_tile in WIDE_CORNERS and hc + 1 < COLS and hr + 1 < ROWS:
            rect = pygame.Rect(hc * TILESIZE, hr * TILESIZE, TILESIZE * 2, TILESIZE * 2)
        pygame.draw.rect(screen, (255, 255, 0), rect, 2)


def place_tile(grid, col, row, tile_id):
    """Place a tile. For 2x2 corners, places all 4 sub-tiles."""
    if tile_id in WIDE_CORNERS:
        if col + 1 >= COLS or row + 1 >= ROWS:
            return  # doesn't fit
        base = tile_id
        for i, (dc, dr) in enumerate(WIDE_CORNERS[base][1]):
            grid[row + dr][col + dc] = base + i
    else:
        grid[row][col] = tile_id


def erase_tile(grid, col, row):
    """Erase a tile. If it's part of a 2x2 corner, erase all 4 sub-tiles."""
    tid = grid[row][col]
    if tid in SUBTILE_TO_BASE:
        base, dc, dr = SUBTILE_TO_BASE[tid]
        origin_c = col - dc
        origin_r = row - dr
        for i, (odc, odr) in enumerate(WIDE_CORNERS[base][1]):
            r, c = origin_r + odr, origin_c + odc
            if 0 <= r < ROWS and 0 <= c < COLS:
                grid[r][c] = 0
    else:
        grid[row][col] = 0


def save_maps(all_maps):
    """Write all maps back to maps.py."""
    lines = ["MAPS = {\n"]
    for map_num in sorted(all_maps.keys()):
        m = all_maps[map_num]
        lines.append(f'    {map_num}: {{\n')
        lines.append(f'        "name": "{m["name"]}",\n')
        lines.append(f'        "grid": [\n')
        for row in m["grid"]:
            lines.append(f'            {row},\n')
        lines.append(f'        ],\n')
        lines.append(f'        "grass_color": {repr(m["grass_color"])},\n')
        lines.append(f'        "start_pos": {m["start_pos"]},\n')
        lines.append(f'        "start_rotation": {m["start_rotation"]},\n')
        lines.append(f'        "tileset": "{m["tileset"]}",\n')
        lines.append(f'    }},\n')
    lines.append("}\n")

    with open("maps.py", "w") as f:
        f.writelines(lines)
    print("Saved maps.py!")


def main():
    pygame.init()
    PANEL_W = 350
    screen = pygame.display.set_mode((WIN_WIDTH + PANEL_W, WIN_HEIGHT))
    pygame.display.set_caption("RacerAI Map Editor")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("Comic Sans MS", 22)

    # Deep copy all maps so we can edit them
    all_maps = {}
    for k, v in MAPS.items():
        all_maps[k] = {
            "name": v["name"],
            "grid": grid_deep_copy(v["grid"]),
            "grass_color": v["grass_color"],
            "start_pos": v["start_pos"],
            "start_rotation": v["start_rotation"],
            "tileset": v["tileset"],
        }

    map_keys = sorted(all_maps.keys())
    current_idx = 0
    selected_tile = 1  # default: horizontal road

    running = True
    while running:
        clock.tick(FPS)
        m = all_maps[map_keys[current_idx]]

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_RIGHT:
                    current_idx = (current_idx + 1) % len(map_keys)
                elif event.key == pygame.K_LEFT:
                    current_idx = (current_idx - 1) % len(map_keys)
                elif event.key == pygame.K_1:
                    selected_tile = 1
                elif event.key == pygame.K_2:
                    selected_tile = 2
                elif event.key == pygame.K_3:
                    selected_tile = 3
                elif event.key == pygame.K_4:
                    selected_tile = 4
                elif event.key == pygame.K_5:
                    selected_tile = 5
                elif event.key == pygame.K_6:
                    selected_tile = 6
                elif event.key == pygame.K_7:
                    selected_tile = 7
                elif event.key == pygame.K_d:
                    selected_tile = 13  # BL-TR \ connector
                elif event.key == pygame.K_f:
                    selected_tile = 14  # BR-TL / connector
                elif event.key == pygame.K_g:
                    selected_tile = 9   # TL-BR \ connector
                elif event.key == pygame.K_h:
                    selected_tile = 10  # TR-BL / connector
                elif event.key == pygame.K_q:
                    selected_tile = 16  # Wide TL
                elif event.key == pygame.K_w:
                    selected_tile = 20  # Wide TR
                elif event.key == pygame.K_a:
                    selected_tile = 24  # Wide BL
                elif event.key == pygame.K_s and pygame.key.get_mods() & pygame.KMOD_CTRL:
                    save_maps(all_maps)
                elif event.key == pygame.K_s:
                    selected_tile = 28  # Wide BR
                elif event.key == pygame.K_0:
                    selected_tile = 0

            elif event.type == pygame.MOUSEBUTTONDOWN:
                mx, my = event.pos
                col, row = mx // TILESIZE, my // TILESIZE
                if 0 <= col < COLS and 0 <= row < ROWS:
                    if event.button == 1:  # left click: place
                        place_tile(m["grid"], col, row, selected_tile)
                    elif event.button == 3:  # right click: erase
                        erase_tile(m["grid"], col, row)

        render_map(screen, m["grid"], m["tileset"], font, selected_tile,
                   map_keys[current_idx], m["name"])
        pygame.display.update()

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
