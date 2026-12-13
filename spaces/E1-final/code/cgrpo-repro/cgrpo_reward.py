"""Binary reward shared by both arms (PLAN s3.1): 1 correct, 0 wrong, -1 degenerate.

The degenerate rule mirrors upstream train.py (paper Sec. 4.4.2): fewer than 5 non-space
characters, or more than 20 characters with fewer than 8 distinct non-space characters.
The upstream 0.1 partial credit for wrong answers containing '####' is removed (patch 01).

`verify` is injected (upstream verifier.verify_answer bound to the dataset) so this module
stays importable without torch.
"""
from __future__ import annotations

from typing import Callable

REWARD_SET = (1.0, 0.0, -1.0)


def is_degenerate(completion: str) -> bool:
    if len(completion.strip()) < 5:
        return True
    if len(completion) > 20:
        if len(set(completion.replace(" ", ""))) < 8:
            return True
    return False


def binary_reward(completion: str, gold: str, verify: Callable[[str, str], int]) -> float:
    if is_degenerate(completion):
        return -1.0
    r = float(verify(completion, gold))
    assert r in (0.0, 1.0), f"non-binary reward {r!r}"
    return r
