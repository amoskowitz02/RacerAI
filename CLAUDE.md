# RacerAI

Reinforcement learning racing game. Cars learn to drive on tile-based tracks using PPO (Stable Baselines3) with 7-probe distance sensors.

## Commands

```bash
# Play manually
uv run python main.py --map 1

# Train AI
uv run python racerlearn.py --map 0 --envs 4 --render-every 5

# Watch trained model
uv run python loadracerai.py --model models/<ts>/<steps>.zip --map 1 --no-probes

# Map editor
uv run python mapeditor.py

# Regenerate tilesets (MUST run in this order)
uv run python generate_tiles.py
uv run python generate_wide_corners.py
```

## Architecture

| File | Purpose |
|------|---------|
| `config.py` | Physics constants, window size, FPS |
| `sprites.py` | Car, Probe, Block sprite classes |
| `racerenv.py` | Gymnasium environment (observations, rewards, crash detection) |
| `racerlearn.py` | PPO training loop with checkpointing |
| `loadracerai.py` | Load and run a trained model |
| `maps.py` | All 10 map definitions (grid, grass_color, start_pos) |
| `mapeditor.py` | Visual pygame map editor |
| `generate_tiles.py` | Generates base tileset PNGs from theme definitions |
| `generate_wide_corners.py` | Adds 2x2 wide corners and diagonal connectors to tilesets |

## Tile Generation Pipeline

Tilesets are pre-baked PNGs — never generated at runtime. When changing tile graphics or adding tiles:

1. Edit `generate_tiles.py` (themes, base tiles 0-8) or `generate_wide_corners.py` (wide corners 16-31, connectors 9-10/13-14)
2. Run `generate_tiles.py` first, then `generate_wide_corners.py` — order matters because wide corners sample from the base tileset

### Tile IDs

| ID | Type | Description |
|----|------|-------------|
| 0 | Grass | Empty/erase |
| 1-2 | Straight | Horizontal, vertical |
| 3-6 | 1x1 Corner | BL, BR, TL, TR |
| 7-8 | Start | Horizontal, vertical checkerboard |
| 9-10, 13-14 | Diagonal connector | Wide corner S-curve connectors (D/F/G/H in editor) |
| 16-31 | Wide 2x2 corner | TL(16), TR(20), BL(24), BR(28) — each is 4 sub-tiles |

### Map Editor Keys

`0-7`: Basic tiles. `D/F/G/H`: Diagonal connectors. `Q/W/A/S`: Wide 2x2 corners. `Ctrl+S`: Save. Arrows: Switch map.

## AI / Probes

- 7 probes ray-cast from the car at different angles
- Probes detect **grass** (not boundary strips) as walls — uses `grass_color` per map with ±20 RGB tolerance
- Crash when any probe height < 5px
- Crash penalty: -10000

## Physics (config.py)

- `P_MAX_MO`: Max speed (10.0)
- `P_MAX_ACC`: Acceleration/braking force (0.8) — applied per frame
- `P_ROT_ACC`: Steering responsiveness (2.5)
- `FPS`: 120 — physics are frame-dependent, so changing FPS changes effective speed
- `PLAYERSIZE`: Car sprite size (41px)

## Gotchas

- **FPS affects physics**: Doubling FPS doubles effective acceleration. Tune `P_MAX_ACC` accordingly.
- **Grass color proximity**: Some themes have grass/road colors close together (e.g., neon was fixed by shifting grass blue channel). If a map has instant deaths, check `grass_color` vs road/lane colors with ±20 tolerance.
- **Tile generation order**: `generate_wide_corners.py` reads from the tileset PNGs that `generate_tiles.py` writes. Running them out of order produces wrong colors.
- **`render_every` parameter**: Skips drawing N-1 out of N frames. Physics still run every frame. Use for faster multi-env training.
