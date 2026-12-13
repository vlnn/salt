import pytest

from machine import ran
from rules import RULES

PASSING = """
include game/land/time.zf

12 value given-water
5 value given-hp
1 value given-turns

: main ( -- )
  things.clear
  things.you 100 things.move
  given-hp things.you things.hp!
  given-water to you.water
  given-turns times  time.pass  next
;
"""

MOST_HP = 10


def passed(turns: int, water: int = 12, hp: int = 5):
    after = ran(PASSING, {"given-turns": turns, "given-water": water, "given-hp": hp})
    return after.cell("you.water"), after.bytes_of("things.records", 4)[3]


@pytest.mark.parametrize("turns", [1, 255, 256, 511, 512, 1024])
def test_you_drink_a_dram_every_so_many_turns(turns):
    water, _ = passed(turns)

    expected = 12 - turns // RULES["thirst-every"]
    assert water == expected, f"after {turns} turns from 12 drams you should have {expected}; you have {water}"


@pytest.mark.parametrize("turns", [15, 16, 48])
def test_you_heal_while_you_have_water(turns):
    _, hp = passed(turns)

    expected = min(5 + turns // RULES["heal-every"], MOST_HP)
    assert hp == expected, f"after {turns} turns with water you should heal from 5 to {expected} HP; you have {hp}"


@pytest.mark.parametrize("turns", [16, 48])
def test_with_no_water_you_lose_hp_instead(turns):
    _, hp = passed(turns, water=0)

    expected = 5 - turns // RULES["parch-every"]
    assert hp == expected, f"after {turns} turns with no water you should fall from 5 to {expected} HP; you have {hp}"


WATCHING = """
include game/land/time.zf

0 value given-clock
0 value watch-left
0 value hour-left
0 value day-left

: main ( -- )
  given-clock to time.clock
  time.watch to watch-left
  time.hour to hour-left
  time.day to day-left
;
"""


@pytest.mark.parametrize("clock, watch, hour, day", [(0, 0, 0, 1), (130, 1, 1, 1), (600, 4, 2, 1), (900, 7, 3, 1), (1100, 0, 0, 2)])
def test_the_clock_tells_watch_hour_and_day(clock, watch, hour, day):
    after = ran(WATCHING, {"given-clock": clock})

    left = after.cell("watch-left"), after.cell("hour-left"), after.cell("day-left")
    assert left == (watch, hour, day), (
        f"turn {clock} should be watch {watch}, hour {hour} (dawn, day, dusk, night) of day {day}; it is {left}"
    )
