import pytest

import model
from machine import ran

THAWING = """
include game/land/zone.zf

0 value given-zone
99 value given-fate
0 value fate-left

: main ( -- )
  given-fate to dice.seed
  given-zone zone.thaw
  dice.seed to fate-left
;
"""

WORLD_SEEDS = [1, 0xBEEF]
SITE_ZONE = next(zone for zone in range(128) if model.site(1, zone) != model.NO_SITE)
ZONES = {
    "dunes": 3,
    "marsh": 0,
    "the village": 65,
    "the river": 7,
    "canyon": 72,
    "ruins": 127,
    "a site": SITE_ZONE,
    "a cave": SITE_ZONE + 128,
    "the deepest cave": SITE_ZONE + 384,
}


def thawed(world_seed: int, zone: int):
    return ran(THAWING, {"world.seed": world_seed, "given-zone": zone})


def terrains_of(ran) -> bytes:
    return ran.bytes_of("zone.terrains", model.ZONE_SIZE)


@pytest.mark.parametrize("world_seed", WORLD_SEEDS)
@pytest.mark.parametrize("where", ZONES)
def test_a_zone_thaws_as_the_model_builds_it(world_seed, where):
    left = terrains_of(thawed(world_seed, ZONES[where]))

    expected = model.terrains(world_seed, ZONES[where])
    wrong = [spot for spot in range(model.ZONE_SIZE) if left[spot] != expected[spot]]
    assert not wrong, (
        f"{where} (zone {ZONES[where]}) of world {world_seed} should thaw into the terrain "
        f"the model builds from its seed; spots {wrong[:12]} differ"
    )


@pytest.mark.parametrize("where", ZONES)
def test_the_rim_is_open_on_the_surface_and_rock_beneath(where):
    left = terrains_of(thawed(1, ZONES[where]))

    rim = {left[spot] for spot in range(model.ZONE_SIZE) if model.on_rim(spot)}
    expected = {model.ROCK} if model.stratum(ZONES[where]) else {model.SALT}
    assert rim == expected, f"the rim of {where} should be all {expected}; it holds {rim}"


@pytest.mark.parametrize("where", ["a site", "a cave", "the deepest cave"])
def test_stairs_stand_where_the_world_puts_them(where):
    zone = ZONES[where]
    left = terrains_of(thawed(1, zone))

    if model.stairs_down(1, zone):
        assert left[model.stairs_spot(1, zone)] == model.STAIRS_DOWN, f"{where} should have stairs down at its stairs spot"
    if model.stairs_up(zone):
        assert left[model.stairs_spot(1, zone - 128)] == model.STAIRS_UP, (
            f"{where} should have stairs up where the zone above has its stairs down"
        )


@pytest.mark.parametrize("where", ZONES)
def test_thawing_names_the_zone_that_is_awake(where):
    left = thawed(1, ZONES[where]).cell("world.here")

    assert left == ZONES[where], f"thawing {where} should make zone {ZONES[where]} the one awake; {left} is"


@pytest.mark.parametrize("where", ["dunes", "ruins"])
def test_building_leaves_fate_where_it_was(where):
    left = thawed(1, ZONES[where]).cell("fate-left")

    assert left == 99, f"thawing {where} should build from a seed of its own and leave fate's seed at 99; it is {left}"


THAWING_AGAIN = """
include game/land/zone.zf

0 value given-zone
0 value zone-between

: main ( -- )
  given-zone zone.thaw
  zone-between zone.thaw
  given-zone zone.thaw
;
"""


@pytest.mark.parametrize("zone, between", [(72, 73), (0, 127), (16, 16)])
def test_a_zone_thaws_the_same_when_you_come_back(zone, between):
    left = terrains_of(ran(THAWING_AGAIN, {"given-zone": zone, "zone-between": between}))

    assert left == model.terrains(1, zone), (
        f"zone {zone} should thaw the same after a visit to zone {between}, since its terrain is built from its name"
    )
