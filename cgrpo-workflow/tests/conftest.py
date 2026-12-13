"""Make cgrpo-workflow modules and the fixture helper importable; cgrpo-repro is found by build_replay itself."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
for p in (HERE.parent, HERE):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))
