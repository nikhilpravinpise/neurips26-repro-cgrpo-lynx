"""Pure replay logic for the workflow nodes: load replay.json, look an item up, render markdown.

No gradio import and no state: every function takes the loaded replay and an item index, so the same input
always gives the same output (a workflow is a DAG, and the Space serves many visitors at once).
"""
from __future__ import annotations

import json
import os
import re
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List, Optional

import whatif as WI

HERE = Path(__file__).resolve().parent
ARM_ORDER = ("base", "g32", "cgrpo")
SHORT = {"base": "Base", "g32": "Static GRPO G=32", "cgrpo": "C-GRPO"}
MAX_COMPLETION_CHARS = 1500
MIN_AFTER_CHARS = 300
# The eval's own answer pattern (upstream verifier._FINAL_RE): the first "#### <number>" anywhere in the text is the
# extracted answer; everything the model wrote after it is not scored.
ANSWER_RE = re.compile(r"####\s*[-+]?\d[\d,]*(?:\.\d+)?")
LINE_REST_RE = re.compile(r"[^\w\n]*(?=\n|$)")
AFTER_LABEL = "after the scored answer (not scored)"
AFTER_NOTE = ("Only the extracted answer counts: the model kept generating after its answer, "
              "and the text after it is not scored.")


class Replay:
    def __init__(self, data: Dict[str, Any]):
        self.meta: Dict[str, Any] = data["meta"]
        self.items: List[Dict[str, Any]] = data["items"]
        self.n = len(self.items)
        self._calibration: Optional[WI.Calibration] = None

    def whatif_samples(self) -> Optional[List[List[str]]]:
        """The 32 saved eval answers of every item, or None when any item lacks them (smoke sample)."""
        if any(not it.get("budget") for it in self.items):
            return None
        return [it["budget"]["sample_answers"] for it in self.items]

    def calibration(self) -> WI.Calibration:
        """APS scores of the saved eval samples against the gold answers, computed once (alpha-independent)."""
        if self._calibration is None:
            samples = self.whatif_samples()
            assert samples is not None
            self._calibration = WI.Calibration([it["gold"] for it in self.items], samples, self.meta["k_values"])
        return self._calibration

    def arm_available(self, arm: str) -> bool:
        return bool(self.meta["arms"].get(arm, {}).get("available"))


def load_replay(path: Optional[str] = None) -> Replay:
    """CGRPO_REPLAY env var, else replay.json, else replay.sample.json (smoke, illustrative)."""
    candidates = [path or os.environ.get("CGRPO_REPLAY"), HERE / "replay.json", HERE / "replay.sample.json"]
    for c in candidates:
        if c and Path(c).is_file():
            return Replay(json.loads(Path(c).read_text(encoding="utf-8")))
    raise FileNotFoundError("no replay.json or replay.sample.json next to the app")


def as_obj(value: Any) -> Dict[str, Any]:
    """Ports carry JSON as a dict (node to node) or as text; accept both."""
    if isinstance(value, dict):
        return value
    if isinstance(value, str) and value.strip():
        obj = json.loads(value)
        if isinstance(obj, dict):
            return obj
    raise ValueError("this node needs the output of the upstream node; connect it on the canvas")


def get_item(rp: Replay, index: Any) -> Dict[str, Any]:
    try:
        i = int(float(index))
    except (TypeError, ValueError) as exc:
        raise ValueError(f"item index must be a number between 0 and {rp.n - 1}") from exc
    if not 0 <= i < rp.n:
        raise ValueError(f"item index must be between 0 and {rp.n - 1} (this replay has {rp.n} items), got {i}")
    return rp.items[i]


# --------------------------------------------------------------------------------------
# text helpers
# --------------------------------------------------------------------------------------
def banner(rp: Replay) -> str:
    label = rp.meta["label"]
    head = f"**{label}. Not a result.**" if rp.meta.get("illustrative") else f"**{label}.**"
    return f"{head} *Nothing on this page is generated live.*"


