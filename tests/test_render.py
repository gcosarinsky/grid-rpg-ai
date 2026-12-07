from PIL import Image, ImageColor
import pytest

from grid_rpg_ai.data.biomes import get_biome
from grid_rpg_ai.data.maps import create_default_map
from grid_rpg_ai.data.objectives import OBJECTIVES
from grid_rpg_ai.render import (
    apply_fog,
    build_biome_mask,
    build_static_map,
    compute_visibility,
    load_map_image,
    load_tiles,
    make_goal_sprite,
    make_objective_sprite,
    make_player_sprite,
    render_frame,
)


def test_compute_visibility_tracks_current_and_previously_seen_tiles() -> None:
    visibility = compute_visibility(
        width=5,
        height=3,
        player_pos=(2, 1),
        discovered={(0, 0), (99, 99)},
        radius=1,
    )

    assert visibility == [
        ["seen", "visible", "visible", "visible", "unknown"],
        ["unknown", "visible", "visible", "visible", "unknown"],
        ["unknown", "visible", "visible", "visible", "unknown"],
    ]


def test_compute_visibility_rejects_invalid_dimensions_and_radius() -> None:
    with pytest.raises(ValueError, match="dimensions"):
        compute_visibility(0, 2, (0, 0), set(), 1)
    with pytest.raises(ValueError, match="non-negative"):
        compute_visibility(2, 2, (0, 0), set(), -1)


@pytest.mark.parametrize("sprite_factory", [make_player_sprite, make_goal_sprite])
def test_marker_sprites_have_transparent_background_and_translucent_ink(sprite_factory) -> None:
    sprite = sprite_factory(32)

    assert sprite.mode == "RGBA"
    assert sprite.getpixel((0, 0))[3] == 0
    assert any(0 < pixel[3] < 255 for pixel in sprite.getdata())


def test_player_image_is_visible_within_cell_and_cached_copies_are_independent() -> None:
    sprite = make_player_sprite(32)
    bounds = sprite.getchannel("A").getbbox()
    assert bounds is not None
    assert bounds[2] - bounds[0] >= 16
    assert bounds[3] - bounds[1] >= 24
    assert sprite.getpixel((0, 0))[3] == 0

    original = sprite.getpixel((16, 16))
    sprite.putpixel((16, 16), (0, 0, 0, 0))
    assert make_player_sprite(32).getpixel((16, 16)) == original


@pytest.mark.parametrize("objective_id", list(OBJECTIVES))
def test_objective_sprite_is_fitted_and_cached_copies_are_independent(objective_id) -> None:
    sprite = make_objective_sprite(objective_id, 32)
    bounds = sprite.getchannel("A").getbbox()
    assert sprite.size == (32, 32)
    assert bounds is not None
    assert bounds[2] - bounds[0] >= 16
    assert bounds[3] - bounds[1] >= 24
    assert sprite.getpixel((0, 0))[3] == 0

    original = sprite.getpixel((16, 16))
    sprite.putpixel((16, 16), (0, 0, 0, 0))
    assert make_objective_sprite(objective_id, 32).getpixel((16, 16)) == original


def test_objective_sprite_rejects_unknown_objectives_and_invalid_size() -> None:
    with pytest.raises(ValueError, match="Unknown objective"):
        make_objective_sprite("../tower")
    with pytest.raises(ValueError, match="positive"):
        make_objective_sprite("tower", 0)


def test_player_remains_visible_on_objective_tile() -> None:
    size = 8
    base = Image.new("RGBA", (size, size), (0, 0, 0, 255))
    goal = Image.new("RGBA", (size, size), (255, 0, 0, 255))
    player = Image.new("RGBA", (size, size), (0, 255, 0, 255))

    frame = render_frame(
        base, [["plains"]], [["visible"]], (0, 0), player_sprite=player,
        tile_size=size, goal_pos=(0, 0), goal_sprite=goal,
    )

    assert frame.getpixel((4, 4)) == (0, 255, 0, 255)


def test_default_player_sprite_is_drawn_at_player_position() -> None:
    size = 32
    base = Image.new("RGBA", (size * 2, size), (120, 160, 80, 255))
    frame = render_frame(
        base, [["plains", "plains"]], [["visible", "visible"]],
        player_pos=(1, 0), tile_size=size,
    )
    expected = base.copy()
    expected.alpha_composite(make_player_sprite(size), (size, 0))

    assert frame.tobytes() == expected.tobytes()
    assert frame.crop((0, 0, size, size)).tobytes() == base.crop((0, 0, size, size)).tobytes()


