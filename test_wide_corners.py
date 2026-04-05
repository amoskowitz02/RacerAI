"""Tests for generate_wide_corners.py"""

import math
import pytest
from PIL import Image


def test_tile_pos_returns_col_row():
    """tile_pos should return (col, row) for a given tile ID in an 8-col grid."""
    from generate_wide_corners import tile_pos

    assert tile_pos(0) == (0, 0)
    assert tile_pos(1) == (1, 0)
    assert tile_pos(7) == (7, 0)
    assert tile_pos(8) == (0, 1)
    assert tile_pos(16) == (0, 2)
    assert tile_pos(19) == (3, 2)
    assert tile_pos(31) == (7, 3)


def test_tile_pixel_origin():
    """tile_pixel_origin returns top-left pixel (x, y) for a tile in the sheet."""
    from generate_wide_corners import tile_pixel_origin

    assert tile_pixel_origin(0) == (0, 0)
    assert tile_pixel_origin(1) == (128, 0)
    assert tile_pixel_origin(8) == (0, 128)
    assert tile_pixel_origin(16) == (0, 256)
    assert tile_pixel_origin(31) == (896, 384)


def test_sample_colors_from_classic():
    """sample_colors extracts bg, road, dash colors from a tileset image."""
    from generate_wide_corners import sample_colors

    img = Image.open("tilesets/classic.png")
    bg, road, dash, boundary = sample_colors(img, (200, 50, 50))
    assert bg == (34, 139, 34)       # forest green background
    assert road == (50, 50, 50)      # dark gray road
    assert dash == (255, 255, 255)   # white dashes
    assert boundary == (200, 50, 50) # red boundary (passed through)


def test_draw_wide_corner_returns_256x256_image():
    """draw_wide_corner should return a 256x256 RGB image."""
    from generate_wide_corners import draw_wide_corner

    bg = (34, 139, 34)
    road = (50, 50, 50)
    dash = (255, 255, 255)
    boundary = (200, 50, 50)

    result = draw_wide_corner(bg, road, dash, boundary, "tl")
    assert isinstance(result, Image.Image)
    assert result.size == (256, 256)
    assert result.mode == "RGB"


def test_draw_wide_corner_tl_has_road_at_edges():
    """For 'tl' orientation (center at 0,0), road should appear at the right
    and bottom edges of the 256x256 canvas, matching straight tile positions.
    Road band at edge: y=24..103 (boundary 24..31, road 32..95, boundary 96..103).
    By symmetry, same applies to the bottom edge for x coordinates."""
    from generate_wide_corners import draw_wide_corner

    bg = (34, 139, 34)
    road = (50, 50, 50)
    dash = (255, 255, 255)
    boundary = (200, 50, 50)

    result = draw_wide_corner(bg, road, dash, boundary, "tl")

    # Right edge (x=255): inner boundary at y=28, road at y=64, outer boundary at y=99
    assert result.getpixel((255, 28)) == boundary
    assert result.getpixel((255, 64)) == road
    assert result.getpixel((255, 99)) == boundary
    # Background outside road
    assert result.getpixel((255, 15)) == bg
    assert result.getpixel((255, 110)) == bg

    # Bottom edge (y=255): same by symmetry
    assert result.getpixel((28, 255)) == boundary
    assert result.getpixel((64, 255)) == road
    assert result.getpixel((99, 255)) == boundary
    assert result.getpixel((15, 255)) == bg
    assert result.getpixel((110, 255)) == bg


def test_draw_wide_corner_tr_has_road_at_edges():
    """For 'tr' (center at 255,0), road at left edge (y=24..103) and
    bottom edge (x=152..231)."""
    from generate_wide_corners import draw_wide_corner

    bg = (34, 139, 34)
    road = (50, 50, 50)
    dash = (255, 255, 255)
    boundary = (200, 50, 50)

    result = draw_wide_corner(bg, road, dash, boundary, "tr")

    # Left edge (x=0): road band at y=24..103
    assert result.getpixel((0, 28)) == boundary
    assert result.getpixel((0, 64)) == road
    assert result.getpixel((0, 99)) == boundary
    assert result.getpixel((0, 15)) == bg
    assert result.getpixel((0, 110)) == bg

    # Bottom edge (y=255): road band at x=152..231
    assert result.getpixel((156, 255)) == boundary
    assert result.getpixel((192, 255)) == road
    assert result.getpixel((228, 255)) == boundary
    assert result.getpixel((140, 255)) == bg
    assert result.getpixel((240, 255)) == bg


def test_draw_wide_corner_bl_has_road_at_edges():
    """For 'bl' (center at 0,255), road at right edge (y=152..231) and
    top edge (x=24..103)."""
    from generate_wide_corners import draw_wide_corner

    bg = (34, 139, 34)
    road = (50, 50, 50)
    dash = (255, 255, 255)
    boundary = (200, 50, 50)

    result = draw_wide_corner(bg, road, dash, boundary, "bl")

    # Right edge (x=255): road band at y=152..231
    assert result.getpixel((255, 156)) == boundary
    assert result.getpixel((255, 192)) == road
    assert result.getpixel((255, 228)) == boundary
    assert result.getpixel((255, 140)) == bg
    assert result.getpixel((255, 240)) == bg

    # Top edge (y=0): road band at x=24..103
    assert result.getpixel((28, 0)) == boundary
    assert result.getpixel((64, 0)) == road
    assert result.getpixel((99, 0)) == boundary
    assert result.getpixel((15, 0)) == bg
    assert result.getpixel((110, 0)) == bg


