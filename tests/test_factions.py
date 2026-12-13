import pytest

from machine import ran
from rules import RULES, TABLES

SLAYING = """
include game/life/factions.zf

9 value given-kind

: main ( -- )
  factions.begin-standing
  given-kind factions.slain
;
"""

FACTIONS = ["villagers", "pilgrims", "beasts", "gnashers", "tidefolk", "bloom", "machines", "deep"]


def signed(byte: int) -> int:
    return byte - 256 if byte > 127 else byte


def standing_after(kind: int) -> list[int]:
    return [signed(b) for b in ran(SLAYING, {"given-kind": kind}).bytes_of("you.standing", 8)]


def test_standing_starts_as_the_rules_say():
    after = [signed(b) for b in ran("include game/life/factions.zf\n: main ( -- )   factions.begin-standing ;").bytes_of("you.standing", 8)]

    assert after == TABLES["first-standing"], f"standing should start at {TABLES['first-standing']}; it is {after}"


@pytest.mark.parametrize("kind, changes", [(9, {"gnashers": -1, "villagers": 1, "pilgrims": 1}), (12, {"tidefolk": -1, "beasts": 1})])
def test_slaying_lowers_your_standing_with_the_faction_and_raises_it_with_its_enemies(kind, changes):
    after = standing_after(kind)

    expected = [
        first + {-1: -RULES["slaying-standing"], 1: RULES["enemy-standing"], 0: 0}[changes.get(name, 0)]
        for name, first in zip(FACTIONS, TABLES["first-standing"])
    ]
    assert after == expected, f"slaying kind {kind} should leave standing at {expected}; it is {after}"
