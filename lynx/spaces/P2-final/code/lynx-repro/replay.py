"""Replay of the exit policy on saved greedy traces (pure numpy).

At T=0 the LYNX trajectory equals the base CoT trajectory up to the exit cue, so the policy is
evaluated by scanning each item's saved cue events in order and exiting at the first event whose
probe logit exceeds the threshold. Events must be stored sorted by (item, event).
"""

from __future__ import annotations

import numpy as np


def first_true_rows(item_idx: np.ndarray, mask: np.ndarray, n_items: int) -> np.ndarray:
    """Row index of each item's first event where `mask` is True; -1 where it never is."""
    out = np.full(n_items, -1, dtype=np.int64)
    rows = np.nonzero(np.asarray(mask, dtype=bool))[0]
    if len(rows) == 0:
        return out
    uniq, first = np.unique(np.asarray(item_idx)[rows], return_index=True)
    out[uniq] = rows[first]
    return out


def first_exit_rows(item_idx: np.ndarray, logits: np.ndarray, thr: float, n_items: int) -> np.ndarray:
    """Row index (into the event arrays) of each item's first exiting event; -1 where the item never exits."""
    return first_true_rows(item_idx, np.asarray(logits) > thr, n_items)


def lynx_arm(
    exit_rows: np.ndarray,
    cot_correct: np.ndarray,
    cot_tokens: np.ndarray,
    exit_think_tokens: np.ndarray,
    cue_tokens: np.ndarray,
    ans_tokens: np.ndarray,
    exit_correct: np.ndarray,
) -> dict[str, np.ndarray]:
    """Per-item correctness/tokens of LYNX at one c.

    Arrays indexed by row are (exit_think_tokens, cue_tokens, ans_tokens, exit_correct) over event rows;
    items without an exit take the CoT row unchanged. Exit cost (ours): thinking tokens through the
    lookahead token + inserted answer-cue tokens + forced-answer tokens through the closing brace.
    """
    correct = cot_correct.astype(bool).copy()
    tokens = cot_tokens.astype(np.int64).copy()
    exited = exit_rows >= 0
    r = exit_rows[exited]
    correct[exited] = exit_correct[r].astype(bool)
    tokens[exited] = exit_think_tokens[r] + cue_tokens[r] + ans_tokens[r]
    return {"correct": correct, "tokens": tokens, "exited": exited}


def select_check_items(ids: list[str], exits: np.ndarray, want: int = 20) -> dict:
    """Deterministic items for the T4 check: exactly min(want, n) of them, mixing exiting and non-exiting items.

    `ids[i]` is the item id and `exits[i]` whether the replay exits item i. Items are ordered by id; up to want // 2 non-exiting
    items are taken (their traces run to the end, so they test "never exits"), the rest are exiting, and whichever class runs out
    is backfilled from the other. The result is sorted by id. `short_reason` is None unless fewer than `want` items exist."""
    if want < 1:
        raise ValueError("want must be >= 1")
    order = sorted(range(len(ids)), key=lambda i: ids[i])
    exiting = [i for i in order if exits[i]]
    staying = [i for i in order if not exits[i]]
    n_stay = min(len(staying), want // 2)
    n_exit = min(len(exiting), want - n_stay)
    n_stay = min(len(staying), want - n_exit)
    pick = sorted(exiting[:n_exit] + staying[:n_stay], key=lambda i: ids[i])
    return {
        "indices": pick,
        "n_available": len(ids),
        "n_exiting_available": len(exiting),
        "n_staying_available": len(staying),
        "n_exiting_picked": n_exit,
        "n_staying_picked": n_stay,
        "short_reason": None if len(pick) == want else f"only {len(ids)} items available (wanted {want})",
    }
