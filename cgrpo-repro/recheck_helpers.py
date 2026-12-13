"""Pure helpers for the greedy re-check ablation (no torch, no Modal, no network).

The re-check explains why an independent greedy re-run of the seed-0 C-GRPO adapter scored 73.54 percent
while our Modal eval scored 77.03 percent. Everything here is unit-tested in tests/test_recheck_helpers.py.
"""
from __future__ import annotations

import math
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

IM_END = 151645  # <|im_end|>, tokenizer.eos_token_id for Qwen2.5-Instruct
ENDOFTEXT = 151643  # <|endoftext|>, the tokenizer pad token; also a stop id in generation_config
STOP_IDS = (IM_END, ENDOFTEXT)
MAX_NEW_TOKENS = 256

def trim_generated(new_ids: Sequence[int], eos: int = IM_END) -> List[int]:
    """Generated ids up to and including the first `eos`; everything after is padding fill."""
    ids = list(new_ids)
    if eos in ids:
        return ids[: ids.index(eos) + 1]
    return ids


def first_stop(ids: Sequence[int], stop_ids: Iterable[int] = STOP_IDS) -> Tuple[Optional[int], Optional[int]]:
    """(position, token id) of the first stop id in `ids`, or (None, None)."""
    stops = set(stop_ids)
    for i, t in enumerate(ids):
        if t in stops:
            return i, int(t)
    return None, None


def cut_at_first_stop(ids: Sequence[int], stop_ids: Iterable[int] = STOP_IDS) -> List[int]:
    """Ids with the first stop token and everything after it removed (the 'stop on either id' view)."""
    pos, _ = first_stop(ids, stop_ids)
    return list(ids) if pos is None else list(ids[:pos])


def truncation_flags(ids: Sequence[int]) -> Dict[str, Any]:
    """Truncation accounting for one generation (ids already trimmed with trim_generated).

    no_stop: neither 151645 nor 151643 appears, so generation really ran into max_new_tokens. This is the
        truncation count that matches the independent re-check's own `truncated` field (88.7 percent item-level
        agreement on the 896 shared items; its default generation_config stops on either id) and our eval's
        greedy_trunc proxy (95.5 percent item-level agreement, 432 vs 434 items on the A config).
    missing_im_end: 151645 does not appear in the generated ids. Not a truncation measure on its own: the
        seed-0 adapter never emits 151645 under this prompt (0 of 6,172 generations contain it), it ends clean
        answers with 151643 instead, so this flag is true for every item.
    via_endoftext: the first stop token was 151643 (a clean stop that a 151645-only rule keeps generating past).
    missing_im_end_stop2: the stopped sequence (cut at the first of the two ids) does not end on 151645, that is
        no_stop or via_endoftext. Same caveat as missing_im_end.
    """
    pos, tok = first_stop(ids)
    return {
        "no_stop": pos is None,
        "missing_im_end": IM_END not in ids,
        "via_endoftext": tok == ENDOFTEXT,
        "missing_im_end_stop2": tok != IM_END,
        "first_stop_pos": pos,
        "first_stop_id": tok,
    }


def no_newline_prompt(prompt: str) -> str:
    """The independent re-check's prompt: the upstream prompt without its final newline after 'Answer:'."""
    assert prompt.endswith("Answer:\n"), "unexpected upstream prompt ending"
    return prompt[:-1]


def extract_completion(decoded: str, prompt: str) -> str:
    """Same as cgrpo_loops._extract for one text: strip the prompt prefix when present."""
    return decoded[len(prompt):] if decoded.startswith(prompt) else decoded


