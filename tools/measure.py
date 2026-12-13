"""What each piece of a turn costs on the 128K, in T-states, and what the image takes.

    uv run python tools/measure.py s 2
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "tests"))

from machine import MAIN, built, ran

T_STATES_A_SECOND = 70_908 * 50
PLACES = {"the village": 36912, "dunes, by a hopper": 3730, "canyon": 4 * 512 * 16 + 8 * 32 + 8 * 512 + 10}

SETUP = """
: ready ( -- )
  you.born
  factions.begin-standing
  growth.refresh
  growth.most-hp things.you things.hp!
  view.clear
"""

PIECES = {
    "nothing": "",
    "arrive": "you.arrive",
    "arrive, look": "you.arrive  sight.look",
    "arrive, look, show": "you.arrive  sight.look  view.show",
    "arrive, look, show, show": "you.arrive  sight.look  view.show  view.show",
    "arrive, look, show, status": "you.arrive  sight.look  view.show  status.show",
    "arrive, look, show, minds": "you.arrive  sight.look  view.show  minds.act",
    "arrive, look, show, time": "you.arrive  sight.look  view.show  time.pass",
    "arrive, look, show, turn": "you.arrive  sight.look  view.show  status.show  minds.act  time.pass  sight.look  view.show",
}


def program(body: str) -> str:
    game = MAIN.read_text().replace(": main ( -- )", ": game ( -- )", 1)
    return game + SETUP + "  given-place to you.place\n;\n1 value given-place\n" + f": main ( -- )   ready  {body} ;\n"


def ticks_of(body: str, place: int, level: str) -> int:
    return ran(program(body), {"given-place": place}, level).ticks


def costs(place: int, level: str) -> dict[str, int]:
    took = {name: ticks_of(body, place, level) for name, body in PIECES.items()}
    return {
        "arrive in a zone": took["arrive"] - took["nothing"],
        "look": took["arrive, look"] - took["arrive"],
        "show the zone whole": took["arrive, look, show"] - took["arrive, look"],
        "show with nothing changed": took["arrive, look, show, show"] - took["arrive, look, show"],
        "status": took["arrive, look, show, status"] - took["arrive, look, show"],
        "minds": took["arrive, look, show, minds"] - took["arrive, look, show"],
        "time": took["arrive, look, show, time"] - took["arrive, look, show"],
        "a turn after the first": took["arrive, look, show, turn"] - took["arrive, look, show"],
    }


def sizes(level: str) -> dict[str, int]:
    assembly = built(MAIN.read_text(), level)
    return {"resident": len(assembly.image)} | {
        f"page {page}": len(held) for page, held in sorted(assembly.banks.items())
    }


if __name__ == "__main__":
    for level in sys.argv[1:] or ["s"]:
        print(f"-O{level}")
        for where, place in PLACES.items():
            print(f"  {where}")
            for name, ticks in costs(place, level).items():
                print(f"    {name:30} {ticks:>9,} T  {ticks / T_STATES_A_SECOND:6.3f} s")
        for name, size in sizes(level).items():
            print(f"  {name:32} {size:>9,} bytes")
