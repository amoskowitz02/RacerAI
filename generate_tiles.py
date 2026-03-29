"""
Generates tileset PNGs for each map theme.
Run: python generate_tiles.py
"""
import pygame
import os
import random
import math

# Constants
TILE_SIZE = 128
ROAD_WIDTH = 80
ROAD_OFFSET = (TILE_SIZE - ROAD_WIDTH) // 2  # 24
OUTER_R = TILE_SIZE - ROAD_OFFSET  # 104
INNER_R = ROAD_OFFSET  # 24
BOUNDARY_W = 5
SHEET_SIZE = 1024
GRID_COLS = SHEET_SIZE // TILE_SIZE  # 8

# Curve centers: corner OPPOSITE the curve interior
CURVE_CENTERS = {
    3: (TILE_SIZE, 0),      # T+R: center at top-right corner
    4: (0, 0),              # T+L: center at top-left corner
    5: (TILE_SIZE, TILE_SIZE),  # B+R: center at bottom-right corner
    6: (0, TILE_SIZE),      # B+L: center at bottom-left corner
}

THEMES = {
    "classic": {
        "road": (50, 50, 50),
        "grass": (34, 139, 34),
        "boundary": (200, 50, 50),
        "lane_line": (255, 255, 255),
        "output": "tilesets/classic.png",
    },
    "desert": {
        "road": (90, 75, 60),
        "grass": (210, 180, 140),
        "boundary": (210, 120, 50),
        "lane_line": (255, 200, 150),
        "output": "tilesets/desert.png",
    },
    "night": {
        "road": (40, 40, 50),
        "grass": (15, 30, 15),
        "boundary": (230, 200, 0),
        "lane_line": (100, 100, 120),
        "output": "tilesets/night.png",
    },
}


def add_grass_texture(surface, grass_color):
    """Scatter ~300 random dots with slight shade variation on grass-colored pixels."""
    random.seed(42)
    w, h = surface.get_size()
    for _ in range(300):
        x = random.randint(0, w - 1)
        y = random.randint(0, h - 1)
        pix = tuple(surface.get_at((x, y))[:3])
        if pix == grass_color:
            variation = random.randint(-20, 20)
            r = max(0, min(255, grass_color[0] + variation))
            g = max(0, min(255, grass_color[1] + variation))
            b = max(0, min(255, grass_color[2] + variation))
            surface.set_at((x, y), (r, g, b))


def make_grass(theme):
    """Create a grass-only tile (tile index 0)."""
    tile = pygame.Surface((TILE_SIZE, TILE_SIZE))
    tile.fill(theme["grass"])
    add_grass_texture(tile, theme["grass"])
    return tile


def make_h_straight(theme):
    """Create a horizontal straight road tile (tile index 1). Road exits left and right."""
    tile = pygame.Surface((TILE_SIZE, TILE_SIZE))
    tile.fill(theme["grass"])

    # Draw road band (horizontal, from pixel 24 to 104 vertically)
    road_rect = pygame.Rect(0, ROAD_OFFSET, TILE_SIZE, ROAD_WIDTH)
    pygame.draw.rect(tile, theme["road"], road_rect)

    # Boundary strips on top and bottom edges of road
    top_boundary = pygame.Rect(0, ROAD_OFFSET, TILE_SIZE, BOUNDARY_W)
    bot_boundary = pygame.Rect(0, ROAD_OFFSET + ROAD_WIDTH - BOUNDARY_W, TILE_SIZE, BOUNDARY_W)
    pygame.draw.rect(tile, theme["boundary"], top_boundary)
    pygame.draw.rect(tile, theme["boundary"], bot_boundary)

    # Dashed center lane line
    center_y = TILE_SIZE // 2
    dash_len = 12
    gap_len = 8
    x = 0
    while x < TILE_SIZE:
        end_x = min(x + dash_len, TILE_SIZE)
        pygame.draw.line(tile, theme["lane_line"], (x, center_y), (end_x, center_y), 2)
        x += dash_len + gap_len

    # Add grass texture to grass areas
    add_grass_texture(tile, theme["grass"])
    return tile


