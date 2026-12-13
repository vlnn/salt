"""What you see, in plain Python: lines cast to the edge of your reach, as far
as the disc of spots whose distance squared is at most reach² + reach, and no
farther than the zone."""

import model
from rules import RULES, TABLES

OPAQUE = {model.ROCK, model.WALL, model.DOOR}


def reach(watch: int, depth: int, night_eyes: bool = False) -> int:
    base = RULES["reach-beneath"] if depth else TABLES["reaches"][watch]
    return max(base, RULES["reach-of-night-eyes"]) if night_eyes else base


def apart_squared(a: int, b: int) -> int:
    (ar, ac), (br, bc) = divmod(a, model.ZONE_WIDTH), divmod(b, model.ZONE_WIDTH)
    return (ar - br) ** 2 + (ac - bc) ** 2


def within(a: int, b: int, distance: int) -> bool:
    return apart_squared(a, b) <= distance * distance + distance


def offsets(dy: int, dx: int, distance: int) -> list[tuple[int, int]]:
    """Bresenham's steps from you toward (dy, dx), as far as the disc of reach goes."""
    row = column = 0
    run, east = abs(dx), (1 if dx >= 0 else -1)
    rise, south = -abs(dy), (1 if dy >= 0 else -1)
    error, steps = run + rise, []
    for _ in range(max(run, -rise)):
        twice = 2 * error
        if twice >= rise:
            error += rise
            column += east
        if twice <= run:
            error += run
            row += south
        if row * row + column * column > distance * distance + distance:
            break
        steps.append((row, column))
    return steps


def edge(distance: int) -> list[tuple[int, int]]:
    return [
        (dy, dx)
        for dy in range(-distance, distance + 1)
        for dx in range(-distance, distance + 1)
        if max(abs(dy), abs(dx)) == distance
    ]


def seen(terrain: bytes, you: int, distance: int) -> set[int]:
    """Lines from you to every spot round the square of your reach, each as far
    as the edge of the disc, the edge of the zone or the first spot that blocks."""
    row, column = divmod(you, model.ZONE_WIDTH)
    found = {you}
    for dy, dx in edge(distance):
        for y, x in offsets(dy, dx, distance):
            if not (0 <= row + y < model.ZONE_HEIGHT and 0 <= column + x < model.ZONE_WIDTH):
                break
            spot = (row + y) * model.ZONE_WIDTH + column + x
            found.add(spot)
            if terrain[spot] in OPAQUE:
                break
    return found
