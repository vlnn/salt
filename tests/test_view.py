import pytest

import font
import model
import sight_model
import things_model
from machine import ran

WORLD_SEED = 1
SQUARE = 36912
BLANK, DIM, DIM_COLOUR, FIRST_LETTER = 10, 128, 0x01, 16
GLYPHS, LINES_OF_A_GLYPH = 40, 8
SCRIBBLED_ROW, SCRIBBLED_COLUMN, SCRIBBLE = 8, 16, 0xFF

SHOWING = """
include game/show/view.zf

: main ( -- )
  view.clear
  you.zone zone.thaw
  you.settle
  sight.look
  view.show
;
"""

SHOWING_AGAIN = """
include game/show/view.zf

: main ( -- )
  view.clear
  you.zone zone.thaw
  you.settle
  sight.look
  view.show
  #FF 8 16 screen.colour c!
  view.show
;
"""

PLACES = {"the village square": SQUARE, "dunes": model.place_at(3 * 32 + 16, 8), "canyon": model.place_at(8 * 32 + 10, 4 * 16 + 8)}


def faces(place: int) -> bytes:
    zone, you = model.zone_of(place), model.spot_of(place)
    terrain = model.terrains(WORLD_SEED, zone)
    standing = {spot: kind for kind, spot in things_model.dwellers(WORLD_SEED, zone)} | {you: 0}
    seen = sight_model.seen(terrain, you, sight_model.reach(0, 0))
    return bytes(
        (things_model.KINDS[standing[spot]][0] if spot in standing else terrain[spot]) if spot in seen else BLANK
        for spot in range(model.ZONE_SIZE)
    )


def shape_of(after, glyph: int) -> bytes:
    if glyph >= FIRST_LETTER:
        letter = after.paged_bytes_of("view.letters", GLYPHS - FIRST_LETTER)[glyph - FIRST_LETTER]
        return font.CHARACTERS[(letter - 32) * 8 :][:8]
    return after.paged_bytes_of("view.shapes", 11 * LINES_OF_A_GLYPH)[glyph * 8 :][:8]


def colour_of(after, face: int) -> int:
    return DIM_COLOUR if face & DIM else after.paged_bytes_of("view.colours", GLYPHS)[face]


@pytest.mark.parametrize("where", PLACES)
def test_the_view_holds_the_face_of_every_spot(where):
    after = ran(SHOWING, {"world.seed": WORLD_SEED, "you.place": PLACES[where]})

    expected = faces(PLACES[where])
    left = after.bytes_of("view.shown", model.ZONE_SIZE)
    wrong = [spot for spot in range(model.ZONE_SIZE) if left[spot] != expected[spot]]
    assert not wrong, (
        f"in {where} the view should hold what stands on each spot you see, its terrain where nothing "
        f"does, and blank where you see nothing; spots {wrong[:10]} differ"
    )


@pytest.mark.parametrize("where", PLACES)
def test_every_spot_shows_the_shape_and_colour_of_its_face(where):
    after = ran(SHOWING, {"world.seed": WORLD_SEED, "you.place": PLACES[where]})

    shown = after.bytes_of("view.shown", model.ZONE_SIZE)
    wrong = [
        spot
        for spot in range(model.ZONE_SIZE)
        if after.pixels_at(*divmod(spot, 32)) != shape_of(after, shown[spot] & ~DIM)
        or after.colour_at(*divmod(spot, 32)) != colour_of(after, shown[spot])
    ]
    assert not wrong, f"in {where} every spot should show the shape and colour of its face; spots {wrong[:10]} do not"


def test_a_spot_that_did_not_change_is_not_painted_again():
    after = ran(SHOWING_AGAIN, {"world.seed": WORLD_SEED, "you.place": SQUARE})

    left = after.colour_at(SCRIBBLED_ROW, SCRIBBLED_COLUMN)
    assert left == SCRIBBLE, (
        f"showing a zone twice should paint nothing the second time, so a colour scribbled "
        f"on the screen between the two should stay {SCRIBBLE}; it is {left}"
    )