def fence(text: str) -> str:
    """A code fence longer than any backtick run in the text, so model output cannot break the layout."""
    longest, run = 0, 0
    for ch in text:
        run = run + 1 if ch == "`" else 0
        longest = max(longest, run)
    f = "`" * max(3, longest + 1)
    return f"{f}\n{text}\n{f}"


def split_scored(text: str) -> tuple[str, str]:
    """(scored, after): the text up to the first "#### <answer>" and the rest, verbatim (scored + after == text).

    The cut falls at the end of the answer, or at the end of its line when only punctuation follows the number.
    A completion without a "#### <number>" (the scorer then takes its last number) is returned whole as scored.
    """
    m = ANSWER_RE.search(text)
    if not m:
        return text, ""
    end = m.end()
    rest = LINE_REST_RE.match(text, end)  # None when real words follow the number on the same line
    if rest:
        end = rest.end()
    return text[:end], text[end:]


def completion_markdown(text: str) -> tuple[str, int]:
    """Card body for a saved completion and the number of characters after the scored answer.

    The stored text is shown verbatim, split in two code blocks; the second is dimmed by the app CSS and labelled
    (class names are set in app.py CSS). Only the display is shortened for very long text, never the stored text.
    """
    scored, after = split_scored(text)
    if not after.strip():
        return fence(clip(text)), 0
    shown_after = after[1:] if after.startswith("\n") else after  # the line break that ends the answer line
    limit = max(MAX_COMPLETION_CHARS - len(scored), MIN_AFTER_CHARS)
    body = (f"{fence(clip(scored))}\n\n"
            f'<div class="cgrpo-after-label">{AFTER_LABEL}</div>\n\n'
            f'<div class="cgrpo-after">\n\n{fence(clip(shown_after, limit))}\n\n</div>')
    return body, len(after)


def clip(text: str, limit: int = MAX_COMPLETION_CHARS) -> str:
    return text if len(text) <= limit else text[:limit] + f"\n[... {len(text) - limit} more characters]"


def verdict_word(reward: Optional[float]) -> str:
    return {1.0: "correct", 0.0: "wrong", -1.0: "degenerate"}.get(
        reward, "not in this export" if reward is None else str(reward))


def num(x: Optional[float], digits: int = 3) -> str:
    return "n/a" if x is None else f"{x:.{digits}f}"


def pct(x: Optional[float]) -> str:
    return "n/a" if x is None else f"{100 * x:.1f}%"


def count(x: Optional[float]) -> str:
    return "n/a" if x is None else f"{int(x):,}"


# --------------------------------------------------------------------------------------
# nodes
# --------------------------------------------------------------------------------------
def node_item(rp: Replay, index: Any) -> tuple[Dict[str, Any], str]:
    it = get_item(rp, index)
    payload = {"i": it["pos"], "item_id": it["item_id"], "test_index": it["test_index"],
               "question": it["question"], "gold": it["gold"], "n_items": rp.n}
    md = (
        f"{banner(rp)}\n\n"
        f"**GSM8K test item {it['pos']} of {rp.n - 1}** (test index {it['test_index']}, id `{it['item_id']}`)\n\n"
        f"> {it['question']}\n\n"
        f"Gold answer: **{it['gold']}**"
    )
    return payload, md


