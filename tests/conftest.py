"""Make cgrpo-repro importable for the C-GRPO tests (no torch, no Modal calls)."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CGRPO = ROOT / "cgrpo-repro"
if str(CGRPO) not in sys.path:
    sys.path.insert(0, str(CGRPO))


def pytest_addoption(parser):
    parser.addoption("--runslow", action="store_true", default=False,
                     help="run tests marked slow (CPU end-to-end smoke of cgrpo_loops.py)")


def pytest_configure(config):
    config.addinivalue_line("markers", "slow: slow end-to-end test, skipped unless --runslow is given")


def pytest_collection_modifyitems(config, items):
    import pytest

    if config.getoption("--runslow"):
        return
    skip = pytest.mark.skip(reason="slow: pass --runslow to run")
    for item in items:
        if "slow" in item.keywords:
            item.add_marker(skip)


# tools/ (results-to-landing-page pipeline) is importable for its tests
_TOOLS = str(ROOT / "tools")
if _TOOLS not in sys.path:
    sys.path.insert(0, _TOOLS)
