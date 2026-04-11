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
BOUNDARY_W = 8
CENTER_R = (INNER_R + OUTER_R) // 2  # 64 — midpoint of road band
SHEET_SIZE = 1024
GRID_COLS = SHEET_SIZE // TILE_SIZE  # 8

# Curve centers: corner OPPOSITE the curve interior
CURVE_CENTERS = {
    3: (TILE_SIZE, 0),      # T+R: center at top-right corner
    4: (0, 0),              # T+L: center at top-left corner
    5: (TILE_SIZE, TILE_SIZE),  # B+R: center at bottom-right corner
    6: (0, TILE_SIZE),      # B+L: center at bottom-left corner
}

# Angle ranges for curve dashes — each curve's arc sweeps through a different quadrant
# relative to its center point, staying inside the tile
CURVE_ANGLE_RANGES = {
    3: (math.pi / 2, math.pi),          # T+R: bottom-left quadrant from center
    4: (0, math.pi / 2),                # T+L: bottom-right quadrant from center
    5: (math.pi, 3 * math.pi / 2),      # B+R: top-left quadrant from center
    6: (3 * math.pi / 2, 2 * math.pi),  # B+L: top-right quadrant from center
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
    "snow": {
        "road": (180, 190, 200),
        "grass": (230, 240, 250),
        "boundary": (70, 130, 200),
        "lane_line": (255, 255, 255),
        "output": "tilesets/snow.png",
    },
    "sunset": {
        "road": (80, 50, 50),
        "grass": (180, 120, 60),
        "boundary": (220, 80, 30),
        "lane_line": (255, 200, 100),
        "output": "tilesets/sunset.png",
    },
    "neon": {
        "road": (20, 20, 30),
        "grass": (10, 10, 55),
        "boundary": (0, 255, 200),
        "lane_line": (255, 0, 255),
        "output": "tilesets/neon.png",
    },
    "forest": {
        "road": (100, 80, 60),
        "grass": (30, 80, 30),
        "boundary": (139, 90, 43),
        "lane_line": (200, 180, 140),
        "output": "tilesets/forest.png",
    },
    "urban": {
        "road": (60, 60, 65),
        "grass": (140, 145, 140),
        "boundary": (255, 255, 0),
        "lane_line": (255, 255, 255),
        "output": "tilesets/urban.png",
    },
    "tropical": {
        "road": (180, 160, 130),
        "grass": (0, 160, 100),
        "boundary": (255, 100, 80),
        "lane_line": (255, 240, 200),
        "output": "tilesets/tropical.png",
    },
    "volcanic": {
        "road": (50, 40, 40),
        "grass": (30, 20, 15),
        "boundary": (255, 80, 0),
        "lane_line": (255, 140, 50),
        "output": "tilesets/volcanic.png",
    },
}


def draw_curve_dashes(tile, cx, cy, tile_id, theme):
    """Draw dashed center line along the curve's quarter-circle arc."""
    start_angle, end_angle = CURVE_ANGLE_RANGES[tile_id]
    num_points = 60
    arc_points = []
    for i in range(num_points + 1):
        angle = start_angle + (end_angle - start_angle) * i / num_points
        px = cx + CENTER_R * math.cos(angle)
        py = cy + CENTER_R * math.sin(angle)
        if -1 <= px <= TILE_SIZE and -1 <= py <= TILE_SIZE:
            clamped = (max(0, min(int(px), TILE_SIZE - 1)),
                       max(0, min(int(py), TILE_SIZE - 1)))
            arc_points.append(clamped)

    # Start with half-gap (5 samples ≈ 8px) to match centered straight dash pattern,
    # then alternate 10-sample dashes (~16px) and 10-sample gaps (~16px)
    dash_segs = 10
    gap_segs = 10
    half_gap = 5
    i = half_gap  # skip initial half-gap
    drawing = True
    while i < len(arc_points) - half_gap:
        if drawing:
            end = min(i + dash_segs, len(arc_points) - half_gap)
            for j in range(i, end):
                if j + 1 < len(arc_points):
                    pygame.draw.line(tile, theme["lane_line"],
                                     arc_points[j], arc_points[j + 1], 2)
            i = end
        else:
            i += gap_segs
        drawing = not drawing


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

    # Dashed center lane line — offset by 8 so both edges have equal 8px gaps
    center_y = TILE_SIZE // 2
    for x in range(8, TILE_SIZE - 8, 32):
        pygame.draw.line(tile, theme["lane_line"], (x, center_y), (x + 16, center_y), 2)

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

    # Dashed center lane line — offset by 8 so both edges have equal 8px gaps
    center_x = TILE_SIZE // 2
    for y in range(8, TILE_SIZE - 8, 32):
        pygame.draw.line(tile, theme["lane_line"], (center_x, y), (center_x, y + 16), 2)

    # Add grass texture to grass areas
    add_grass_texture(tile, theme["grass"])
    return tile


def make_curve(tile_id, theme):
    """Create a curve tile. Center at corner opposite the curve interior."""
    tile = pygame.Surface((TILE_SIZE, TILE_SIZE))
    tile.fill(theme["grass"])
    cx, cy = CURVE_CENTERS[tile_id]

    # Layered filled circles create exact-width boundary rings:
    # Outer boundary ring: OUTER_R-BOUNDARY_W to OUTER_R (99 to 104)
    # Inner boundary ring: INNER_R to INNER_R+BOUNDARY_W (24 to 29)
    # These match straight tile boundaries exactly.
    pygame.draw.circle(tile, theme["boundary"], (cx, cy), OUTER_R)
    pygame.draw.circle(tile, theme["road"], (cx, cy), OUTER_R - BOUNDARY_W)
    pygame.draw.circle(tile, theme["boundary"], (cx, cy), INNER_R + BOUNDARY_W)
    pygame.draw.circle(tile, theme["grass"], (cx, cy), INNER_R)

    draw_curve_dashes(tile, cx, cy, tile_id, theme)
    add_grass_texture(tile, theme["grass"])
    return tile