def ours_batches(n_items: int, bs: int, shards: int = 2, limit: Optional[int] = None) -> List[List[int]]:
    """Batches of eval positions exactly as cgrpo_loops.eval_shard formed them: shard s holds positions
    p with p % shards == s, consumed in order, bs at a time. `limit` caps items per shard (smoke)."""
    batches: List[List[int]] = []
    for s in range(shards):
        mine = [p for p in range(n_items) if p % shards == s]
        if limit is not None:
            mine = mine[: max(limit // shards, 0)]
        for b0 in range(0, len(mine), bs):
            batches.append(mine[b0:b0 + bs])
    return batches


def test_order_batches(n_items: int, bs: int, limit: Optional[int] = None) -> List[List[int]]:
    """ML Intern style batching: test indices 0..n-1 in order, bs at a time."""
    idx = list(range(n_items if limit is None else min(limit, n_items)))
    return [idx[b0:b0 + bs] for b0 in range(0, len(idx), bs)]


def share(flags: Iterable[bool]) -> Optional[float]:
    xs = [bool(f) for f in flags]
    return (sum(xs) / len(xs)) if xs else None


def summarize_items(items: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Aggregate one config's per-item records."""
    n = len(items)
    out: Dict[str, Any] = {"n_items": n}
    for view in ("full", "stop2", "full_vg", "stop2_vg"):  # *_vg: scored with the verify_gsm8k entry point
        if view.endswith("_vg") and (not items or f"hit_{view}" not in items[0]):
            continue
        k = sum(int(r[f"hit_{view}"]) for r in items)
        out[f"n_correct_{view}"] = k
        out[f"acc_{view}"] = (k / n) if n else None
    out["trunc_no_stop"] = share(r["no_stop"] for r in items)
    out["trunc_missing_im_end"] = share(r["missing_im_end"] for r in items)
    out["via_endoftext"] = share(r["via_endoftext"] for r in items)
    out["trunc_missing_im_end_stop2"] = share(r["missing_im_end_stop2"] for r in items)
    out["n_no_stop"] = sum(bool(r["no_stop"]) for r in items)
    out["n_missing_im_end"] = sum(bool(r["missing_im_end"]) for r in items)
    out["n_via_endoftext"] = sum(bool(r["via_endoftext"]) for r in items)
    return out


def agreement(a: Dict[int, int], b: Dict[int, int]) -> Dict[str, Any]:
    """Per-item correctness agreement of two {test_index: 0/1} maps on their common test indices."""
    keys = sorted(set(a) & set(b))
    both = sum(1 for k in keys if a[k] and b[k])
    only_a = sum(1 for k in keys if a[k] and not b[k])
    only_b = sum(1 for k in keys if b[k] and not a[k])
    neither = sum(1 for k in keys if not a[k] and not b[k])
    n = len(keys)
    return {
        "n_common": n, "both_correct": both, "only_first": only_a, "only_second": only_b,
        "both_wrong": neither, "agree": both + neither,
        "agree_share": ((both + neither) / n) if n else None,
    }


def text_identity(a: Dict[int, str], b: Dict[int, str]) -> Dict[str, Any]:
    """Share of common items whose completions are identical after stripping surrounding whitespace."""
    keys = sorted(set(a) & set(b))
    same = sum(1 for k in keys if a[k].strip() == b[k].strip())
    return {"n_common": len(keys), "n_identical": same, "identical_share": (same / len(keys)) if keys else None}


def mcnemar_exact_p(only_first: int, only_second: int) -> float:
    """Two-sided exact McNemar p-value: binomial(n_discordant, 0.5) tail, doubled and capped at 1."""
    n = only_first + only_second
    if n == 0:
        return 1.0
    k = min(only_first, only_second)
    tail = sum(math.comb(n, i) for i in range(k + 1)) / (2 ** n)
    return min(1.0, 2.0 * tail)


def paired_compare(base: Dict[int, int], other: Dict[int, int], b: int = 10000, seed: int = 1) -> Dict[str, Any]:
    """Paired comparison of two {test_index: 0/1} correctness maps on their COMMON items only.

    delta_pp = accuracy(other) - accuracy(base) in percentage points with a percentile bootstrap interval over
    items (verdict.bootstrap_mean_ci, the same method and B as every interval on the results page), the item-level
    discordant counts and the exact McNemar p-value. The accuracies are on the common items, so maps with different
    key sets are compared on the same items.
    """
    import verdict as V  # lazy: numpy lives there

    keys = sorted(set(base) & set(other))
    if not keys:
        raise ValueError("no common items")
    n = len(keys)
    k_base = sum(1 for k in keys if base[k])
    k_other = sum(1 for k in keys if other[k])
    only_base = sum(1 for k in keys if base[k] and not other[k])
    only_other = sum(1 for k in keys if other[k] and not base[k])
    diff = [100.0 * (int(bool(other[k])) - int(bool(base[k]))) for k in keys]
    mean, lo, hi = V.bootstrap_mean_ci(diff, b=b, seed=seed)
    return {
        "n_common": n, "n_correct_base": k_base, "n_correct_other": k_other,
        "acc_base_pct": 100.0 * k_base / n, "acc_other_pct": 100.0 * k_other / n,
        "delta_pp": mean, "delta_lo": lo, "delta_hi": hi,
        "only_base": only_base, "only_other": only_other, "agree_share": 1.0 - (only_base + only_other) / n,
        "mcnemar_p": mcnemar_exact_p(only_base, only_other),
    }
