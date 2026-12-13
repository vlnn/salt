"""The numbers of the game, read from the sources so that the model follows them."""

import re
from pathlib import Path

ROOT = Path(__file__).parent.parent
CONSTANT = re.compile(r"^\s*(-?#?[0-9A-Fa-f]+)\s+constant\s+(\S+)", re.MULTILINE)
TABLE = re.compile(r"^\s*bytes:\s+(\S+)((?:\s+-?#?[0-9A-Fa-f]+)+)\s*;", re.MULTILINE)
ROWS = re.compile(r"^\s*bytes:\s+(\S+)\s*\n((?:\s*(?:\\.*)?\n|\s*[-#0-9A-Fa-f][^\n]*\n)+?)\s*;", re.MULTILINE)


def number(text: str) -> int:
    sign, text = (-1, text[1:]) if text.startswith("-") else (1, text)
    return sign * (int(text[1:], 16) if text.startswith("#") else int(text))


def without_comments(text: str) -> str:
    return re.sub(r"\\.*", "", text)


def constants_of(file: str) -> dict[str, int]:
    return {name: number(value) for value, name in CONSTANT.findall((ROOT / file).read_text())}


def tables_of(file: str) -> dict[str, list[int]]:
    text = (ROOT / file).read_text()
    one_line = {name: [number(n) for n in values.split()] for name, values in TABLE.findall(text)}
    many_lines = {
        name: [number(n) for n in without_comments(body).split()] for name, body in ROWS.findall(text)
    }
    return one_line | many_lines


RULES = constants_of("rules.zf")
TABLES = tables_of("rules.zf")