def node_policy(rp: Replay, arm: str, item: Any) -> tuple[Dict[str, Any], str]:
    """One policy's saved output for the item (greedy, T=0, 256 new tokens max)."""
    obj = as_obj(item)
    label = rp.meta["arms"][arm]["label"]
    if not rp.arm_available(arm):
        note = rp.meta["arms"][arm].get("note", "not in this replay")
        return ({"i": obj["i"], "arm": arm, "available": False},
                f"{banner(rp)}\n\n**{label}**\n\nNot available: {note}.")
    rec = rp.items[obj["i"]]["arms"][arm]
    payload = {"i": obj["i"], "arm": arm, "available": True, "answer": rec.get("answer"),
               "correct": rec.get("correct"), "reward": rec.get("reward"), "ave": rec.get("ave"),
               "tokens": rec.get("tokens"), "truncated": rec.get("truncated"),
               "sample_tokens_total": sum(rec["sample_tokens"]) if rec.get("sample_tokens") else None,
               "after_answer_chars": 0}
    text = rec.get("completion")
    after_chars = 0
    if text is not None:
        body, after_chars = completion_markdown(text)
    else:
        body = "*Completion text is not in this export.*"
    lines = [banner(rp), "", f"**{label}** - greedy completion", "", body, ""]
    facts = [f"Extracted answer: **{rec['answer']}**" if rec.get("answer") is not None else None,
             f"Ave@32 on this item: **{num(rec.get('ave'), 3)}**" if rec.get("ave") is not None else None,
             "Hit the 256-token cap" if rec.get("truncated") else None]
    lines.append(" | ".join(f for f in facts if f) or "Per-item fields: correctness and Ave@32 only.")
    if after_chars:
        lines += ["", f"*{AFTER_NOTE}*"]
    payload["after_answer_chars"] = after_chars
    return payload, "\n".join(lines)


def node_budget(rp: Replay, cgrpo: Any) -> tuple[Dict[str, Any], str]:
    """The conformal budget the C-GRPO training loop would spend on this prompt (stopping-rule replay)."""
    obj = as_obj(cgrpo)
    qh = rp.meta["qhats"]
    grid = rp.meta["k_values"]
    k_max = max(grid)
    qtable = "| k | " + " | ".join(str(k) for k in grid) + " |\n|---|" + "---|" * len(grid) + "\n| qhat | " + \
        " | ".join(f"{qh[str(k)]:.3f}" for k in grid) + " |"
    delta = num(rp.meta.get("delta"), 3)
    head = f"{banner(rp)}\n\n**Conformal budget** (calibrated qhat per k, delta {delta})\n\n{qtable}\n"
    b = rp.items[obj["i"]].get("budget")
    if b is None:
        payload = {"i": obj["i"], "available": False}
        miss = "per-sample answers are not in this export, so the per-prompt budget cannot be replayed"
        return payload, head + f"\nNot available for this item: {miss}.\n\n*{rp.meta['stop_rule_note']}*"
    rows = ["| k | distinct answers | set size | decision |", "|---|---|---|---|"]
    for t in b["trace"]:
        rows.append(f"| {t['k']} | {t['distinct']} | {t['set_size']} | {'stop' if t['stop'] else 'continue'} |")
    stopped = bool(b["trace"]) and b["trace"][-1]["stop"]
    if stopped:
        outcome = (f"Stopped at **k = {b['k_consumed']}**: used **{b['k_consumed']} of {k_max}** rollouts "
                   f"({100 * b['saved_vs_static']:.0f}% saved).")
    else:
        outcome = f"No one-answer set at any k up to {k_max}: used **all {k_max} of {k_max}** rollouts."
    hist = Counter(a or "(no answer)" for a in b.get("sample_answers", []))
    if hist:
        top = ", ".join(f"{a} (x{n})" for a, n in hist.most_common(4))
        more = len(hist) - 4
        tail = f", and {more} more" if more > 0 else ""
        outcome += f"\n\nAgreement among all {sum(hist.values())} saved samples: {top}{tail}"
    payload = {"i": obj["i"], "available": True, "k_generated": b["k_generated"], "k_consumed": b["k_consumed"],
               "k_max": k_max, "tokens_used": b.get("tokens_used"), "tokens_static": b.get("tokens_static")}
    md = head + "\n" + "\n".join(rows) + f"\n\n{outcome}\n\n*{rp.meta['stop_rule_note']}*"
    return payload, md


