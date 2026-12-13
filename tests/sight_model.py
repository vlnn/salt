"""What you see, in plain Python: lines cast to the edge of your reach, as far
as the disc of spots whose distance squared is at most reach² + reach."""

import model
from rules import RULES, TABLES

OPAQUE = {model.ROCK, model.WALL, model.DOOR}


def reach(watch: int, depth: int, night_eyes: bool = False) -> int:
    base = RULES["reach-beneath"] if depth else TABLES["reaches"][watch]
    return max(base, RULES["reach-of-night-eyes"]) if night_eyes else base


def line(start: int, goal: int) -> list[int]:
    row, column = divmod(start, model.ZONE_WIDTH)
    goal_row, goal_column = divmod(goal, model.ZONE_WIDTH)
    run, east = abs(goal_column - column), (1 if goal_column >= column else -1)
    rise, south = -abs(goal_row - row), (1 if goal_row >= row else -1)
    error, spots = run + rise, []
    for _ in range(max(run, -rise)):
        twice = 2 * error
        if twice >= rise:
            error += rise
            column += east
        if twice <= run:
            error += run
            row += south
        spots.append(row * model.ZONE_WIDTH + column)
    return spots


def apart_squared(a: int, b: int) -> int:
    (ar, ac), (br, bc) = divmod(a, model.ZONE_WIDTH), divmod(b, model.ZONE_WIDTH)
    return (ar - br) ** 2 + (ac - bc) ** 2


def within(a: int, b: int, distance: int) -> bool:
    return apart_squared(a, b) <= distance * distance + distance


def seen(terrain: bytes, you: int, distance: int) -> set[int]:
    row, column = divmod(you, model.ZONE_WIDTH)
    top, bottom = max(row - distance, 0), min(row + distance, model.ZONE_HEIGHT - 1)
    left, right = max(column - distance, 0), min(column + distance, model.ZONE_WIDTH - 1)
    edge = [r * model.ZONE_WIDTH + c for r in (top, bottom) for c in range(left, right + 1)]
    edge += [r * model.ZONE_WIDTH + c for c in (left, right) for r in range(top, bottom + 1)]
    found = {you}
    for goal in edge:
        for spot in line(you, goal):
            if not within(you, spot, distance):
                break
            found.add(spot)
            if terrain[spot] in OPAQUE:
                break
    return found
