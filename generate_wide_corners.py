"""
generate_wide_corners.py — One-time script to bake 2x2 wide corner tiles
into each of the 10 tileset PNGs (1024x1024, 8x8 grid of 128px tiles).
"""

from PIL import Image

TILE_SIZE = 128
CANVAS = TILE_SIZE * 2  # 256


def tile_pos(tile_id):
    """Return (col, row) grid position for a tile ID in an 8-column grid."""
    return (tile_id % 8, tile_id // 8)


def tile_pixel_origin(tile_id):
    """Return top-left (x, y) pixel coords of a tile in the 1024x1024 sheet."""
    col, row = tile_pos(tile_id)
    return (col * TILE_SIZE, row * TILE_SIZE)


def sample_colors(img, boundary_color):
    """Sample background, road, and dash colors from a tileset image."""
    bg = img.getpixel((0 * TILE_SIZE + 64, 0 * TILE_SIZE + 64))
    road = img.getpixel((1 * TILE_SIZE + 64, 50))
    dash = img.getpixel((1 * TILE_SIZE + 8, 64))
    return bg, road, dash, boundary_color


def _arc_center(orientation):
    """Return (cx, cy, start_deg, end_deg) for an orientation.
    Centers are at corner pixels of the canvas (0 or 255) so the distance
    to the opposite edge is always 255, keeping road bands symmetric."""
    e = CANVAS - 1  # 255
    if orientation == "tl":
        return 0, 0, 0, 90
    elif orientation == "tr":
        return e, 0, 90, 180
    elif orientation == "bl":
        return 0, e, 270, 360
    elif orientation == "br":
        return e, e, 180, 270
    raise ValueError(f"Unknown orientation: {orientation}")


def _fill_annular_sector(canvas, cx, cy, start_deg, end_deg, r_inner, r_outer, color):
    """Fill pixels between r_inner and r_outer within the angle range."""
    import math
    for py in range(max(0, cy - r_outer - 1), min(CANVAS, cy + r_outer + 2)):
        for px in range(max(0, cx - r_outer - 1), min(CANVAS, cx + r_outer + 2)):
            dx = px - cx
            dy = py - cy
            dist = math.sqrt(dx * dx + dy * dy)
            if r_inner <= dist <= r_outer:
                angle = math.degrees(math.atan2(dy, dx))
                if angle < 0:
                    angle += 360
                if start_deg <= angle <= end_deg:
                    canvas.putpixel((px, py), color)


def draw_wide_corner(bg_color, road_color, dash_color, boundary_color, orientation):
    """Draw a 2x2 wide corner on a 256x256 canvas and return it as an Image."""
    import math
    canvas = Image.new("RGB", (CANVAS, CANVAS), bg_color)
    cx, cy, start_deg, end_deg = _arc_center(orientation)
    # Radii chosen so arc intersects canvas edges at correct road band positions.
    # Road band must match straight tiles: y=24..103 within 128px.
    # For 'tl' (center 0,0): at right edge x=255, road spans canvas y=24..103.
    # At bottom edge y=255, road spans canvas x=24..103 (by symmetry).
    # Boundary is 8px: inner boundary y=24..31, outer boundary y=96..103.
    e = CANVAS - 1  # 255
    r_outer = math.sqrt(e**2 + 103**2)      # outer edge of outer boundary
    r_ob_inner = math.sqrt(e**2 + 96**2)    # inner edge of outer boundary
    r_ib_outer = math.sqrt(e**2 + 31**2)    # outer edge of inner boundary
    r_inner = math.sqrt(e**2 + 24**2)       # inner edge of inner boundary
    # Road fill between boundaries
    _fill_annular_sector(canvas, cx, cy, start_deg, end_deg, r_ib_outer, r_ob_inner, road_color)
    # Outer boundary
    _fill_annular_sector(canvas, cx, cy, start_deg, end_deg, r_ob_inner, r_outer, boundary_color)
    # Inner boundary
    _fill_annular_sector(canvas, cx, cy, start_deg, end_deg, r_inner, r_ib_outer, boundary_color)
    # Center-line dashes
    center_r = (r_inner + r_outer) / 2
    _draw_dashes(canvas, cx, cy, start_deg, end_deg, center_r, dash_color)
    return canvas


def _draw_dashes(canvas, cx, cy, start_deg, end_deg, radius, color):
    """Draw dashed arc at given radius. Dash pattern: 17px on, 15px gap, 2px thick."""
    import math
    arc_length = radius * math.radians(end_deg - start_deg)
    dash_on = 17
    dash_gap = 15
    dash_thick = 2
    num_steps = int(arc_length * 2)
    pos = 0.0
    drawing = True
    remaining = dash_on
    step_len = arc_length / num_steps if num_steps > 0 else 1
    for step in range(num_steps + 1):
        if drawing:
            frac = step / num_steps if num_steps > 0 else 0
            angle_rad = math.radians(start_deg + frac * (end_deg - start_deg))
            ax = cx + radius * math.cos(angle_rad)
            ay = cy + radius * math.sin(angle_rad)
            for dy in range(-dash_thick // 2, dash_thick // 2 + 1):
                for dx in range(-dash_thick // 2, dash_thick // 2 + 1):
                    px = int(round(ax + dx))
                    py = int(round(ay + dy))
                    if 0 <= px < CANVAS and 0 <= py < CANVAS:
                        canvas.putpixel((px, py), color)
        remaining -= step_len
        if remaining <= 0:
            drawing = not drawing
            remaining = dash_gap if not drawing else dash_on


def split_into_tiles(canvas_img):
    """Split a 256x256 image into four 128x128 tiles (tl, tr, bl, br)."""
    tl = canvas_img.crop((0, 0, TILE_SIZE, TILE_SIZE))
    tr = canvas_img.crop((TILE_SIZE, 0, CANVAS, TILE_SIZE))
    bl = canvas_img.crop((0, TILE_SIZE, TILE_SIZE, CANVAS))
    br = canvas_img.crop((TILE_SIZE, TILE_SIZE, CANVAS, CANVAS))
    return tl, tr, bl, br


def paste_tile(sheet, tile_img, tile_id):
    """Paste a 128x128 tile image into the sheet at the given tile ID position."""
    x, y = tile_pixel_origin(tile_id)
    sheet.paste(tile_img, (x, y))


def process_tileset(path, boundary_color):
    """Process a single tileset PNG: clear diagonals and generate wide corners."""
    img = Image.open(path)
    bg, road, dash, boundary = sample_colors(img, boundary_color)

    # Clear diagonal tiles 9, 10, 11
    bg_tile = Image.new("RGB", (TILE_SIZE, TILE_SIZE), bg)
    for tid in [9, 10, 11]:
        paste_tile(img, bg_tile, tid)

    # Generate wide corners and paste sub-tiles
    # (orientation, first_tile_id)
    corners = [("tl", 16), ("tr", 20), ("bl", 24), ("br", 28)]
    for orientation, base_id in corners:
        canvas = draw_wide_corner(bg, road, dash, boundary, orientation)
        tl, tr, bl, br = split_into_tiles(canvas)
        paste_tile(img, tl, base_id)
        paste_tile(img, tr, base_id + 1)
        paste_tile(img, bl, base_id + 2)
        paste_tile(img, br, base_id + 3)

    img.save(path)


TILESET_BOUNDARY_COLORS = {
    "tilesets/classic.png": (200, 50, 50),
    "tilesets/desert.png": (210, 120, 50),
    "tilesets/night.png": (230, 200, 0),
    "tilesets/snow.png": (70, 130, 200),
    "tilesets/sunset.png": (220, 80, 30),
    "tilesets/neon.png": (0, 255, 200),
    "tilesets/forest.png": (139, 90, 43),
    "tilesets/urban.png": (255, 255, 0),
    "tilesets/tropical.png": (255, 100, 80),
    "tilesets/volcanic.png": (255, 80, 0),
}


def main():
    """Process all 10 tilesets."""
    for path, boundary_color in sorted(TILESET_BOUNDARY_COLORS.items()):
        process_tileset(path, boundary_color)


if __name__ == "__main__":
    main()
