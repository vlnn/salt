"""salt built for the 128K and run in the emulator, with what it left."""

import os
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from functools import cache
from pathlib import Path

import zf80.harness
from zf80.compiler import compile_source
from zf80.harness import Run, floating_bus, run_for, run_image
from zf80.instructions import Assembly
from zf80.levels import LEVELS
from zf80.machines import SPECTRUM_128K

import font

ROOT = Path(__file__).parent.parent
_bare_machine = zf80.harness._machine_with_image


def _machine_with_characters(image: bytes, org: int):
    machine = _bare_machine(image, org)
    machine.set_memory_block(font.AT, font.CHARACTERS)
    return machine


zf80.harness._machine_with_image = _machine_with_characters
MAIN = ROOT / "main.zf"

CELL = 0x10000
LEVEL = os.environ.get("SALT_LEVEL", "s")
PIXELS, COLOURS = 0x4000, 0x5800
COLUMNS, LINES_OF_A_ROW, THIRD = 32, 8, 8

PortInput = Callable[[int], int]


@cache
def built(source: str, level: str = LEVEL) -> Assembly:
    return compile_source(source, level=LEVELS[level], machine=SPECTRUM_128K, path=MAIN)


def address(assembly: Assembly, name: str) -> int:
    return assembly.symbols[f"data:{name}"]


def with_cells(assembly: Assembly, cells: Mapping[str, int]) -> bytes:
    image = bytearray(assembly.image)
    for name, value in cells.items():
        at = address(assembly, name) - assembly.org
        image[at : at + 2] = (value % CELL).to_bytes(2, "little")
    return bytes(image)


@dataclass(frozen=True)
class Ran:
    assembly: Assembly
    run: Run

    @property
    def left(self) -> int:
        return self.run.registers.hl

    @property
    def ticks(self) -> int:
        return self.run.ticks

    def cell(self, name: str) -> int:
        return self.run.word(address(self.assembly, name))

    def bytes_of(self, name: str, count: int) -> bytes:
        at = address(self.assembly, name)
        return self.run.memory[at : at + count]

    def paged_bytes_of(self, name: str, count: int) -> bytes:
        label = f"data:{name}"
        at = self.assembly.symbols[label] - 0xC000
        return self.assembly.banks[self.assembly.pages[label]][at : at + count]

    def colour_at(self, row: int, column: int) -> int:
        return self.run.byte(COLOURS + row * COLUMNS + column)

    def pixels_at(self, row: int, column: int) -> bytes:
        top = PIXELS + (row // THIRD) * 0x800 + (row % THIRD) * COLUMNS + column
        return bytes(self.run.byte(top + line * 0x100) for line in range(LINES_OF_A_ROW))


def ran(
    source: str,
    cells: Mapping[str, int] | None = None,
    level: str = LEVEL,
    port_input: PortInput = floating_bus,
) -> Ran:
    assembly = built(source, level)
    run = run_image(
        with_cells(assembly, cells or {}),
        assembly.org,
        port_input=port_input,
        machine=SPECTRUM_128K,
        banks=assembly.banks,
    )
    return Ran(assembly, run)


def ran_for(
    source: str,
    ticks: int,
    cells: Mapping[str, int] | None = None,
    level: str = LEVEL,
    port_input: PortInput = floating_bus,
) -> Ran:
    assembly = built(source, level)
    run = run_for(
        with_cells(assembly, cells or {}),
        assembly.org,
        ticks,
        port_input=port_input,
        machine=SPECTRUM_128K,
        banks=assembly.banks,
    )
    return Ran(assembly, run)
