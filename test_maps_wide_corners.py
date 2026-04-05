"""Verify maps use wide 2x2 corner tiles where specified."""
from maps import MAPS

WIDE_CORNER_TILES = {16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31}


def _flat_tiles(map_id):
    """Return set of all tile IDs used in a map grid."""
    tiles = set()
    for row in MAPS[map_id]["grid"]:
        tiles.update(row)
    return tiles


def test_map1_has_wide_corners():
    """Map 1 (Classic Circuit) should use wide corners on all 4 turns."""
    tiles = _flat_tiles(1)
    # wide-5 top-left
    assert 16 in tiles and 17 in tiles and 18 in tiles and 19 in tiles
    # wide-6 top-right
    assert 20 in tiles and 21 in tiles and 22 in tiles and 23 in tiles
    # wide-3 bottom-left
    assert 24 in tiles and 25 in tiles and 26 in tiles and 27 in tiles
    # wide-4 bottom-right
    assert 28 in tiles and 29 in tiles and 30 in tiles and 31 in tiles


def test_map2_has_wide_corners():
    """Map 2 (Desert Sprint) should widen top-left and outer corners."""
    tiles = _flat_tiles(2)
    # wide-5 top-left
    assert 16 in tiles and 17 in tiles and 18 in tiles and 19 in tiles
    # wide-6 top-right of upper section
    assert 20 in tiles and 21 in tiles and 22 in tiles and 23 in tiles


def test_map3_has_wide_corners():
    """Map 3 (Night Circuit) should widen outermost top corners only."""
    tiles = _flat_tiles(3)
    # wide-5 outermost top-left
    assert 16 in tiles and 17 in tiles and 18 in tiles and 19 in tiles
    # wide-6 outermost top-right
    assert 20 in tiles and 21 in tiles and 22 in tiles and 23 in tiles


def test_map4_has_wide_corners():
    """Map 4 (Snow Drift) should widen outermost top and bottom corners."""
    tiles = _flat_tiles(4)
    # wide-5 outermost top-left
    assert 16 in tiles and 17 in tiles and 18 in tiles and 19 in tiles
    # wide-6 outermost top-right
    assert 20 in tiles and 21 in tiles and 22 in tiles and 23 in tiles
    # wide-3 outermost bottom-left
    assert 24 in tiles and 25 in tiles and 26 in tiles and 27 in tiles
    # wide-4 outermost bottom-right
    assert 28 in tiles and 29 in tiles and 30 in tiles and 31 in tiles


def test_map5_has_wide_corners():
    """Map 5 (Sunset Speedway) should widen top-right corner (long straight approach)."""
    tiles = _flat_tiles(5)
    # wide-6 top-right
    assert 20 in tiles and 21 in tiles and 22 in tiles and 23 in tiles


def test_map6_has_wide_corners():
    """Map 6 (Neon Circuit) should widen outermost top corners only."""
    tiles = _flat_tiles(6)
    # wide-5 outermost top-left
    assert 16 in tiles and 17 in tiles and 18 in tiles and 19 in tiles
    # wide-6 outermost top-right
    assert 20 in tiles and 21 in tiles and 22 in tiles and 23 in tiles


def test_map7_has_wide_corners():
    """Map 7 (Forest Trail) should widen all 4 outer corners."""
    tiles = _flat_tiles(7)
    # wide-5 outer top-left
    assert 16 in tiles and 17 in tiles and 18 in tiles and 19 in tiles
    # wide-6 outer top-right
    assert 20 in tiles and 21 in tiles and 22 in tiles and 23 in tiles
    # wide-3 outer bottom-left
    assert 24 in tiles and 25 in tiles and 26 in tiles and 27 in tiles
    # wide-4 outer bottom-right
    assert 28 in tiles and 29 in tiles and 30 in tiles and 31 in tiles


def test_map8_has_wide_corners():
    """Map 8 (Urban Circuit) should widen outermost top corners."""
    tiles = _flat_tiles(8)
    # wide-5 outermost top-left
    assert 16 in tiles and 17 in tiles and 18 in tiles and 19 in tiles
    # wide-6 outermost top-right (on the extended arm)
    assert 20 in tiles and 21 in tiles and 22 in tiles and 23 in tiles


def test_map9_has_wide_corners():
    """Map 9 (Tropical Lagoon) should widen top-left outer corner."""
    tiles = _flat_tiles(9)
    # wide-5 top-left outer
    assert 16 in tiles and 17 in tiles and 18 in tiles and 19 in tiles


def test_map10_has_wide_corners():
    """Map 10 (Volcanic Run) should widen top corners with long approaches."""
    tiles = _flat_tiles(10)
    # wide-5 top-left (upper-left section)
    assert 16 in tiles and 17 in tiles and 18 in tiles and 19 in tiles
    # wide-6 top-right (upper-right section)
    assert 20 in tiles and 21 in tiles and 22 in tiles and 23 in tiles


def test_all_maps_14x8():
    """Every map grid must be exactly 14 columns x 8 rows."""
    for map_id, data in MAPS.items():
        grid = data["grid"]
        assert len(grid) == 8, f"Map {map_id}: expected 8 rows, got {len(grid)}"
        for r, row in enumerate(grid):
            assert len(row) == 14, f"Map {map_id} row {r}: expected 14 cols, got {len(row)}"


def test_start_pos_on_road():
    """Start position must be on a drivable tile (1, 2, 7, or 8)."""
    road_tiles = {1, 2, 7, 8}
    for map_id, data in MAPS.items():
        col, row = data["start_pos"]
        tile = data["grid"][row][col]
        assert tile in road_tiles, (
            f"Map {map_id}: start_pos ({col},{row}) is on tile {tile}, not a road tile"
        )
