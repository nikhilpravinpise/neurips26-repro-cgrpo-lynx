"""Vendored DEER answer grader (MIT, see LICENSE-DEER and UPSTREAM.json).

Files grader.py, parser.py and math_normalization.py are copies of `utils/` at DEER commit
c9dd19fbffa27f841cfe47502d015b63811b4d1b with two patches (../patches/):
  1. grader-vendoring.patch: drops `from utils import *` in parser.py (not importable here, unused).
  2. grader-published.patch: the published diff, drops `parse_latex` and `parse_expr` from
     `symbolic_equal._parse` so that only `latex2sympy` parses (antlr4 4.7.2 cannot run parse_latex).
"""
from .grader import math_equal, symbolic_equal  # noqa: F401
from .parser import strip_string  # noqa: F401
