"""Compile once and write the game as both a .z80 and a .sna snapshot for
the 128K, as zf80 itself would write each.

    uv run python tools/build.py main.zf salt s

writes salt.z80 and salt.sna; the last argument is the level, s or 2.
"""

import sys
from pathlib import Path

from zf80.cli import STACK_TOP, WRITERS
from zf80.compiler import compile_source
from zf80.instructions import WINDOW
from zf80.levels import LEVELS
from zf80.machines import SPECTRUM_128K


def compiled(source: Path, level: str):
    return compile_source(source.read_text(), level=LEVELS[level], machine=SPECTRUM_128K, path=source)


def snapshot(assembly, form: str) -> bytes:
    return WRITERS[form](
        assembly.image,
        org=assembly.org,
        start=assembly.symbols["start"],
        stack_top=WINDOW if SPECTRUM_128K.is_paged else STACK_TOP,
        machine=SPECTRUM_128K,
        banks=assembly.banks,
    )


def build(source: Path, stem: Path, level: str) -> None:
    assembly = compiled(source, level)
    stem.parent.mkdir(parents=True, exist_ok=True)
    for form in WRITERS:
        stem.with_suffix(f".{form}").write_bytes(snapshot(assembly, form))
    if assembly.moved:
        print(f"{source}: words moved into pages to fit", file=sys.stderr)


if __name__ == "__main__":
    build(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3] if len(sys.argv) > 3 else "s")
