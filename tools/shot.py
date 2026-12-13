"""A picture of the screen after the game has taken some keys.

    uv run --with pillow python tools/shot.py shot.png CCCDDD
"""

import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).parent.parent / "tests"))

from keyboard import Keyboard
from machine import MAIN, ran_for

TICKS_TO_START, TICKS_OF_A_KEY = 3_000_000, 1_500_000
PIXELS, COLOURS = 0x4000, 0x5800
WIDTH, HEIGHT, SCALE = 256, 192, 3
DIM, BRIGHT = 0xCD, 0xFF


def typed(keys: str) -> Keyboard:
    return Keyboard([step for key in keys for step in (("", 1), (key, 1))] + [("", 1)])


def rgb(colour: int, level: int) -> tuple[int, int, int]:
    return (level * (colour >> 1 & 1), level * (colour >> 2 & 1), level * (colour & 1))


def pixel(memory: bytes, x: int, y: int) -> tuple[int, int, int]:
    line = PIXELS + (y >> 6) * 0x800 + (y & 7) * 0x100 + (y >> 3 & 7) * 32 + x // 8
    attr = memory[COLOURS + y // 8 * 32 + x // 8]
    lit = memory[line] >> (7 - x % 8) & 1
    return rgb(attr & 7 if lit else attr >> 3 & 7, BRIGHT if attr & 0x40 else DIM)


def picture(memory: bytes) -> Image.Image:
    image = Image.new("RGB", (WIDTH, HEIGHT))
    image.putdata([pixel(memory, x, y) for y in range(HEIGHT) for x in range(WIDTH)])
    return image.resize((WIDTH * SCALE, HEIGHT * SCALE), Image.NEAREST)


if __name__ == "__main__":
    target, keys = sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else ""
    after = ran_for(MAIN.read_text(), TICKS_TO_START + TICKS_OF_A_KEY * len(keys), port_input=typed(keys))
    picture(after.run.memory).save(target)
    print(f"{target}: you are at place {after.cell('you.place')}, in zone {after.cell('world.here')}")
