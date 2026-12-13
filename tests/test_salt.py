import pytest

import model
from keyboard import Keyboard
from machine import MAIN, ran_for

SQUARE = 36912
BIRTH_KEYS = " 331234HJD"
TICKS_OF_A_KEY = 1_500_000
YOURSELF = 16


def typed(keys: str) -> Keyboard:
    return Keyboard([step for key in keys for step in (("", 1), (key, 1))] + [("", 1)])


@pytest.mark.parametrize("key, heading", [("D", 5), ("X", 7), ("S", 4)])
def test_after_birth_a_key_moves_you_and_the_view_shows_you_there(key, heading):
    keys = BIRTH_KEYS + key
    after = ran_for(MAIN.read_text(), 3_000_000 + TICKS_OF_A_KEY * len(keys), port_input=typed(keys))

    expected = model.stepped(1, SQUARE, heading)
    assert after.cell("you.place") == expected, (
        f"{key!r} after the title and birth should take you from the village square to place {expected}; "
        f"you are at {after.cell('you.place')}"
    )
    shown = after.bytes_of("view.shown", model.ZONE_SIZE)
    assert shown[model.spot_of(expected)] == YOURSELF, f"after {key!r} the view should show you at your spot"


def test_birth_spends_six_points_and_gives_three_mutations():
    after = ran_for(MAIN.read_text(), 3_000_000 + TICKS_OF_A_KEY * len(BIRTH_KEYS), port_input=typed(BIRTH_KEYS))

    row = after.bytes_of("kinds.rows", 16)
    might, grace, grit, ego = row[6], row[7], after.cell("you.grit"), after.cell("you.ego")
    assert (might, grace, grit, ego) == (2, 2, 4, 2), (
        f"keys 3 3 1 2 3 4 should raise grit three times and the others once each, from 1; "
        f"they gave might {might}, grace {grace}, grit {grit}, ego {ego}"
    )
    mutations = int.from_bytes(row[12:14], "little")
    expected = 1 << 7 | 1 << 9 | 1 << 3
    assert mutations == expected, f"H J D should give flame hands, far sight and night eyes; the bits are {mutations:#06x}"
