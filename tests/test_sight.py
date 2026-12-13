import pytest

import model
import sight_model
from machine import ran

LOOKING = """
include game/land/sight.zf

0 value given-zone
0 value given-clock

: main ( -- )
  given-zone zone.thaw
  given-clock to time.clock
  sight.look
;
"""

WATCH_TURNS = 128
WHERE = {"dunes": (3, 8 * 32 * 16 + 3 * 32 + 16), "village": (65, 36912), "canyon": (72, 4 * 512 * 16 + 8 * 32 + 8 * 512 + 10)}


def seen_spots(after) -> set[int]:
    bits = after.bytes_of("sight.seen", 64)
    return {spot for spot in range(model.ZONE_SIZE) if bits[spot // 8] >> (spot % 8) & 1}


@pytest.mark.parametrize("where", WHERE)
@pytest.mark.parametrize("watch", [0, 2, 6])
def test_you_see_what_lines_find_within_the_disc_of_your_reach(where, watch):
    zone, place = WHERE[where]
    after = ran(LOOKING, {"world.seed": 1, "given-zone": zone, "you.place": place, "given-clock": watch * WATCH_TURNS})

    terrain = model.terrains(1, zone)
    expected = sight_model.seen(terrain, model.spot_of(place), sight_model.reach(watch, 0))
    found = seen_spots(after)
    assert found == expected, (
        f"in {where} at watch {watch} you should see {len(expected)} spots; you see {len(found)}, "
        f"missing {sorted(expected - found)[:10]} and extra {sorted(found - expected)[:10]}"
    )


@pytest.mark.parametrize("watch", [0, 2, 6])
def test_what_you_see_is_round(watch):
    zone, place = WHERE["dunes"]
    after = ran(LOOKING, {"world.seed": 1, "given-zone": zone, "you.place": place, "given-clock": watch * WATCH_TURNS})

    you, reach = model.spot_of(place), sight_model.reach(watch, 0)
    outside = [spot for spot in seen_spots(after) if not sight_model.within(you, spot, reach)]
    assert not outside, f"at watch {watch} you should see nothing farther than reach {reach} round you; you see {outside[:10]}"
