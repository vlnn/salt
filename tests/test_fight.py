import pytest

import fight_model
from machine import ran

FIGHTING = """
include game/life/fight.zf

1 value given-seed
6 value given-foe
12 value given-rounds

: round ( -- )
  0 1 fight.strike
  1 things.here? if  1 0 fight.strike  then
;

: main ( -- )
  things.clear
  things.you 100 things.move
  kinds.you kinds.hp kinds.of  things.you things.hp!
  given-foe 101 things.add drop
  given-seed to dice.seed
  given-rounds times
    1 things.here?  you.done? 0=  and if  round  then
  next
;
"""

FOES = {"salt hopper": 6, "dune adder": 7, "quill boar": 8, "brine crab": 12, "sentinel": 16}
SEEDS = [1, 77, 4242, 0xBEEF]


@pytest.mark.parametrize("foe", FOES)
@pytest.mark.parametrize("seed", SEEDS)
def test_a_fight_from_a_seed_of_fate_ends_as_the_model_says(foe, seed):
    after = ran(FIGHTING, {"given-seed": seed, "given-foe": FOES[foe]})

    yours, theirs = fight_model.fight(seed, 0, FOES[foe], 12)
    records = after.bytes_of("things.records", 16)
    left_yours = records[3]
    left_theirs = records[11] if records[8] != 255 else 0
    assert (left_yours, left_theirs) == (yours, theirs), (
        f"a fight with a {foe} from seed {seed} should leave you {yours} HP and it {theirs}; "
        f"it left you {left_yours} and it {left_theirs}"
    )
