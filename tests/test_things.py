import pytest

import model
import things_model
from machine import ran

RECORD_BYTES, COUNT, NONE = 8, 32, 255
SITE_ZONE = next(zone for zone in range(128) if model.site(1, zone) != model.NO_SITE)
ZONES = {"marsh": 0, "dunes": 3, "the village": 65, "canyon": 72, "ruins": 127, "a cave": SITE_ZONE + 256}

THAWING = """
include game/land/zone.zf

0 value given-zone

: main ( -- )   given-zone zone.thaw ;
"""

COMING_BACK = """
include game/land/zone.zf

0 value given-zone
0 value zone-between

: main ( -- )
  given-zone zone.thaw
  1 things.forget
  2 things.hp 1-  2 things.hp!
  zone.freeze
  zone-between zone.thaw
  zone.freeze
  given-zone zone.thaw
;
"""


def records(after) -> list[bytes]:
    table = after.bytes_of("things.records", RECORD_BYTES * COUNT)
    return [table[at : at + RECORD_BYTES] for at in range(0, len(table), RECORD_BYTES)]


def present(after) -> list[tuple[int, int]]:
    return [(r[0], int.from_bytes(r[1:3], "little") & 0x1FF) for r in records(after)[1:] if r[0] != NONE]


@pytest.mark.parametrize("where", ZONES)
def test_a_zone_wakes_with_the_dwellers_the_model_draws(where):
    after = ran(THAWING, {"world.seed": 1, "given-zone": ZONES[where]})

    expected = things_model.dwellers(1, ZONES[where])
    assert present(after) == expected, f"{where} should wake with the dwellers {expected}; it has {present(after)}"


@pytest.mark.parametrize("where", ZONES)
def test_every_dweller_stands_where_occupants_say(where):
    after = ran(THAWING, {"world.seed": 1, "given-zone": ZONES[where]})

    occupants = after.bytes_of("things.occupants", model.ZONE_SIZE)
    expected = {spot: thing + 1 for thing, (_, spot) in enumerate(present(after))}
    found = {spot: thing for spot, thing in enumerate(occupants) if thing != NONE}
    assert found == expected, f"occupants in {where} should name each dweller at its spot; they name {found}"


@pytest.mark.parametrize("where", ["marsh", "canyon", "a cave"])
def test_a_zone_you_come_back_to_holds_what_you_left(where):
    after = ran(COMING_BACK, {"world.seed": 1, "given-zone": ZONES[where], "zone-between": 1})

    drawn = things_model.dwellers(1, ZONES[where])
    expected = drawn[1:]
    assert sorted(present(after)) == sorted(expected), (
        f"coming back to {where} should find the dwellers left there, the first gone; found {present(after)}"
    )
    hp = next(r[3] for r in records(after)[1:] if r[0] != NONE and int.from_bytes(r[1:3], "little") == drawn[1][1])
    full = things_model.KINDS[drawn[1][0]][things_model.HP]
    assert hp == full - 1, f"the dweller hurt before you left should still lack 1 HP: {full - 1}; it has {hp}"