WHATIF_HEAD = "What-if over saved evaluation samples. Not a result and not a verdict number."
WHATIF_NOTE = (
    "How to read it: you set alpha, the conformal miscoverage. For every k the quantile qhat is recomputed at that "
    "alpha from the APS scores of the saved T=1.0 eval samples of the final C-GRPO policy against the gold answers, "
    "calibrating on the other saved items (leave one out; the APS randomisation is seeded with 0 as upstream). Then "
    "the same stopping rule as the budget card is run on this prompt. A larger alpha lowers qhat, so sets shrink and "
    "the rule stops earlier. Training rollouts (T=0.7), where conformal stopping really happened, are not replayed, "
    "and the run's own qhats came from a separate calibration split, so the qhats here differ from the run's. "
    "Nothing on this card feeds the totals, the cost or any verdict.")


def node_whatif(rp: Replay, cgrpo: Any, alpha: Any) -> tuple[Dict[str, Any], str]:
    """Visitor-set alpha: recompute qhat, set sizes and the stopping k over the saved eval samples (no model call)."""
    obj = as_obj(cgrpo)
    a = WI.parse_alpha(alpha)
    head = f"{banner(rp)}\n\n**{WHATIF_HEAD}**\n\nAlpha you set: **{a:g}**"
    saved_delta = rp.meta.get("delta")
    if saved_delta is not None:
        head += f" (the training run used delta {num(saved_delta, 3)})"
    samples = rp.whatif_samples()
    if samples is None:
        return ({"i": obj["i"], "available": False, "alpha": a},
                f"{head}\n\nNot available: per-sample answers are not in this export, nothing to recompute.")
    cal = rp.calibration()
    r = WI.whatif(cal, samples, obj["i"], a)
    saved = {int(k): float(v) for k, v in rp.meta["qhats"].items()}
    rows = ["| k | qhat at your alpha | qhat saved from the run | distinct answers | set size | decision |",
            "|---|---|---|---|---|---|"]
    for t in r["trace"]:
        rows.append(f"| {t['k']} | {t['qhat']:.3f} | {saved[t['k']]:.3f} | {t['distinct']} | {t['set_size']} | "
                    f"{'stop' if t['stop'] else 'continue'} |")
    k_max = r["k_max"]
    if r["stopped"]:
        outcome = f"At alpha {a:g} the rule would stop at **k = {r['k_consumed']}** (of {k_max}) on this prompt."
    else:
        outcome = f"At alpha {a:g} no k up to {k_max} gives a one-answer set: the rule would use **all {k_max}**."
    b = rp.items[obj["i"]].get("budget")
    if b:
        outcome += f" With the run's saved qhats the budget card stops at k = {b['k_consumed']}."
    ks = list(r["counts"])
    dist = ["| stopping k | " + " | ".join(str(k) for k in ks) + " |", "|---|" + "---|" * len(ks),
            "| eval items | " + " | ".join(str(r["counts"][k]) for k in ks) + " |"]
    md = (f"{head}\n\n" + "\n".join(rows) + f"\n\n{outcome}\n\n"
          f"Stopping k over all {r['n_items']} saved eval items at this alpha, as item counts:\n\n"
          + "\n".join(dist) + f"\n\n*{WHATIF_NOTE}*")
    payload = {"i": obj["i"], "available": True, "alpha": a, "qhats": {str(k): v for k, v in r["qhats"].items()},
               "k_consumed": r["k_consumed"], "k_generated": r["k_generated"], "k_max": k_max,
               "stop_counts": {str(k): n for k, n in r["counts"].items()}, "what_if": True}
    return payload, md


