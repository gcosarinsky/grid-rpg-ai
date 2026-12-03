import argparse
from pathlib import Path

from grid_rpg_ai.data.maps import create_default_map
from grid_rpg_ai.render import build_biome_mask


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate a biome mask for the default map.")
    parser.add_argument("--output", type=Path, default=Path("default_map_biome_mask.png"))
    parser.add_argument("--tile-size", type=int, default=100, help="Pixels per grid cell (default: 100).")
    args = parser.parse_args()

    game_map = create_default_map()
    mask = build_biome_mask(game_map.grid, tile_size=args.tile_size)
    mask.save(args.output, format="PNG")
    print(f"Saved biome mask to: {args.output.resolve()}")


if __name__ == "__main__":
    main()
