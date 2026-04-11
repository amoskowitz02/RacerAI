"""Tests for generate_wide_corners.py — L-shaped road with rounded corners."""

from PIL import Image


def test_road_exits_perpendicular_at_right_edge():
    """Road at right edge should be a straight vertical band matching straight tiles.
    The road should come out perpendicular and then arc."""
    from generate_wide_corners import draw_tl_corner, find_road_band

    img = Image.open("tilesets/classic.png")
    road_top, road_bot = find_road_band(img, (200, 50, 50))

    bg = (34, 139, 34)
    road = (50, 50, 50)
    boundary = (200, 50, 50)
    dash = (255, 255, 255)

    result = draw_tl_corner(bg, road, boundary, dash, road_top, road_bot)

    # At right edge, road band should span road_top..road_bot
    mid = (road_top + road_bot) // 2
    assert result.getpixel((255, road_top)) != bg, "Road should start at road_top"
    assert result.getpixel((255, road_bot)) != bg, "Road should end at road_bot"
    assert result.getpixel((255, mid)) != bg, "Mid-road should be filled"

    # Road should be perpendicular: same band 5px inward
    assert result.getpixel((250, road_top)) != bg
    assert result.getpixel((250, mid)) != bg


def test_road_exits_perpendicular_at_bottom_edge():
    """Road at bottom edge should be a straight horizontal band (by symmetry)."""
    from generate_wide_corners import draw_tl_corner, find_road_band

    img = Image.open("tilesets/classic.png")
    road_top, road_bot = find_road_band(img, (200, 50, 50))

    bg = (34, 139, 34)
    road = (50, 50, 50)
    boundary = (200, 50, 50)
    dash = (255, 255, 255)

    result = draw_tl_corner(bg, road, boundary, dash, road_top, road_bot)

    # Bottom edge: road band at x=road_top..road_bot
    mid = (road_top + road_bot) // 2
    assert result.getpixel((road_top, 255)) != bg
    assert result.getpixel((road_bot, 255)) != bg
    assert result.getpixel((mid, 255)) != bg

    # Should be perpendicular: same band 5px inward
    assert result.getpixel((road_top, 250)) != bg
    assert result.getpixel((mid, 250)) != bg


def test_grass_island_and_road_widens_at_apex():
    """Top-left should be grass, and road should widen through the arc."""
    from generate_wide_corners import draw_tl_corner, find_road_band

    img = Image.open("tilesets/classic.png")
    road_top, road_bot = find_road_band(img, (200, 50, 50))

    bg = (34, 139, 34)
    road = (50, 50, 50)
    boundary = (200, 50, 50)
    dash = (255, 255, 255)

    result = draw_tl_corner(bg, road, boundary, dash, road_top, road_bot)

    # Top-left corner should be background (grass island)
    assert result.getpixel((5, 5)) == bg

    # Road should widen at the 45-degree apex
    road_pixels_diagonal = sum(
        1 for d in range(256) if result.getpixel((d, d)) != bg
    )
    road_width_edge = road_bot - road_top + 1
    assert road_pixels_diagonal > road_width_edge


def test_outside_boundary_is_curved_arc():
    """The outside boundary should follow a curved arc, not a sharp L-corner.
    At the 45-degree point, the outside boundary should be further from the
    bottom-right corner than at the edges, creating a sweeping curve."""
    from generate_wide_corners import draw_tl_corner, find_road_band
    import math

    img = Image.open("tilesets/classic.png")
    road_top, road_bot = find_road_band(img, (200, 50, 50))

    bg = (34, 139, 34)
    road = (50, 50, 50)
    boundary = (200, 50, 50)
    dash = (255, 255, 255)

    result = draw_tl_corner(bg, road, boundary, dash, road_top, road_bot)

    # At 45 degrees, scan along the diagonal from bottom-right toward top-left
    # to find where road starts. It should start much further in than road_bot.
    first_non_bg_on_diagonal = None
    for d in range(255, -1, -1):
        if result.getpixel((d, d)) != bg:
            first_non_bg_on_diagonal = d
            break

    # On a straight L, the outermost road on the diagonal would be at road_bot (103).
    # With the arc, it should extend past road_bot on the diagonal.
    assert first_non_bg_on_diagonal is not None
    assert first_non_bg_on_diagonal > road_bot + 10, \
        f"Outside boundary at 45deg ({first_non_bg_on_diagonal}) should extend well past road_bot ({road_bot})"


