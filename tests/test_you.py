from functools import cache

import pytest

import model
import things_model
from machine import ran
from rules import RULES

WORLD_SEED = 1
SQUARE = model.place_at(
    RULES["village-zone"] % 16 * 32 + 16, RULES["village-zone"] // 16 * 16 + 8
)
EAST, NORTH_WEST, STAY = 5, 0, 4

BIRTH = """
include game/you/you.zf

: main ( -- )   you.born ;
"""

STEPPING = """
include game/you/you.zf

4 value given-heading
0 value turns-left

: main ( -- )
  you.zone zone.thaw
  you.settle
  given-heading you.step to turns-left
;
"""


def occupied(place: int) -> set[int]:
    return {spot for _, spot in things_model.dwellers(WORLD_SEED, model.zone_of(place))}


def inner_places(zone: int) -> list[int]:
    west, north = zone % model.WORLD_WIDTH * model.ZONE_WIDTH, zone // model.WORLD_WIDTH * model.ZONE_HEIGHT
    return [
        model.place_at(west + column, north + row)
        for row in range(2, model.ZONE_HEIGHT - 2)
        for column in range(2, model.ZONE_WIDTH - 2)
    ]


def clear_of_dwellers(place: int, heading: int) -> bool:
    dx, dy = model.stride(heading)
    there = model.place_at(model.east_of(place) + dx, model.south_of(place) + dy)
    return model.spot_of(there) not in occupied(there) and model.spot_of(place) not in occupied(place)


def facing_rock(heading: int) -> int:
    return next(
        place
        for zone in range(model.ZONES_OF_A_STRATUM)
        for place in inner_places(zone)
        if model.is_open(WORLD_SEED, place)
        and model.stepped(WORLD_SEED, place, heading) == place
        and clear_of_dwellers(place, heading)
    )


PLACES = {
    "the village square": SQUARE,
    "the north-west corner of the world": model.place_at(0, 0),
    "the south-east corner of the world": model.place_at(model.ACROSS - 1, model.DOWN - 1),
    "the south-east corner of a zone": model.place_at(31, 15),
    "the east edge of a zone": model.place_at(63, 40),
    "rock to the east": facing_rock(EAST),
    "rock to the north-west": facing_rock(NORTH_WEST),
}
CASES = [
    (where, heading)
    for where in PLACES
    for heading in model.HEADINGS
    if heading == STAY or clear_of_dwellers(PLACES[where], heading)
]


@cache
def stepping(place: int, heading: int):
    return ran(STEPPING, {"world.seed": WORLD_SEED, "you.place": place, "given-heading": heading})


def test_you_are_born_in_the_village_square():
    left = ran(BIRTH).cell("you.place")

    assert left == SQUARE, f"you should be born at place {SQUARE}, the village square; you are at {left}"


@pytest.mark.parametrize("where, heading", CASES)
def test_a_step_takes_you_where_the_model_goes(where, heading):
    left = stepping(PLACES[where], heading).cell("you.place")

    expected = model.stepped(WORLD_SEED, PLACES[where], heading)
    assert left == expected, (
        f"a step along heading {heading} from {where} should leave you at place {expected}, "
        f"kept back by rock, walls and the world's end; you are at {left}"
    )


@pytest.mark.parametrize("where, heading", CASES)
def test_the_zone_you_step_into_is_awake(where, heading):
    after = stepping(PLACES[where], heading)

    zone = model.zone_of(model.stepped(WORLD_SEED, PLACES[where], heading))
    assert after.cell("world.here") == zone, (
        f"after a step along heading {heading} from {where} zone {zone} should be awake; zone {after.cell('world.here')} is"
    )


@pytest.mark.parametrize("where, heading", CASES)
def test_thing_0_stands_where_you_stand(where, heading):
    after = stepping(PLACES[where], heading)

    spot = model.spot_of(after.cell("you.place"))
    record = after.bytes_of("things.records", 3)
    assert int.from_bytes(record[1:3], "little") & 0x1FF == spot, (
        f"after a step along heading {heading} from {where} thing 0 should stand at spot {spot}, where you are"
    )
    assert after.bytes_of("things.occupants", model.ZONE_SIZE)[spot] == 0, (
        f"after a step from {where} the occupants should name thing 0 at spot {spot}"
    )


def test_waiting_spends_a_turn_where_you_are():
    after = stepping(SQUARE, STAY)

    assert (after.cell("you.place"), after.cell("turns-left")) == (SQUARE, 1), (
        "S should spend one turn and leave you where you are"
    )


CLIMBING = """
include game/you/you.zf

0 value turns-left
0 value given-depth

: main ( -- )
  given-depth to you.depth
  you.zone zone.thaw
  you.settle
  you.stairs to turns-left
;
"""

SITE = next(zone for zone in range(128) if model.site(WORLD_SEED, zone) != model.NO_SITE)
STAIRS = model.place_at(
    SITE % 16 * 32 + model.stairs_spot(WORLD_SEED, SITE) % 32,
    SITE // 16 * 16 + model.stairs_spot(WORLD_SEED, SITE) // 32,
)


@pytest.mark.parametrize("depth, after_depth", [(0, 1), (1, 0)])
def test_stairs_take_you_down_and_up(depth, after_depth):
    after = ran(CLIMBING, {"world.seed": WORLD_SEED, "you.place": STAIRS, "given-depth": depth})

    assert after.cell("you.depth") == after_depth, (
        f"taking the stairs at depth {depth} should leave you at depth {after_depth}; you are at {after.cell('you.depth')}"
    )
    assert after.cell("world.here") == SITE + after_depth * 128, (
        f"taking the stairs should wake zone {SITE + after_depth * 128}"
    )


def test_there_are_no_stairs_in_the_village_square():
    after = ran(CLIMBING, {"world.seed": WORLD_SEED, "you.place": SQUARE})

    assert (after.cell("you.depth"), after.cell("turns-left")) == (0, 0), (
        "asking for stairs where there are none should leave you on the surface and spend no turn"
    )