def make_h_start(theme):
    """Horizontal road with checkerboard start/finish pattern (tile 7)."""
    tile = make_h_straight(theme)
    checker_size = 8
    start_x = (TILE_SIZE - 32) // 2
    for row in range(ROAD_WIDTH // checker_size):
        for col in range(32 // checker_size):
            color = (255, 255, 255) if (row + col) % 2 == 0 else (0, 0, 0)
            rect = pygame.Rect(
                start_x + col * checker_size,
                ROAD_OFFSET + row * checker_size,
                checker_size, checker_size
            )
            pygame.draw.rect(tile, color, rect)
    # Re-draw boundary strips over checkerboard
    pygame.draw.rect(tile, theme["boundary"], (0, ROAD_OFFSET, TILE_SIZE, BOUNDARY_W))
    pygame.draw.rect(tile, theme["boundary"], (0, ROAD_OFFSET + ROAD_WIDTH - BOUNDARY_W, TILE_SIZE, BOUNDARY_W))
    return tile

def make_v_start(theme):
    """Vertical road with checkerboard start/finish pattern (tile 8)."""
    tile = make_v_straight(theme)
    checker_size = 8
    start_y = (TILE_SIZE - 32) // 2
    for row in range(32 // checker_size):
        for col in range(ROAD_WIDTH // checker_size):
            color = (255, 255, 255) if (row + col) % 2 == 0 else (0, 0, 0)
            rect = pygame.Rect(
                ROAD_OFFSET + col * checker_size,
                start_y + row * checker_size,
                checker_size, checker_size
            )
            pygame.draw.rect(tile, color, rect)
    # Re-draw boundary strips over checkerboard
    pygame.draw.rect(tile, theme["boundary"], (ROAD_OFFSET, 0, BOUNDARY_W, TILE_SIZE))
    pygame.draw.rect(tile, theme["boundary"], (ROAD_OFFSET + ROAD_WIDTH - BOUNDARY_W, 0, BOUNDARY_W, TILE_SIZE))
    return tile


DIAGONAL_POLYS = {
    9:  [(OUTER_R, TILE_SIZE), (0, INNER_R), (0, OUTER_R), (INNER_R, TILE_SIZE)],       # Bottom+Left
    10: [(INNER_R, TILE_SIZE), (TILE_SIZE, INNER_R), (TILE_SIZE, OUTER_R), (OUTER_R, TILE_SIZE)],  # Bottom+Right
    11: [(0, INNER_R), (OUTER_R, 0), (INNER_R, 0), (0, OUTER_R)],                       # Top+Left
    12: [(INNER_R, 0), (TILE_SIZE, OUTER_R), (TILE_SIZE, INNER_R), (OUTER_R, 0)],       # Top+Right
}

def make_diagonal(tile_id, theme):
    """Create a diagonal road tile — straight 45° band connecting two adjacent edges."""
    tile = pygame.Surface((TILE_SIZE, TILE_SIZE))
    tile.fill(theme["grass"])

    poly = DIAGONAL_POLYS[tile_id]
    pygame.draw.polygon(tile, theme["road"], poly)

    # Boundary lines on both road edges
    pygame.draw.line(tile, theme["boundary"], poly[0], poly[1], BOUNDARY_W)
    pygame.draw.line(tile, theme["boundary"], poly[2], poly[3], BOUNDARY_W)

    # Dashed center line
    mid_start = ((poly[0][0] + poly[3][0]) // 2, (poly[0][1] + poly[3][1]) // 2)
    mid_end = ((poly[1][0] + poly[2][0]) // 2, (poly[1][1] + poly[2][1]) // 2)
    draw_diagonal_dashes(tile, mid_start, mid_end, theme)

    add_grass_texture(tile, theme["grass"])
    return tile

def draw_diagonal_dashes(tile, start, end, theme):
    """Draw dashed center line along a diagonal."""
    dx = end[0] - start[0]
    dy = end[1] - start[1]
    length = math.hypot(dx, dy)
    if length == 0:
        return
    ux, uy = dx / length, dy / length
    pos = 0.0
    drawing = True
    while pos < length:
        if drawing:
            x1 = int(start[0] + ux * pos)
            y1 = int(start[1] + uy * pos)
            end_pos = min(pos + 16, length)
            x2 = int(start[0] + ux * end_pos)
            y2 = int(start[1] + uy * end_pos)
            pygame.draw.line(tile, theme["lane_line"], (x1, y1), (x2, y2), 2)
            pos = end_pos
        else:
            pos += 16
        drawing = not drawing


def generate_tileset(theme):
    """Generate a full 1024x1024 tileset sheet for a given theme."""
    sheet = pygame.Surface((SHEET_SIZE, SHEET_SIZE))
    sheet.fill(theme["grass"])

    tiles = {
        0: make_grass(theme),
        1: make_h_straight(theme),
        2: make_v_straight(theme),
        3: make_curve(3, theme),
        4: make_curve(4, theme),
        5: make_curve(5, theme),
        6: make_curve(6, theme),
        7: make_h_start(theme),
        8: make_v_start(theme),
        9: make_diagonal(9, theme),
        10: make_diagonal(10, theme),
        11: make_diagonal(11, theme),
        12: make_diagonal(12, theme),
    }

    for idx in range(64):
        col = idx % GRID_COLS
        row = idx // GRID_COLS
        tile = tiles.get(idx, make_grass(theme))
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
