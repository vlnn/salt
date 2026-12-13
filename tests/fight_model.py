"""A fight in plain Python: Qud's two steps, on the stats of two kinds."""

from dataclasses import dataclass

import model
from rules import RULES
from things_model import KINDS

GRACE, MIGHT, ARMOUR, DIE, HP, MUTATIONS = 7, 6, 8, 9, 4, 12
QUILLS = 1


@dataclass
class Fighter:
    kind: int
    hp: int

    def stat(self, field: int) -> int:
        return KINDS[self.kind][field]


def damage(dice: model.Dice, striker: Fighter, target: Fighter) -> int:
    total = 0
    for _ in range(RULES["penetrations"]):
        pierce = dice.roll(RULES["penetration-die"]) + 1 + striker.stat(MIGHT)
        if target.stat(ARMOUR) + RULES["penetration-base"] < pierce:
            total += dice.roll(striker.stat(DIE)) + 1
    return total


def blow(dice: model.Dice, striker: Fighter, target: Fighter) -> None:
    aim = dice.roll(RULES["hit-die"]) + 1 + striker.stat(GRACE)
    if aim < RULES["hit-base"] + target.stat(GRACE):
        return
    target.hp = max(target.hp - damage(dice, striker, target), 0)
    if target.hp and target.stat(MUTATIONS) >> QUILLS & 1:
        striker.hp = max(striker.hp - RULES["quill-hurt"], 0)


def fight(seed: int, you: int, foe: int, rounds: int) -> tuple[int, int]:
    """You strike first; each round both strike while both stand."""
    dice = model.Dice(seed)
    a, b = Fighter(you, KINDS[you][HP]), Fighter(foe, KINDS[foe][HP])
    for _ in range(rounds):
        blow(dice, a, b)
        if b.hp == 0 or a.hp == 0:
            break
        blow(dice, b, a)
        if a.hp == 0:
            break
    return a.hp, b.hp
