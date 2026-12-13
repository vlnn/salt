import pytest

import model
from machine import ran

NAMING = """
include game/land/world.zf

0 value given-zone
0 value seed-left
0 value biome-left
0 value tier-left
0 value site-left
0 value spot-left
0 value down-left
0 value up-left

: main ( -- )
  given-zone world.seed-of to seed-left
  given-zone world.biome to biome-left
  given-zone world.tier to tier-left
  given-zone world.site to site-left
  given-zone world.stairs-spot to spot-left
  given-zone world.stairs-down? to down-left
  given-zone world.stairs-up? to up-left
;
"""

WORLD_SEEDS = [1, 7, 0xBEEF]
ZONES = [0, 1, 15, 16, 65, 72, 127, 128, 300, 511]
SITE_ZONES = [zone for zone in range(model.ZONES_OF_A_STRATUM) if model.site(1, zone) != model.NO_SITE]
TRUE = 0xFFFF


def named(world_seed: int, zone: int):
    return ran(NAMING, {"world.seed": world_seed, "given-zone": zone})


def flag(truth: bool) -> int:
    return TRUE if truth else 0


@pytest.mark.parametrize("world_seed", WORLD_SEEDS)
@pytest.mark.parametrize("zone", ZONES)
def test_a_zone_has_a_seed_of_its_own(world_seed, zone):
    left = named(world_seed, zone).cell("seed-left")

    expected = model.seed_of(world_seed, zone)
    assert left == expected, f"zone {zone} of world {world_seed} should have the seed {expected}; it has {left}"


@pytest.mark.parametrize("world_seed", WORLD_SEEDS)
@pytest.mark.parametrize("zone", ZONES + list(range(16)))
def test_a_zone_has_the_biome_of_its_band(world_seed, zone):
    left = named(world_seed, zone).cell("biome-left")

    expected = model.biome(world_seed, zone)
    assert left == expected, (
        f"zone {zone} of world {world_seed} should be of biome {expected}: a cave under the surface, "
        f"the village at its zone, and the biome of its band elsewhere; it is of biome {left}"
    )


@pytest.mark.parametrize("zone", ZONES)
def test_danger_rises_to_the_east_and_downward(zone):
    left = named(1, zone).cell("tier-left")

    expected = model.tier(zone)
    assert left == expected, f"zone {zone} should be of tier {expected}, band ÷ 4 + stratum; it is of tier {left}"


@pytest.mark.parametrize("world_seed", WORLD_SEEDS)
@pytest.mark.parametrize("zone", range(model.ZONES_OF_A_STRATUM))
def test_twelve_sites_lie_in_the_canyon_and_the_ruins(world_seed, zone):
    left = named(world_seed, zone).cell("site-left")

    expected = model.site(world_seed, zone)
    assert left == expected, f"zone {zone} of world {world_seed} should hold site {expected}; it holds {left}"


@pytest.mark.parametrize("world_seed", WORLD_SEEDS)
def test_the_world_has_twelve_sites(world_seed):
    sites = sorted(model.site(world_seed, zone) for zone in range(model.ZONES_OF_A_STRATUM))

    assert sites[: model.SITES] == list(range(model.SITES)), (
        f"world {world_seed} should have sites 0 to 11, each once; it has {sites[:model.SITES]}"
    )


@pytest.mark.parametrize("zone", SITE_ZONES[:3] + [zone + 128 for zone in SITE_ZONES[:2]] + [SITE_ZONES[0] + 384, 3])
def test_stairs_lead_down_from_a_site_and_up_from_beneath(zone):
    after = named(1, zone)

    assert after.cell("down-left") == flag(model.stairs_down(1, zone)), (
        f"zone {zone} should {'' if model.stairs_down(1, zone) else 'not '}have stairs down"
    )
    assert after.cell("up-left") == flag(model.stairs_up(zone)), (
        f"zone {zone} should {'' if model.stairs_up(zone) else 'not '}have stairs up"
    )
    assert after.cell("spot-left") == model.stairs_spot(1, zone), (
        f"zone {zone} should keep its stairs down at spot {model.stairs_spot(1, zone)}"
    )
