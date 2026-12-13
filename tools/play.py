"""Play from a place of your choosing, skipping the title and birth, and show
the screen and the text under the zone afterwards.

    uv run --with pillow python tools/play.py shot.png PLACE KEYS [MUTATIONS]
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "tests"))
sys.path.insert(0, str(Path(__file__).parent))

from machine import MAIN, ran_for
from screen import text
from shot import picture, typed

TICKS_TO_START, TICKS_OF_A_KEY = 2_000_000, 1_500_000
FIRST_TEXT_ROW = 16

START = """
1 value given-place
0 value given-mutations

: main ( -- )
  frames world.dream
  frozen.melt
  factions.begin-standing
  0 to time.clock
  you.born
  given-mutations  kinds.you kinds.mutations kinds.field !
  3 to you.grit  2 to you.ego
  growth.refresh
  growth.most-hp things.you things.hp!
  growth.most-mp things.you things.mp!
  given-place to you.place
  live
  screens.epitaph
;
"""

def played(place: int, keys: str, mutations: int = 0):
    source = MAIN.read_text().replace(": main ( -- )", ": game ( -- )", 1) + START
    ticks = TICKS_TO_START + TICKS_OF_A_KEY * len(keys)
    return ran_for(source, ticks, {"given-place": place, "given-mutations": mutations}, port_input=typed(keys))


if __name__ == "__main__":
    target, place, keys = sys.argv[1], int(sys.argv[2]), sys.argv[3]
    mutations = int(sys.argv[4], 0) if len(sys.argv) > 4 else 0
    after = played(place, keys, mutations)
    picture(after.run.memory).save(target)
    for row in range(FIRST_TEXT_ROW, 24):
        print(text(after.run.memory, row))
    print(
        f"place {after.cell('you.place')} zone {after.cell('world.here')} depth {after.cell('you.depth')} "
        f"ending {after.cell('you.ending')} water {after.cell('you.water')} "
        f"quests {list(after.bytes_of('you.quest-states', 3))} pack {list(after.bytes_of('you.pack', 12))}"
    )