def test_inside_corner_is_rounded():
    """The inside corner should be rounded, not a sharp L. At the 45-degree
    point near the inside, the boundary should curve smoothly."""
    from generate_wide_corners import draw_tl_corner, find_road_band
    import math

    img = Image.open("tilesets/classic.png")
    road_top, road_bot = find_road_band(img, (200, 50, 50))

    bg = (34, 139, 34)
    road = (50, 50, 50)
    boundary = (200, 50, 50)
    dash = (255, 255, 255)

    result = draw_tl_corner(bg, road, boundary, dash, road_top, road_bot)

    # With a sharp L, the inside boundary at 45deg would be at (road_top, road_top).
    # With rounding, the boundary should be pushed outward along the diagonal.
    # Check that pixel at (road_top, road_top) is background (inside the grass island)
    assert result.getpixel((road_top, road_top)) == bg, \
        "Inside corner should be rounded — (road_top, road_top) should be grass"


def test_process_tileset_generates_tiles_and_clears_diagonals(tmp_path):
    """process_tileset should generate wide corners and clear diagonal tiles."""
    import shutil
    from generate_wide_corners import process_tileset

    dst = str(tmp_path / "classic.png")
    shutil.copy("tilesets/classic.png", dst)
    process_tileset(dst, (200, 50, 50))

    img = Image.open(dst)
    bg = (34, 139, 34)
    road = (50, 50, 50)
    boundary = (200, 50, 50)

    # Diagonal tile 9 (col=1, row=1) center should be bg
    assert img.getpixel((192, 192)) == bg

    # Wide tile 17 (col=1, row=2) right edge mid-road should be road or boundary
    # Tile 17 origin: (128, 256). Right edge x=255, mid-road y=256+63=319
    px = img.getpixel((255, 319))
    assert px == road or px == boundary, f"Expected road/boundary at tile 17 right edge, got {px}"


def test_process_tileset_uses_new_geometry(tmp_path):
    """process_tileset should produce tiles with perpendicular road exits
    and widening at the apex (new L-shaped geometry, not old thin arcs)."""
    import shutil
    from generate_wide_corners import process_tileset

    dst = str(tmp_path / "classic.png")
    shutil.copy("tilesets/classic.png", dst)
    process_tileset(dst, (200, 50, 50))

    img = Image.open(dst)
    road = (50, 50, 50)
    boundary = (200, 50, 50)

    # Tile 17 (col=1, row=2): right edge should have road at mid-road
    bg = (34, 139, 34)
    mid_y = 256 + 63
    assert img.getpixel((255, mid_y)) != bg

    # Check road exits perpendicular: 5px inward from right edge
    assert img.getpixel((250, mid_y)) != bg


def test_process_tileset_road_widens_at_diagonal(tmp_path):
    """After processing, the wide corner should have road wider at 45deg than edges.
    This distinguishes the new L-shaped geometry from the old thin-arc approach."""
    import shutil
    from generate_wide_corners import process_tileset

    dst = str(tmp_path / "classic.png")
    shutil.copy("tilesets/classic.png", dst)
    process_tileset(dst, (200, 50, 50))

    img = Image.open(dst)
    bg = (34, 139, 34)

    # Tiles 16-19 are in a row in the spritesheet, not a 2x2 block.
    # Reconstruct the 2x2 canvas from the 4 tiles to measure diagonal.
    from generate_wide_corners import TILE_SIZE
    corner = Image.new('RGB', (256, 256), bg)
    for i, tid in enumerate(range(16, 20)):
        col = tid % 8
        row = tid // 8
        tile = img.crop((col * 128, row * 128, (col + 1) * 128, (row + 1) * 128))
        tx = (i % 2) * 128
        ty = (i // 2) * 128
        corner.paste(tile, (tx, ty))

    # Road width at right edge of reconstructed 2x2 canvas
    edge_road = sum(1 for y in range(256) if corner.getpixel((255, y)) != bg)

    # Road width on diagonal
    diag_road = sum(1 for d in range(256) if corner.getpixel((d, d)) != bg)

    assert diag_road > edge_road, \
        f"Diagonal road width ({diag_road}) should exceed edge width ({edge_road})"
