"""The screen read back as text, by matching each cell with the stand-in letters.
Where two stand-ins look alike, a space or a letter is read before anything else."""

import font

PIXELS, COLOURS = 0x4000, 0x5800
PREFERRED = " abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
ORDER = [*PREFERRED, *(chr(code) for code in range(32, 128) if chr(code) not in PREFERRED)]
LETTERS = {font.CHARACTERS[(ord(c) - 32) * 8 :][:8]: c for c in reversed(ORDER)}


def cell(memory: bytes, row: int, column: int) -> bytes:
    top = PIXELS + (row // 8) * 0x800 + (row % 8) * 32 + column
    return bytes(memory[top + line * 0x100] for line in range(8))


def text(memory: bytes, row: int) -> str:
    return "".join(LETTERS.get(cell(memory, row, column), "?") for column in range(32)).rstrip()


def colour(memory: bytes, row: int, column: int) -> int:
    return memory[COLOURS + row * 32 + column]
