"""tools/rays.py, for the tests to call."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "tools"))

from rays import TARGET, source  # noqa: E402,F401
