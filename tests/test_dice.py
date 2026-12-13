import pytest

import model
from machine import ran

ROLLING = """
include game/land/dice.zf

1 value given-seed
6 value given-sides
1 value given-rolls

: main ( -- n )
  given-seed to dice.seed
  0  given-rolls times  drop  given-sides dice.roll  next
;
"""


def rolled(seed: int, sides: int, rolls: int) -> int:
    dice = model.Dice(seed)
    return [dice.roll(sides) for _ in range(rolls)][-1]


@pytest.mark.parametrize("seed", [1, 2, 255, 256, 12345, 0x8000, 0xFFFF])
@pytest.mark.parametrize("sides", [2, 6, 12, 100, 255])
@pytest.mark.parametrize("rolls", [1, 2, 9])
def test_a_roll_follows_the_seed(seed, sides, rolls):
    left = ran(ROLLING, {"given-seed": seed, "given-sides": sides, "given-rolls": rolls}).left

    expected = rolled(seed, sides, rolls)
    assert left == expected, (
        f"roll {rolls} of a {sides}-sided die from seed {seed} should be {expected}, "
        f"as the model shakes it; it was {left}"
    )


DRAWING = """
include game/land/dice.zf

1 value given-seed
1 value given-draws
64 value given-share
0 value share-left
0 value chance-left

: main ( -- )
  given-seed to dice.seed
  given-draws times  dice.draw to share-left  next
  given-seed to dice.seed
  given-share dice.chance? to chance-left
;
"""

SEEDS = [1, 2, 255, 256, 12345, 0x8000, 0xFFFF]
TRUE = 0xFFFF


@pytest.mark.parametrize("seed", SEEDS)
@pytest.mark.parametrize("draws", [1, 2, 9])
def test_a_draw_is_a_share_of_256(seed, draws):
    left = ran(DRAWING, {"given-seed": seed, "given-draws": draws}).cell("share-left")

    dice = model.Dice(seed)
    expected = [dice.draw() for _ in range(draws)][-1]
    assert left == expected, (
        f"draw {draws} from seed {seed} should be {expected}, the high byte of the shaken seed; it was {left}"
    )
    assert left < 256, f"a draw should be a share, under 256; it was {left}"


@pytest.mark.parametrize("seed", SEEDS)
@pytest.mark.parametrize("share", [0, 1, 21, 64, 128, 255, 256])
def test_a_chance_comes_true_when_the_draw_is_under_its_share(seed, share):
    left = ran(DRAWING, {"given-seed": seed, "given-share": share}).cell("chance-left")

    expected = TRUE if model.Dice(seed).chance(share) else 0
    assert left == expected, (
        f"a chance of {share} in 256 from seed {seed} should be {'true' if expected else 'false'}, "
        f"as the draw falls under the share or not; it was {left}"
    )
