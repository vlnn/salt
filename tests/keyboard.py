"""A Spectrum keyboard that holds the keys of a script, a scan of its eight
half rows at a time."""

from collections.abc import Sequence
from dataclasses import dataclass

HALF_ROWS = ("^ZXCV", "ASDFG", "QWERT", "12345", "09876", "POIUY", "\rLKJH", " _MNB")
NOTHING_HELD = 0xFF
READS_OF_A_SCAN = len(HALF_ROWS)

Held = tuple[str, int]


@dataclass
class Keyboard:
    """`script` is the keys held and for how many scans; the last are held for good."""

    script: Sequence[Held]
    reads: int = 0

    def held(self) -> str:
        scan = self.reads // READS_OF_A_SCAN
        for keys, scans in self.script[:-1]:
            if scan < scans:
                return keys
            scan -= scans
        return self.script[-1][0]

    def __call__(self, port: int) -> int:
        held, asked = self.held(), ~(port >> 8) & 0xFF
        self.reads += 1
        return NOTHING_HELD & ~sum(
            1 << bit
            for row, keys in enumerate(HALF_ROWS)
            if asked >> row & 1
            for bit, key in enumerate(keys)
            if key in held
        )


def typing(key: str) -> Keyboard:
    return Keyboard([("", 2), (key, 1)])
