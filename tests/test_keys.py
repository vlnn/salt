import pytest

import model
from keyboard import Keyboard
from machine import ran

READING = """
include game/show/keys.zf

0 value given-char

: main ( -- heading )   given-char keys.heading-of ;
"""

WAITING = """
include game/show/keys.zf

: main ( -- char )   keys.wait ;
"""


@pytest.mark.parametrize("key", [*model.HEADING_KEYS, "M", "1", " ", "\r"])
def test_a_key_gives_its_heading(key):
    left = ran(READING, {"given-char": ord(key)}).left

    expected = model.heading_of(key)
    assert left == expected, (
        f"{key!r} should give heading {expected}, its place among {model.HEADING_KEYS} "
        f"or {model.NOWHERE} for a key that is not there; it gave {left}"
    )


@pytest.mark.parametrize(
    "script, key",
    [
        ([("", 2), ("D", 1)], "D"),
        ([("Q", 3), ("", 2), ("W", 1)], "W"),
        ([("Q", 3), ("", 1), ("Q", 1)], "Q"),
        ([("X", 5), ("", 4), ("C", 2), ("", 1)], "C"),
    ],
)
def test_waiting_takes_the_next_key_pressed(script, key):
    left = ran(WAITING, port_input=Keyboard(script)).left

    assert left == ord(key), (
        f"waiting through {script} should leave {key!r}, the first key pressed "
        f"after none was held; it left {chr(left)!r}"
    )
