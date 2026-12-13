import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).parent.parent
SMALL = """
create seen 1 allot
: main ( -- )   7 seen c! ;
: kept ( -- )   1 seen c! ; bank 3
"""


@pytest.fixture(scope="module")
def built(tmp_path_factory):
    folder = tmp_path_factory.mktemp("build")
    source = folder / "small.zf"
    source.write_text(SMALL)
    subprocess.run([sys.executable, ROOT / "tools" / "build.py", source, folder / "out", "s"], check=True)
    for form in ("z80", "sna"):
        target = folder / f"by-zf80.{form}"
        subprocess.run(
            [Path(sys.executable).parent / "zf80", source, "--machine", "128k", "-Os", "-o", target], check=True
        )
    return folder


@pytest.mark.parametrize("form", ["z80", "sna"])
def test_one_build_writes_each_snapshot_as_zf80_itself_does(built, form):
    ours = (built / f"out.{form}").read_bytes()
    theirs = (built / f"by-zf80.{form}").read_bytes()

    assert ours == theirs, f"the .{form} snapshot from tools/build.py should be byte for byte what zf80 writes"
