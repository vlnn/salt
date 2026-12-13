import pytest

import model
import sight_model
import things_model
from keyboard import Keyboard
from machine import ran
from screen import colour, text

WORLD_SEED = 1
SQUARE = 36912
LOG_BOTTOM = 23
SYLLABLES = ["sa", "ka", "mor", "eth", "ven", "dru", "ix", "ul"]
ELDER = 3

LOOKING = """
include main.zf

: main ( -- )
  you.born
  factions.begin-standing
  view.clear
  you.arrive
  sight.look
  view.show
  cursor.look-around
;
"""


def typed(keys: str) -> Keyboard:
    return Keyboard([step for key in keys for step in (("", 1), (key, 1))] + [("", 1)])


def looked(keys: str):
    source = LOOKING.replace("include main.zf", open("main.zf").read().replace(": main ( -- )", ": game ( -- )", 1))
    return ran(source, {"world.seed": WORLD_SEED}, port_input=typed(keys))


def legend_name(kind: int) -> str:
    seed = model.seed_of(WORLD_SEED, kind + 200)
    first, second, third = (SYLLABLES[seed >> shift & 7] for shift in (8, 4, 0))
    return first.capitalize() + second + third


def moved(spot: int, keys: str) -> int:
    for key in keys:
        dx, dy = model.stride(model.heading_of(key))
        row, column = divmod(spot, model.ZONE_WIDTH)
        if 0 <= row + dy < model.ZONE_HEIGHT and 0 <= column + dx < model.ZONE_WIDTH:
            spot = (row + dy) * model.ZONE_WIDTH + column + dx
    return spot


def said(keys: str) -> str:
    return text(looked(keys).run.memory, LOG_BOTTOM)


def test_the_cursor_starts_on_you():
    assert said("L") == "You.", "the cursor should start where you stand and say so"


def test_the_cursor_says_who_stands_under_it():
    elder = next(spot for kind, spot in things_model.dwellers(WORLD_SEED, 65) if kind == ELDER)
    you = model.spot_of(SQUARE)
    keys = "Z" * 2 + "A" * 2
    assert moved(you, keys) == elder, "the keys of this test should take the cursor onto the elder"
    seen = sight_model.seen(model.terrains(WORLD_SEED, 65), you, sight_model.reach(0, 0))

    expected = f"{legend_name(ELDER)}, friendly, a legend" if elder in seen else "You have not seen that."
    assert said(keys + "L") == expected, f"on the elder the cursor should say {expected!r}"


@pytest.mark.parametrize("keys", ["QQQQQQQQ", "DDDDDDDDDDDD", "XXX", "CCCCCCCC"])
def test_the_cursor_names_the_ground_or_what_you_have_not_seen(keys):
    terrain = model.terrains(WORLD_SEED, 65)
    you = model.spot_of(SQUARE)
    spot = moved(you, keys)
    seen = sight_model.seen(terrain, you, sight_model.reach(0, 0))
    standing = {s for _, s in things_model.dwellers(WORLD_SEED, 65)}
    if spot in standing:
        pytest.skip("a dweller stands there")
    names = ["Salt flats", "Rock", "Brine, slow to wade", "Vines", "A wall", "A door", "Rubble", "Glowmoss", "Stairs down", "Stairs up"]

    expected = names[terrain[spot]] if spot in seen else "You have not seen that."
    assert said(keys + "L") == expected, f"after {keys} the cursor should say {expected!r}"


def test_looking_spends_no_turn_and_leaves_the_screen_as_it_was():
    still = looked("L")
    after = looked("DDZZL")

    assert (after.cell("time.clock"), after.cell("you.place")) == (0, SQUARE), (
        "looking around should spend no turn and leave you where you are"
    )
    row, column = divmod(model.spot_of(SQUARE) + 2 + 2 * 32 - 2, 32)
    assert colour(after.run.memory, row, column) == colour(still.run.memory, row, column), (
        "a spot the cursor left should get its own colour back"
    )


def test_space_puts_the_cursor_away_too():
    assert said("D ") != "", "SPACE should put the cursor away, leaving what it said last on the log"
