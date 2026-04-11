"""
generate_wide_corners.py — One-time script to bake 2x2 wide corner tiles
into each of the 10 tileset PNGs (1024x1024, 8x8 grid of 128px tiles).
"""

from PIL import Image

TILE_SIZE = 128
CANVAS = TILE_SIZE * 2  # 256


def find_road_band(img, boundary_color):
    """Find road_top and road_bot by scanning tile 1's center column."""
    x = TILE_SIZE + TILE_SIZE // 2
    first_boundary = None
    last_boundary = None
    for y in range(TILE_SIZE):
        if img.getpixel((x, y))[:3] == boundary_color:
            if first_boundary is None:
                first_boundary = y
            last_boundary = y
    if first_boundary is None:
        return 14, 114
    return first_boundary, last_boundary


def draw_tl_corner(bg, road, boundary, dash, road_top, road_bot):
    """Draw top-left wide corner on 256x256 canvas."""
    import math
    canvas = Image.new('RGB', (CANVAS, CANVAS), bg)

    # Two concentric arcs centered at the OPPOSITE corner (CANVAS-1, CANVAS-1).
    # This puts the wide road band sweeping through the middle of the canvas.
    # Inner radius (outside-of-turn edge) passes through (CANVAS-1, road_bot)
    # Outer radius (inside-of-turn edge) passes through (CANVAS-1, road_top)
    edge = CANVAS - 1
    inner_r = edge - road_bot - 1  # outer arc grass edge (perfect per user)
    outer_r = edge - road_top      # inner arc grass edge (reverted +1)
    BW = 8  # boundary line width — pushed road-side edges deeper
    mid_r = (inner_r + outer_r) / 2.0

    for py in range(CANVAS):
        for px in range(CANVAS):
            dx = px - edge
            dy = py - edge
            dist = math.sqrt(dx * dx + dy * dy)
            if inner_r <= dist <= outer_r:
                if dist - inner_r < BW or outer_r - dist < BW:
                    canvas.putpixel((px, py), boundary)
                else:
                    canvas.putpixel((px, py), road)

    # Center-line dashes along mid_r
    DASH_ON = 17
    DASH_OFF = 15
    DASH_THICK = 2
    arc_len = mid_r * (math.pi / 2)
    n_steps = int(arc_len * 2)
    total_arc = mid_r * (math.pi / 2)
    cycle = DASH_ON + DASH_OFF
    # Fit dashes with a fixed 3px gap at each edge, adjust DASH_OFF to fill evenly
    pad = 8.0
    n_dashes = int((total_arc - 2 * pad + DASH_OFF) / cycle)
    # Recalculate gap size between dashes to distribute evenly
    total_dash = n_dashes * DASH_ON
    total_gaps = total_arc - 2 * pad - total_dash
    actual_gap = total_gaps / (n_dashes - 1) if n_dashes > 1 else 0
    dash_ranges = []
    for d in range(n_dashes):
        start = pad + d * (DASH_ON + actual_gap)
        end = start + DASH_ON
        dash_ranges.append((start, end))

    cum = 0.0
    prev = None
    for i in range(n_steps + 1):
        theta = (i / n_steps) * (math.pi / 2)
        cx = edge - mid_r * math.cos(theta)
        cy = edge - mid_r * math.sin(theta)
        if prev is not None:
            cum += math.sqrt((cx - prev[0]) ** 2 + (cy - prev[1]) ** 2)
        prev = (cx, cy)
        in_dash = any(s <= cum < e for s, e in dash_ranges)
        if in_dash:
            ix, iy = int(round(cx)), int(round(cy))
            for ddx in range(DASH_THICK):
                for ddy in range(DASH_THICK):
                    nx, ny = ix + ddx, iy + ddy
                    if 0 <= nx < CANVAS and 0 <= ny < CANVAS:
                        canvas.putpixel((nx, ny), dash)
    return canvas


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
    tl = draw_tl_corner(bg_color, road_color, boundary_color, dash_color, 24, 103)
    if orientation == "tl":
        return tl
    elif orientation == "tr":
        return tl.transpose(Image.FLIP_LEFT_RIGHT)
    elif orientation == "bl":
        return tl.transpose(Image.FLIP_TOP_BOTTOM)
    elif orientation == "br":
        return tl.rotate(180)
    raise ValueError(f"Unknown orientation: {orientation}")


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


