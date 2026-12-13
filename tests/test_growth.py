import pytest

from keyboard import typing
from machine import ran
from rules import RULES
from things_model import KINDS

SLAYING = """
include game/you/growth.zf

6 value given-kind

: main ( -- )
  you.born
  growth.refresh
  given-kind growth.slain
;
"""

TIER = 3
KINDS_BY_TIER = {"salt hopper": 6, "dune adder": 7, "gnasher shaman": 11, "sentinel": 16}


def experience_of(kind: int) -> int:
    return (KINDS[kind][TIER] + 1) * RULES["experience-a-tier"]


@pytest.mark.parametrize("kind", ["salt hopper", "dune adder", "gnasher shaman"])
def test_a_kill_gives_experience_by_tier(kind):
    after = ran(SLAYING, {"given-kind": KINDS_BY_TIER[kind]})

    expected = experience_of(KINDS_BY_TIER[kind])
    assert after.cell("you.experience") == expected, (
        f"slaying a {kind} should give {expected} experience, (tier + 1) * 4; it gave {after.cell('you.experience')}"
    )


def test_enough_experience_raises_your_level_and_asks_for_a_stat_point():
    after = ran(SLAYING, {"given-kind": KINDS_BY_TIER["sentinel"]}, port_input=typing("3"))

    gained = experience_of(KINDS_BY_TIER["sentinel"]) - RULES["experience-a-level"]
    assert (after.cell("you.level"), after.cell("you.experience")) == (2, gained), (
        f"a sentinel's {experience_of(16)} experience should raise you to level 2 with {gained} left over"
    )
    assert after.cell("you.grit") == 2, "level 2 should ask for a stat point, and 3 should raise grit from 1 to 2"
    most = after.bytes_of("kinds.rows", 16)[4]
    expected = 2 * RULES["hp-a-grit"] + 2 * RULES["hp-a-level"]
    assert most == expected, f"your most HP should be grit * {RULES['hp-a-grit']} + level * {RULES['hp-a-level']} = {expected}; it is {most}"