def test_draw_wide_corner_br_has_road_at_edges():
    """For 'br' (center at 255,255), road at left edge (y=152..231) and
    top edge (x=152..231)."""
    from generate_wide_corners import draw_wide_corner

    bg = (34, 139, 34)
    road = (50, 50, 50)
    dash = (255, 255, 255)
    boundary = (200, 50, 50)

    result = draw_wide_corner(bg, road, dash, boundary, "br")

    # Left edge (x=0): road band at y=152..231
    assert result.getpixel((0, 156)) == boundary
    assert result.getpixel((0, 192)) == road
    assert result.getpixel((0, 228)) == boundary
    assert result.getpixel((0, 140)) == bg
    assert result.getpixel((0, 240)) == bg

    # Top edge (y=0): road band at x=152..231
    assert result.getpixel((156, 0)) == boundary
    assert result.getpixel((192, 0)) == road
    assert result.getpixel((228, 0)) == boundary
    assert result.getpixel((140, 0)) == bg
    assert result.getpixel((240, 0)) == bg


def test_draw_wide_corner_has_dash_pixels():
    """The center-line dashes should appear somewhere along the center radius."""
    from generate_wide_corners import draw_wide_corner

    bg = (34, 139, 34)
    road = (50, 50, 50)
    dash = (255, 255, 255)
    boundary = (200, 50, 50)

    result = draw_wide_corner(bg, road, dash, boundary, "tl")

    # Scan for dash-colored pixels in the road area
    dash_count = 0
    for y in range(256):
        for x in range(256):
            if result.getpixel((x, y)) == dash:
                dash_count += 1
    assert dash_count > 0, "Expected at least some dash-colored pixels"


def test_split_into_tiles():
    """split_into_tiles should divide a 256x256 image into four 128x128 tiles."""
    from generate_wide_corners import split_into_tiles

    # Create a 256x256 image with distinct quadrant colors
    img = Image.new("RGB", (256, 256))
    for y in range(256):
        for x in range(256):
            if x < 128 and y < 128:
                img.putpixel((x, y), (255, 0, 0))
            elif x >= 128 and y < 128:
                img.putpixel((x, y), (0, 255, 0))
            elif x < 128 and y >= 128:
                img.putpixel((x, y), (0, 0, 255))
            else:
                img.putpixel((x, y), (255, 255, 0))

    tl, tr, bl, br = split_into_tiles(img)
    assert tl.size == (128, 128)
    assert tl.getpixel((64, 64)) == (255, 0, 0)
    assert tr.getpixel((64, 64)) == (0, 255, 0)
    assert bl.getpixel((64, 64)) == (0, 0, 255)
    assert br.getpixel((64, 64)) == (255, 255, 0)


def test_paste_tile():
    """paste_tile should place a 128x128 tile at the correct position in a sheet."""
    from generate_wide_corners import paste_tile

    sheet = Image.new("RGB", (1024, 1024), (0, 0, 0))
    tile = Image.new("RGB", (128, 128), (255, 0, 0))
    paste_tile(sheet, tile, 16)  # row 2, col 0 => pixel origin (0, 256)
    assert sheet.getpixel((64, 320)) == (255, 0, 0)  # center of tile 16
    assert sheet.getpixel((0, 0)) == (0, 0, 0)        # untouched area


def test_process_tileset_clears_diagonal_tiles(tmp_path):
    """process_tileset should fill tiles 9-11 entirely with background color."""
    import shutil
    from generate_wide_corners import process_tileset

    # Copy classic tileset to a temp location
    src = "tilesets/classic.png"
    dst = str(tmp_path / "classic.png")
    shutil.copy(src, dst)

    process_tileset(dst, (200, 50, 50))

    img = Image.open(dst)
    bg = (34, 139, 34)
    # Tile 9 at col=1, row=1: every pixel should be bg after clearing
    # Check a pixel that was NOT bg before (tile 9 has ~5850 non-bg pixels)
    # Pixel at (225, 128) was (38, 143, 38) before clearing
    assert img.getpixel((225, 128)) == bg
    assert img.getpixel((165, 129)) == bg


def test_process_tileset_generates_wide_corners(tmp_path):
    """process_tileset should generate wide corner tiles 16-31."""
    import shutil
    from generate_wide_corners import process_tileset

    src = "tilesets/classic.png"
    dst = str(tmp_path / "classic.png")
    shutil.copy(src, dst)

    process_tileset(dst, (200, 50, 50))

    img = Image.open(dst)
    road = (50, 50, 50)
    boundary = (200, 50, 50)

    # Wide 5 (tl): tiles 16-19 in row 2, cols 0-3
    # Tile 17 (col 1, row 2) connects to horizontal road on the right.
    # Tile 17 sheet origin: (128, 256). Right edge at sheet x=255.
    # Road at tile y=64 (mid-road) => sheet y=256+64=320.
    assert img.getpixel((255, 320)) == road or img.getpixel((255, 320)) == boundary


def test_main_function_exists():
    """The module should have a main() function for CLI execution."""
    from generate_wide_corners import main
    assert callable(main)


def test_main_processes_all_tilesets(tmp_path, monkeypatch):
    """main() should call process_tileset for all 10 tilesets."""
    from generate_wide_corners import main, TILESET_BOUNDARY_COLORS

    assert len(TILESET_BOUNDARY_COLORS) == 10


def test_main_calls_process_tileset(monkeypatch):
    """main() should call process_tileset for each tileset."""
    import generate_wide_corners

    calls = []
    monkeypatch.setattr(
        generate_wide_corners, "process_tileset",
        lambda path, bc: calls.append(path)
    )
    generate_wide_corners.main()
    assert len(calls) == 10


def test_module_has_main_guard():
    """The module should have if __name__ == '__main__' guard."""
    import inspect
    import generate_wide_corners
    source = inspect.getsource(generate_wide_corners)
    assert 'if __name__ == "__main__"' in source or "if __name__ == '__main__'" in source
