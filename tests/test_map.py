import pytest

import model
import things_model
from machine import ran_for
from screen import colour, text

WORLD_SEED = 1
VILLAGE, KEEPER = 65, 73
TICKS = 4_000_000
YOU, STAIRS, LEGEND, TOLD = (0, 0), (0, 1), (1, 0), (1, 1)
BLACK = 0
PAPERS = {model.DUNES: 6, model.MARSH: 4, model.CANYON: 2, model.RUINS: 3, model.RIVER: 5, model.VILLAGE: 7}

SHOWING = """
include main.zf

0 value given-zone
0 value given-well
0 value given-road

: main ( -- )
  frozen.melt
  map.forget
  you.born
  given-zone world.middle-of to you.place
  you.arrive
  given-well quests.well quests.state!
  given-road quests.road quests.state!
  map.show
;
"""


def shown(zone: int = VILLAGE, well: int = 0, road: int = 0):
    source = SHOWING.replace("include main.zf", open("main.zf").read().replace(": main ( -- )", ": game ( -- )", 1))
    cells = {"world.seed": WORLD_SEED, "given-zone": zone, "given-well": well, "given-road": road}
    return ran_for(source, TICKS, cells).run.memory


def cell_of(zone: int, corner: tuple[int, int]) -> tuple[int, int]:
    return model.rank(zone) * 2 + corner[0], model.band(zone) * 2 + corner[1]


def mark_at(memory: bytes, zone: int, corner: tuple[int, int]) -> str:
    row, column = cell_of(zone, corner)
    return text(memory, row).ljust(32)[column]


def paper_of(memory: bytes, zone: int) -> int:
    return colour(memory, *cell_of(zone, YOU)) >> 3 & 7


def test_the_map_marks_you_in_the_zone_you_are_in():
    memory = shown()

    assert mark_at(memory, VILLAGE, YOU) == "@", "the map should mark you with @ in the village's block"


def test_a_zone_you_have_been_to_takes_the_colour_of_its_biome():
    memory = shown()

    assert paper_of(memory, VILLAGE) == PAPERS[model.VILLAGE], "the village you stand in should show white paper"
    assert paper_of(memory, 0) == BLACK, "a zone you have never been to should stay black"


def test_the_home_of_a_legend_you_have_met_is_marked():
    memory = shown()

    assert mark_at(memory, VILLAGE, LEGEND) == "*", "having met the elder, the village should carry a legend's *"


def test_a_legend_you_have_not_met_is_not():
    memory = shown()

    assert mark_at(memory, 69, LEGEND) == " ", "the pilgrims' legend, never met, should not be marked"


@pytest.mark.parametrize("well, marked", [(0, False), (1, True), (2, True)])
def test_the_cave_the_elder_tells_of_is_marked_once_he_has(well, marked):
    memory = shown(well=well)

    cave = things_model.site_zone(WORLD_SEED, 0)
    left = mark_at(memory, cave, TOLD)
    assert (left == "!") == marked, f"with the well quest at {well} the cave should {'' if marked else 'not '}be marked !"


def test_the_urn_keeper_is_marked_once_the_road_begins():
    memory = shown(road=1)

    assert mark_at(memory, KEEPER, TOLD) == "!", "with the urn in hand, the urn-keeper's zone should be marked !"


def test_stairs_are_marked_in_a_site_you_have_been_to():
    site = things_model.site_zone(WORLD_SEED, 0)
    memory = shown(zone=site)

    assert mark_at(memory, site, STAIRS) == ">", "a site you have been to should show its stairs"


def test_the_map_has_a_key_to_its_marks():
    memory = shown()

    rows = [text(memory, row) for row in range(16, 24)]
    assert any("@ you" in row for row in rows) and any("! told of" in row for row in rows), (
        f"under the map a key should say what the marks mean; it reads {rows}"
    )