def generate_diagonal_connectors(bg, road, dash, boundary):
    """Generate the two wide-corner diagonal connector tiles.

    Tile 13 (╲): connects BL corner (above-left) to TR corner (below-right)
    Tile 14 (╱): connects BR corner (above-right) to TL corner (below-left)

    Samples adjacent wide corner tiles to find exact road and boundary pixel
    positions on all four edges, then draws a straight-edged road polygon
    with boundary strips connecting top-left to bottom-right.
    """
    from PIL import ImageDraw

    bl_canvas = draw_wide_corner(bg, road, dash, boundary, "bl")
    tr_canvas = draw_wide_corner(bg, road, dash, boundary, "tr")

    _, bl_tr, bl_bl, _ = split_into_tiles(bl_canvas)
    _, tr_tr, tr_bl, _ = split_into_tiles(tr_canvas)

    # Sample road and boundary positions on each edge
    def find_range(tile, edge, color):
        hits = []
        for i in range(TILE_SIZE):
            if edge == 'right': px = tile.getpixel((127, i))[:3]
            elif edge == 'left': px = tile.getpixel((0, i))[:3]
            elif edge == 'bottom': px = tile.getpixel((i, 127))[:3]
            elif edge == 'top': px = tile.getpixel((i, 0))[:3]
            if px == color:
                hits.append(i)
        return (hits[0], hits[-1]) if hits else None

    T = TILE_SIZE - 1  # 127

    def build_connector(left_tile, left_edge, top_tile, top_edge,
                        right_tile, right_edge, bot_tile, bot_edge):
        lr = find_range(left_tile, left_edge, road)
        lb = find_range(left_tile, left_edge, boundary)
        tr2 = find_range(top_tile, top_edge, road)
        tb = find_range(top_tile, top_edge, boundary)
        rr = find_range(right_tile, right_edge, road)
        rb = find_range(right_tile, right_edge, boundary)
        br2 = find_range(bot_tile, bot_edge, road)
        bb = find_range(bot_tile, bot_edge, boundary)

        band = [(0, 0), (tb[1], 0), (T, rb[0]), (T, T), (bb[0], T), (0, lb[1])]
        road_p = [(0, 0), (tr2[1], 0), (T, rr[0]), (T, T), (br2[0], T), (0, lr[1])]

        tile = Image.new('RGB', (TILE_SIZE, TILE_SIZE), bg)
        d = ImageDraw.Draw(tile)
        d.polygon(band, fill=boundary)
        d.polygon(road_p, fill=road)
        return tile

    # Build tile 13 (D): BL→TR ╲ — the base wide connector
    tile_13 = build_connector(bl_bl, 'right', bl_tr, 'bottom',
                              tr_tr, 'left', tr_bl, 'top')

    # Add dashed center line to tile 13
    # Use the road polygon's edge direction for the correct angle
    import math
    left_road_13 = find_range(bl_bl, 'right', road)
    right_road_13 = find_range(tr_tr, 'left', road)
    top_road_13 = find_range(bl_tr, 'bottom', road)
    bot_road_13 = find_range(tr_bl, 'top', road)
    # Inner edge: (top_road[1], 0) → (T, right_road[0])
    # Outer edge: (0, left_road[1]) → (bot_road[0], T)
    # Center line = midpoint of inner and outer edges
    ax = (top_road_13[1] + 0) / 2.0
    ay = (0 + left_road_13[1]) / 2.0
    bx = (T + bot_road_13[0]) / 2.0
    by = (right_road_13[0] + T) / 2.0
    dx, dy = bx - ax, by - ay
    length = math.sqrt(dx * dx + dy * dy)
    ux, uy = dx / length, dy / length

    DASH_ON = 17
    DASH_OFF = 15
    DASH_THICK = 2
    pad = 3.0  # gap at each edge to match wide corner dash spacing

    pos = pad
    drawing = True
    while pos < length - pad:
        if drawing:
            end_pos = min(pos + DASH_ON, length - pad)
            steps = max(1, int(end_pos - pos))
            for s in range(steps + 1):
                t = pos + s * (end_pos - pos) / steps if steps > 0 else pos
                px_f = ax + ux * t
                py_f = ay + uy * t
                for ddx in range(DASH_THICK):
                    for ddy in range(DASH_THICK):
                        ix = int(round(px_f)) + ddx
                        iy = int(round(py_f)) + ddy
                        if 0 <= ix < TILE_SIZE and 0 <= iy < TILE_SIZE:
                            tile_13.putpixel((ix, iy), dash)
            pos = end_pos
        else:
            pos += DASH_OFF
        drawing = not drawing

    # Tile 14 (H): ╱ — flip D horizontally
    tile_14 = tile_13.transpose(Image.FLIP_LEFT_RIGHT)

    # Tile 9 (G): ╲ — transpose D (flip along top-left to bottom-right diagonal)
    tile_9 = tile_13.transpose(Image.TRANSPOSE)

    # Tile 10 (F): ╱ — flip G horizontally
    tile_10 = tile_9.transpose(Image.FLIP_LEFT_RIGHT)

    return tile_9, tile_10, tile_13, tile_14


def process_tileset(path, boundary_color):
    """Process a single tileset PNG: generate wide corners and diagonal connectors."""
    img = Image.open(path)
    bg, road, dash, boundary = sample_colors(img, boundary_color)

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

    # Generate diagonal connectors
    tile_9, tile_10, tile_13, tile_14 = generate_diagonal_connectors(bg, road, dash, boundary)
    paste_tile(img, tile_9, 9)
    paste_tile(img, tile_10, 10)
    paste_tile(img, tile_13, 13)
    paste_tile(img, tile_14, 14)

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
