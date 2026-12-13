"""Write game/land/rays.zf: for every reach the rules can give, the tree of
lines from you to the edge of that reach, as tables sight walks.

    uv run python tools/rays.py

Run it again whenever a reach in rules.zf changes; a test fails until then.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "tests"))

import sight_model
from rules import RULES, TABLES

ROOT = Path(__file__).parent.parent
TARGET = ROOT / "game" / "land" / "rays.zf"
RAISED = 16
ACROSS = 32
PER_LINE = 16

HEAD = """\\ rays: made by tools/rays.py from the reaches in rules.zf; do not edit.
\\
\\ For each reach, the lines from you to every spot round the square of that
\\ reach, cut at the edge of its disc, merged into one tree where lines share
\\ their first steps. A node is a spot of a line, given as its offset from
\\ you, its row and column raised by `raised` so that they fit a byte, and
\\ how many nodes it and those behind it on its lines take. The nodes come
\\ in the order a walk meets them, so passing a node and all behind it is
\\ adding its count.
\\
\\ `choose` makes the tables of one reach the ones the values name.

module rays
  {raised} constant raised

  0 value offsets
  0 value rows
  0 value columns
  0 value counts
  0 value count
"""


def reaches() -> list[int]:
    plain = set(TABLES["reaches"]) | {RULES["reach-beneath"]}
    return sorted(plain | {max(reach, RULES["reach-of-night-eyes"]) for reach in plain})


def tree(distance: int) -> dict:
    root: dict = {}
    for dy, dx in sight_model.edge(distance):
        node = root
        for step in sight_model.offsets(dy, dx, distance):
            node = node.setdefault(step, {})
    return root


def nodes(root: dict) -> list[tuple[int, int, int]]:
    """The tree in the order a walk meets it: (dy, dx, count of it and those behind)."""
    found: list[tuple[int, int, int]] = []

    def visit(step: tuple[int, int], below: dict) -> int:
        at = len(found)
        found.append((*step, 0))
        size = 1 + sum(visit(child, grand) for child, grand in below.items())
        found[at] = (*step, size)
        return size

    for step, below in root.items():
        visit(step, below)
    return found


def table(kind: str, name: str, numbers: list[int]) -> str:
    lines = [" ".join(str(n) for n in numbers[at : at + PER_LINE]) for at in range(0, len(numbers), PER_LINE)]
    return f"  {kind} {name}\n" + "".join(f"    {line}\n" for line in lines) + "  ; bank 0\n"


def tables(distance: int) -> str:
    found = nodes(tree(distance))
    if max(size for _, _, size in found) > 255:
        raise SystemExit(f"reach {distance}: a count does not fit a byte")
    return (
        f"\n  \\ reach {distance}: {len(found)} nodes\n"
        + table("cells:", f"offsets-{distance}", [dy * ACROSS + dx for dy, dx, _ in found])
        + table("bytes:", f"rows-{distance}", [dy + RAISED for dy, _, _ in found])
        + table("bytes:", f"columns-{distance}", [dx + RAISED for _, dx, _ in found])
        + table("bytes:", f"counts-{distance}", [size for _, _, size in found])
    )


def choice(distance: int) -> str:
    return (
        f"    reach {distance} = if\n"
        f"      offsets-{distance} to offsets  rows-{distance} to rows\n"
        f"      columns-{distance} to columns  counts-{distance} to counts\n"
        f"      {len(nodes(tree(distance)))} to count  exit\n"
        f"    then\n"
    )


def source() -> str:
    every = reaches()
    body = "".join(tables(distance) for distance in every)
    pick = "\n  : choose ( reach -- ) \\ tables for one reach\n" + "".join(choice(distance) for distance in every) + "    0 to count\n  ;\nend bank 0\n"
    return HEAD.format(raised=RAISED) + body + pick


if __name__ == "__main__":
    TARGET.write_text(source())
    print(f"{TARGET.relative_to(ROOT)}: reaches {reaches()}")