def node_verify(rp: Replay, base: Any, g32: Any, cgrpo: Any) -> tuple[Dict[str, Any], str]:
    """Binary reward {1, 0, -1} for each policy's greedy answer against the gold answer."""
    outs = {"base": as_obj(base), "g32": as_obj(g32), "cgrpo": as_obj(cgrpo)}
    i = outs["cgrpo"]["i"]
    gold = rp.items[i]["gold"]
    rows = ["| Policy | Answer | Reward | Verdict |", "|---|---|---|---|"]
    payload: Dict[str, Any] = {"i": i, "gold": gold, "arms": {}}
    for arm in ARM_ORDER:
        o = outs[arm]
        if not o.get("available"):
            rows.append(f"| {SHORT[arm]} | n/a | n/a | not in this replay |")
            payload["arms"][arm] = {"available": False}
            continue
        reward = o.get("reward")
        if reward is None and o.get("correct") is not None:
            reward = float(o["correct"])  # smoke exports keep the correctness flag but no text to test for -1
        rows.append(f"| {SHORT[arm]} | {o.get('answer') if o.get('answer') is not None else 'n/a'} | "
                    f"{'n/a' if reward is None else int(reward)} | {verdict_word(reward)} |")
        payload["arms"][arm] = {"available": True, "reward": reward, "correct": o.get("correct"),
                                "answer": o.get("answer"), "ave": o.get("ave"), "tokens": o.get("tokens"),
                                "sample_tokens_total": o.get("sample_tokens_total")}
    md = (f"{banner(rp)}\n\n**Verifier** - reward set {{1, 0, -1}}: 1 correct, 0 wrong, -1 degenerate. "
          f"Gold answer **{gold}**.\n\n" + "\n".join(rows))
    return payload, md


def node_compare(rp: Replay, verdicts: Any, budget: Any) -> tuple[Dict[str, Any], str]:
    v, b = as_obj(verdicts), as_obj(budget)
    k_max = max(rp.meta["k_values"])
    arms = v["arms"]

    def cell(arm: str, fn) -> str:
        a = arms.get(arm, {})
        return fn(a) if a.get("available") else "n/a"

    spent = {"base": "0 (untrained)", "g32": str(k_max) if arms.get("g32", {}).get("available") else "n/a",
             "cgrpo": f"{b['k_consumed']} (stopped at k={b['k_consumed']})" if b.get("available") else "n/a"}
    rollout_tokens = {
        "base": "0",
        "g32": count(arms.get("g32", {}).get("sample_tokens_total")) if arms.get("g32", {}).get("available") else "n/a",
        "cgrpo": count(b.get("tokens_used")) if b.get("available") else "n/a",
    }
    rows = [
        "| | " + " | ".join(SHORT[a] for a in ARM_ORDER) + " |",
        "|---|" + "---|" * len(ARM_ORDER),
        "| Correct (greedy) | " + " | ".join(
            cell(a, lambda x: "yes" if x.get("reward") == 1.0 else "no") for a in ARM_ORDER) + " |",
        "| Reward {1, 0, -1} | " + " | ".join(
            cell(a, lambda x: "n/a" if x.get("reward") is None else str(int(x["reward"]))) for a in ARM_ORDER) + " |",
        "| Ave@32 on this item | " + " | ".join(cell(a, lambda x: num(x.get("ave"), 3)) for a in ARM_ORDER) + " |",
        f"| Rollouts for this prompt (of {k_max}) | " + " | ".join(spent[a] for a in ARM_ORDER) + " |",
        "| Rollout tokens | " + " | ".join(rollout_tokens[a] for a in ARM_ORDER) + " |",
        "| Answer tokens (greedy) | " + " | ".join(cell(a, lambda x: count(x.get("tokens"))) for a in ARM_ORDER) + " |",
    ]
    tok = rp.meta.get("tokens_source")
    foot = f"Tokens: {tok}." if tok else "Token counts are not in this export."
    payload = {"i": v["i"], "reward": {a: arms.get(a, {}).get("reward") for a in ARM_ORDER},
               "k_consumed": b.get("k_consumed") if b.get("available") else None,
               "k_max": k_max, "tokens_used": b.get("tokens_used"), "tokens_static": b.get("tokens_static"),
               "ave": {a: arms.get(a, {}).get("ave") for a in ARM_ORDER}}
    md = f"{banner(rp)}\n\n**Side by side** on item {v['i']}\n\n" + "\n".join(rows) + f"\n\n*{foot}*"
    return payload, md


