# Map Design Rules

## Grid
- 14 columns × 8 rows
- Each cell is one tile (128×128 pixels)

## Track Requirements
1. Every map must be **one continuous closed loop**
2. Any **3+ consecutive straight tiles** must be followed by a 2×2 wide corner
3. Every map must **touch all 4 edges** (top row, bottom row, left col, right col) with at least one road tile
4. **No map can be a flip** (horizontal or vertical) of another map
5. Every map must be **unique in shape**
6. **Start position** (`start_pos`) must be on a road tile (tile 1 or 7)

## Tile IDs

### Basic tiles
| ID | Type |
|----|------|
| 0  | Empty/background |
| 1  | Horizontal road |
| 2  | Vertical road |
| 3  | 1×1 corner bottom-left (RIGHT + TOP) |
| 4  | 1×1 corner bottom-right (LEFT + TOP) |
| 5  | 1×1 corner top-left (RIGHT + BOTTOM) |
| 6  | 1×1 corner top-right (LEFT + BOTTOM) |
| 7  | Start/finish horizontal |
| 8  | Start/finish vertical |

### 2×2 Wide corners

**Wide TL (tiles 16-19) — road goes RIGHT → BOTTOM:**
```
[16] [17]  ← tile 17 RIGHT edge connects to horizontal road
[18] [19]  ← tile 18 BOTTOM edge connects to vertical road
```

**Wide TR (tiles 20-23) — road goes LEFT → BOTTOM:**
```
[20] [21]  ← tile 20 LEFT edge connects to horizontal road
[22] [23]  ← tile 23 BOTTOM edge connects to vertical road
```

**Wide BL (tiles 24-27) — road goes RIGHT → UP:**
```
[24] [25]  ← tile 24 TOP edge connects to vertical road
[26] [27]  ← tile 27 RIGHT edge connects to horizontal road
```

**Wide BR (tiles 28-31) — road goes LEFT → UP:**
```
[28] [29]  ← tile 29 TOP edge connects to vertical road
[30] [31]  ← tile 30 LEFT edge connects to horizontal road
```

## Connection Rules

When placing a 2×2 corner, the connecting tile must be adjacent to the correct sub-tile:
- Horizontal road (tile 1) connects to: 17 RIGHT, 20 LEFT, 27 RIGHT, 30 LEFT
- Vertical road (tile 2) connects to: 18 BOTTOM, 23 BOTTOM, 24 TOP, 29 TOP

Two 2×2 corners can be placed adjacent (sharing an edge) if their connecting edges match:
- e.g., TR tile 23 BOTTOM directly above BR tile 29 TOP — both have road at matching positions

## Existing Maps
- **Map 1:** Big rectangle, touches all edges, all 2×2 corners
- **Map 2:** L-shape chicane, narrow top-left stepping to wide bottom-right