def make_v_straight(theme):
    """Create a vertical straight road tile (tile index 2). Road exits top and bottom."""
    tile = pygame.Surface((TILE_SIZE, TILE_SIZE))
    tile.fill(theme["grass"])

    # Draw road band (vertical, from pixel 24 to 104 horizontally)
    road_rect = pygame.Rect(ROAD_OFFSET, 0, ROAD_WIDTH, TILE_SIZE)
    pygame.draw.rect(tile, theme["road"], road_rect)

    # Boundary strips on left and right edges of road
    left_boundary = pygame.Rect(ROAD_OFFSET, 0, BOUNDARY_W, TILE_SIZE)
    right_boundary = pygame.Rect(ROAD_OFFSET + ROAD_WIDTH - BOUNDARY_W, 0, BOUNDARY_W, TILE_SIZE)
    pygame.draw.rect(tile, theme["boundary"], left_boundary)
    pygame.draw.rect(tile, theme["boundary"], right_boundary)

    # Dashed center lane line
    center_x = TILE_SIZE // 2
    dash_len = 12
    gap_len = 8
    y = 0
    while y < TILE_SIZE:
        end_y = min(y + dash_len, TILE_SIZE)
        pygame.draw.line(tile, theme["lane_line"], (center_x, y), (center_x, end_y), 2)
        y += dash_len + gap_len

    # Add grass texture to grass areas
    add_grass_texture(tile, theme["grass"])
    return tile


def make_curve(tile_id, theme):
    """Create a curve tile. Center at corner opposite the curve interior."""
    tile = pygame.Surface((TILE_SIZE, TILE_SIZE))
    tile.fill(theme["grass"])

    cx, cy = CURVE_CENTERS[tile_id]

    # Draw filled circle with road color at outer radius
    # Since center is at a corner, only the quarter inside the tile is visible
    pygame.draw.circle(tile, theme["road"], (cx, cy), OUTER_R)

    # Draw filled circle with grass color at inner radius to hollow out center
    pygame.draw.circle(tile, theme["grass"], (cx, cy), INNER_R)

    # Draw boundary circle outlines at inner and outer radii
    pygame.draw.circle(tile, theme["boundary"], (cx, cy), OUTER_R, BOUNDARY_W)
    pygame.draw.circle(tile, theme["boundary"], (cx, cy), INNER_R, BOUNDARY_W)

    # Add grass texture to grass areas
    add_grass_texture(tile, theme["grass"])
    return tile


def generate_tileset(theme):
    """Generate a full 1024x1024 tileset sheet for a given theme."""
    sheet = pygame.Surface((SHEET_SIZE, SHEET_SIZE))
    sheet.fill(theme["grass"])

    # Build the 7 defined tiles
    tiles = {
        0: make_grass(theme),
        1: make_h_straight(theme),
        2: make_v_straight(theme),
        3: make_curve(3, theme),
        4: make_curve(4, theme),
        5: make_curve(5, theme),
        6: make_curve(6, theme),
    }

    # Fill all 64 slots (8x8 grid)
    for idx in range(64):
        col = idx % GRID_COLS
        row = idx // GRID_COLS
        if idx in tiles:
            tile = tiles[idx]
        else:
            # Unused slots get grass
            tile = make_grass(theme)
        sheet.blit(tile, (col * TILE_SIZE, row * TILE_SIZE))

    return sheet


def main():
    pygame.init()
    # We don't need a display window, just a surface for drawing
    pygame.display.set_mode((1, 1), pygame.NOFRAME)

    os.makedirs("tilesets", exist_ok=True)

    for name, theme in THEMES.items():
        print(f"Generating tileset: {name}...")
        sheet = generate_tileset(theme)
        output_path = theme["output"]
        pygame.image.save(sheet, output_path)
        print(f"  Saved: {output_path}")

    pygame.quit()
    print("Done! All tilesets generated.")


if __name__ == "__main__":
    main()