def _mean(xs: List[float]) -> Optional[float]:
    return sum(xs) / len(xs) if xs else None


def aggregate(rp: Replay, upto: int) -> Dict[str, Any]:
    """Running figures over replay items 0..upto (inclusive), computed fresh from the saved items."""
    its = rp.items[: upto + 1]
    out: Dict[str, Any] = {"n": len(its), "arms": {}}
    for arm in ARM_ORDER:
        if not rp.arm_available(arm):
            out["arms"][arm] = None
            continue
        recs = [it["arms"][arm] for it in its]
        out["arms"][arm] = {
            "greedy_acc": _mean([float(r["correct"]) for r in recs if r.get("correct") is not None]),
            "ave32": _mean([float(r["ave"]) for r in recs if r.get("ave") is not None]),
        }
    k_max = max(rp.meta["k_values"])
    bs = [it["budget"] for it in its if it.get("budget")]
    if len(bs) == len(its) and bs:
        used = sum(b["k_consumed"] for b in bs)
        out["rollouts"] = {"used": used, "static": k_max * len(its), "saved": 1 - used / (k_max * len(its))}
        tu, ts = sum(b["tokens_used"] for b in bs), sum(b["tokens_static"] for b in bs)
        out["tokens"] = {"used": tu, "static": ts, "saved": (1 - tu / ts) if ts else None}
    else:
        out["rollouts"] = out["tokens"] = None
    return out


def base_eval_note(usd: Optional[float]) -> str:
    return f" Base-model eval, not part of the verdict: ${usd:.2f}." if usd is not None else ""


def cost_line(cost: Dict[str, Any]) -> str:
    """One-verdict cost sentence from the run ledgers of the replay's own run."""
    if cost.get("usd_per_verdict") is not None:
        return (f"Cost per verdict: **${cost['usd_per_verdict']:.2f}** of Modal GPU ledger "
                f"(train and eval, static GRPO and C-GRPO)." + base_eval_note(cost.get("base_eval_usd")))
    n_led = sum(1 for k in cost.get("ledger_usd", {}) if k != "eval_base")
    return (f"Cost so far: ${cost.get('total_usd', 0):.2f} of Modal GPU ledger across {n_led} of 4 verdict runs "
            "(partial; no per-verdict figure until all four are in).")


def nb(text: str) -> str:
    """No-break spaces, so a narrow table cell wraps between values instead of inside "Seed 0"."""
    return text.replace(" ", "\u00a0")


def seeds_markdown(rp: Replay, seeds: List[Dict[str, Any]]) -> List[str]:
    """Verdict and cost of every seed, from the saved verdict and ledger records (nothing typed by hand)."""
    rows = ["| Seed | Verdict | D (pp, 95% CI) | k-bar (95% CI) | Cost per verdict |",
            "|---|---|---|---|---|"]
    for sd in seeds:
        rows.append(
            f"| {nb(sd['label'])} | {sd['verdict']} | "
            f"{num(sd['D_pp'], 2)} ({num(sd['L_D'], 2)} to {num(sd['U_D'], 2)}) | "
            f"{num(sd['k_bar'], 2)} ({num(sd['L_k'], 2)} to {num(sd['U_k'], 2)}) | "
            f"${sd['cost_usd']:.2f} |")
    verdicts = sorted({sd["verdict"] for sd in seeds})
    if len(verdicts) == 1:
        agree = f"The {len(seeds)} seeds agree: {verdicts[0]}."
    else:
        each = ", ".join(f"{sd['label']} {sd['verdict']}" for sd in seeds)
        agree = f"The {len(seeds)} seeds disagree: {each}."
    tot = rp.meta.get("cost_seeds") or {}
    n_test = max(sd["n_items"] for sd in seeds)
    out = [f"**Verdicts over the full {n_test:,}-item test set, one row per seed**", "", *rows, "",
           "D = C-GRPO minus static GRPO (G=32) in Ave@32, percentage points.", "", agree, ""]
    if tot.get("usd_per_verdict") is not None:
        out.append(f"Cost: **${tot['total_usd']:.2f}** of Modal GPU ledger for {tot['verdicts']} verdicts "
                   f"= **${tot['usd_per_verdict']:.2f} per verdict**. Each seed counts the same four runs "
                   "(train and eval, static GRPO and C-GRPO).")
        extra = [f"{sd['label'].lower()} ${sd['base_eval_usd']:.2f}"
                 for sd in seeds if sd.get("base_eval_usd") is not None]
        if extra:
            out.append(f"Base-model eval, not part of any verdict: {', '.join(extra)}.")
    labels = {sd["run_id"]: sd["label"] for sd in seeds}
    run = rp.meta.get("per_item_run")
    if run:
        out += ["", f"Per-item outputs and the rollout replay above: {labels.get(run, run)} only."]
    return out