def test_render_frame_only_draws_goal_after_discovery() -> None:
    grid = [["plains", "forest"]]
    tiles = load_tiles()
    base_map = build_static_map(grid, tiles)
    goal_sprite = Image.new("RGBA", (32, 32), (255, 0, 0, 255))
    unknown = [["visible", "unknown"]]
    discovered = [["visible", "seen"]]

    hidden_frame = render_frame(
        base_map,
        grid,
        unknown,
        (0, 0),
        tiles=tiles,
        goal_pos=(1, 0),
        goal_sprite=goal_sprite,
    )
    shown_frame = render_frame(
        base_map,
        grid,
        discovered,
        (0, 0),
        tiles=tiles,
        goal_pos=(1, 0),
        goal_sprite=goal_sprite,
    )

    hidden_tile = apply_fog(tiles["forest"], "unknown")
    assert hidden_frame.getpixel((32 + 16, 16)) == hidden_tile.getpixel((16, 16))
    assert shown_frame.getpixel((32 + 16, 16)) == (255, 0, 0, 255)


def test_load_map_image_scales_to_grid_and_rejects_wrong_aspect_ratio(tmp_path) -> None:
    path = tmp_path / "map.png"
    Image.new("RGB", (20, 10), (200, 100, 50)).save(path)

    image = load_map_image(path, width=2, height=1, tile_size=8)
    assert image.size == (16, 8)
    assert image.mode == "RGBA"
    assert image.getpixel((0, 0)) == (200, 100, 50, 255)

    with pytest.raises(ValueError, match="aspect ratio"):
        load_map_image(path, width=1, height=1)


def test_biome_mask_matches_every_default_map_cell() -> None:
    game_map = create_default_map()
    size = 5
    mask = build_biome_mask(game_map.grid, tile_size=size)

    assert mask.mode == "RGB"
    assert mask.size == (game_map.width * size, game_map.height * size)
    for y, row in enumerate(game_map.grid):
        for x, biome_key in enumerate(row):
            cell = mask.crop((x * size, y * size, (x + 1) * size, (y + 1) * size))
            assert cell.getcolors() == [(size * size, ImageColor.getrgb(get_biome(biome_key).color))]


@pytest.mark.parametrize(
    ("grid", "tile_size", "error"),
    [
        ([], 2, "empty"),
        ([["plains"], ["forest", "road"]], 2, "width"),
        ([["unknown"]], 2, "Invalid biome"),
        ([["plains"]], 0, "positive"),
    ],
)
def test_biome_mask_rejects_invalid_input(grid, tile_size, error) -> None:
    with pytest.raises(ValueError, match=error):
        build_biome_mask(grid, tile_size=tile_size)


def test_grid_overlay_uses_cell_boundaries_without_obscuring_markers() -> None:
    size = 8
    base = Image.new("RGBA", (size * 2, size * 2), (60, 100, 140, 255))
    marker = Image.new("RGBA", (size, size), (255, 0, 0, 255))
    grid = [["plains", "forest"], ["road", "lake"]]
    visibility = [["visible", "visible"], ["visible", "unknown"]]

    frame = render_frame(
        base, grid, visibility, (0, 0), player_sprite=marker,
        tile_size=size, show_grid=True,
    )
    assert frame.getpixel((1, 1)) == (255, 0, 0, 255)
    assert frame.getpixel((size, 1)) != base.getpixel((size, 1))
    assert frame.getpixel((size + 1, 1)) == base.getpixel((size + 1, 1))
    assert frame.getpixel((size + 1, size + 1)) == (0, 0, 0, 255)


def test_render_frame_applies_fog_to_each_region_of_image_without_tiles() -> None:
    size = 8
    base = Image.new("RGBA", (size * 3, size), (120, 80, 40, 255))
    base.paste((40, 160, 80, 255), (size, 0, size * 2, size))
    base.paste((40, 80, 200, 255), (size * 2, 0, size * 3, size))
    transparent = Image.new("RGBA", (size, size))
    marker = Image.new("RGBA", (size, size), (255, 0, 0, 255))

    frame = render_frame(
        base,
        [["plains", "plains", "plains"]],
        [["visible", "seen", "unknown"]],
        (0, 0),
        player_sprite=transparent,
        tile_size=size,
        goal_pos=(2, 0),
        goal_sprite=marker,
    )
    assert frame.getpixel((4, 4)) == base.getpixel((4, 4))
    assert frame.getpixel((12, 4)) == apply_fog(
        base.crop((size, 0, size * 2, size)), "seen"
    ).getpixel((4, 4))
    assert frame.getpixel((20, 4)) == (0, 0, 0, 255)
    assert base.getpixel((12, 4)) == (40, 160, 80, 255)