def node_aggregate(rp: Replay, compare: Any) -> tuple[Dict[str, Any], str]:
    c = as_obj(compare)
    i = c["i"]
    run = aggregate(rp, i)
    full = aggregate(rp, rp.n - 1)
    k_max = max(rp.meta["k_values"])
    rows = ["| Policy | Greedy accuracy | Ave@32 |", "|---|---|---|"]
    for arm in ARM_ORDER:
        a = run["arms"][arm]
        rows.append(f"| {SHORT[arm]} | " + (f"{pct(a['greedy_acc'])} | {pct(a['ave32'])} |" if a else "n/a | n/a |"))
    lines = [banner(rp), "", f"**Running totals** over replay items 0 to {i} ({run['n']} items)", "", *rows, ""]
    if run["rollouts"]:
        r, rf = run["rollouts"], full["rollouts"]
        t, tf = run["tokens"], full["tokens"]
        lines += [
            "| Rule replay | So far | All items |", "|---|---|---|",
            f"| Rollouts, static G={k_max} | {count(r['static'])} | {count(rf['static'])} |",
            f"| Rollouts, C-GRPO rule | {count(r['used'])} | {count(rf['used'])} |",
            f"| Rollouts saved | {pct(r['saved'])} | {pct(rf['saved'])} |",
            f"| Rollout tokens saved | {pct(t['saved'])} | {pct(tf['saved'])} |", "",
        ]
    else:
        lines += ["Rollout savings: not available (per-sample answers are not in this export).", ""]
    run_id = rp.meta.get("per_item_run")
    seed_labels = {sd["run_id"]: sd["label"] for sd in rp.meta.get("seeds") or []}
    whose = f" ({seed_labels.get(run_id, run_id).lower()})" if run_id else ""
    for key, label in (("cgrpo", "C-GRPO"), ("g32", "Static GRPO")):
        tr = rp.meta.get("training", {}).get(key)
        if not tr:
            continue
        kb = tr.get("k_bar_window")
        kmean = tr.get("k_generated_mean_all_steps")
        part = (f"{label} training{whose}, measured: mean generated rollouts per prompt over {tr['steps_logged']} "
                f"logged steps {num(kmean, 2)}")
        part += (f"; k-bar over steps 251-300 {num(kb['k_bar'], 2)} (95% CI {num(kb['L_k'], 2)} to {num(kb['U_k'], 2)})"
                 if kb else f"; k-bar over steps 251-300 not available - {tr.get('k_bar_window_note')}")
        lines.append(part + ".")
    seeds = rp.meta.get("seeds")
    if seeds:
        lines += ["", *seeds_markdown(rp, seeds)]
    else:
        lines += ["", cost_line(rp.meta.get("cost", {}))]
    payload = {"i": i, "running": run}
    return payload, "\n".join(lines)
