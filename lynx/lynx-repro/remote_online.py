"""`--verify-replay` / `--eval-policy online`: an independent streaming implementation of the policy.

Primary check (the T4 gate, teacher-forced): feed the SAVED vLLM ids through an HF KV-cache one token at a time; the probe reads
the hidden state of the cue's first sub-token and the decision is taken as soon as the whole-word boundary is known (the token
that contains the character after the cue word). The streaming exit event and consumed thinking tokens are compared with the
replay (full HF re-forward of the same ids): "online LYNX would have done exactly what the replay did on this fixed trace".
At least 19 of 20 items must agree.

Secondary (disclosed, never the gate): free greedy HF decoding on a subset. vLLM and HF bf16 greedy decodes diverge after a
few dozen to a few hundred tokens, after which the trace (and the exit) legitimately differ; the result is recorded as
`free_decode_*` with `first_token_divergence`.
"""

from __future__ import annotations

import json
from typing import Any

import cues as C
import numpy as np
import protocol as P
import remote_common as R
import replay as RP
from probe import TrainedProbe

WINDOW = 12
CHECK_ITEMS = 20  # T4: exactly this many items (all available if fewer)
FREE_DECODE_EVERY = 3  # secondary free-decode check on every 3rd checked item (about 7 of 20)
FREE_DECODE_SLACK = 256  # (ours) free decode may run this many tokens past the saved trace length


def load_probe(path) -> TrainedProbe:
    import torch

    z = torch.load(path, weights_only=False)
    in_dim = int(z["state"]["0.weight"].shape[1])
    return TrainedProbe(z["state"], z["mean"], z["std"], z["activation"], [], in_dim)


def online_decode(
    model,
    tok,
    probe: TrainedProbe,
    thr: float,
    prompt: list[int],
    max_think: int,
    max_events: int,
    forced_ids: list[int] | None = None,
):
    """Returns (event_index or None, thinking tokens consumed, consumed ids).

    forced_ids None: free greedy decoding. Otherwise teacher forcing: the tokens are `forced_ids` (the saved trace) and the
    stream ends with no exit when they run out."""
    import torch

    dev = R.model_device(model)
    end_id, eos = tok.convert_tokens_to_ids(P.THINK_END), tok.eos_token_id
    layers = P.FEATURE_LAYERS
    with torch.no_grad():
        out = model(input_ids=torch.tensor([prompt], device=dev), use_cache=True)
        past, logits = out.past_key_values, out.logits[0, -1]
        pieces: list[str] = []
        feats: dict[int, Any] = {}
        seen: set[int] = set()
        n_events = 0
        gen: list[int] = []
        for t in range(max_think):
            if forced_ids is None:
                nxt = int(logits.argmax())
                if nxt in (end_id, eos):
                    return None, t, gen
            else:
                if t >= len(forced_ids):
                    return None, t, gen
                nxt = int(forced_ids[t])
            gen.append(nxt)
            pieces.append(tok.decode([nxt]))
            out = model(
                input_ids=torch.tensor([[nxt]], device=dev), past_key_values=past, use_cache=True,
                output_hidden_states=True,
            )  # fmt: skip
            past, logits = out.past_key_values, out.logits[0, -1]
            feats[t] = torch.cat([out.hidden_states[layer][0, -1] for layer in layers]).float().cpu().numpy()
            feats.pop(t - 2 * WINDOW, None)
            win = pieces[-WINDOW:]
            base = len(pieces) - len(win)
            text, spans = "".join(win), C.token_spans(win)
            for cue in C.find_cues(text):
                if cue.end >= len(text):
                    continue  # whole-word boundary not known yet
                local = C.char_to_token(spans, cue.start)
                if (local == 0 and base > 0) or base + local in seen:
                    continue
                seen.add(base + local)
                if n_events >= max_events:
                    continue
                event = n_events
                n_events += 1
                logit = float(probe.logits(feats[base + local][None], device=dev)[0])
                if logit > thr:
                    return event, t + 1, gen
    return None, max_think, gen


def verify_body(cfg: dict[str, Any], budget: R.Budget) -> dict[str, Any]:
    import remote_eval as RE

    rd = R.run_dir(cfg["run_id"])  # verify_replay.json goes here
    src = R.run_dir(cfg["source_run"]) if cfg.get("source_run") else rd  # results.json and the probe come from here
    res = json.loads((src / "results.json").read_text(encoding="utf-8"))
    c = P.C_DEFAULT
    thr = float(res["probes"]["0"]["thr"][str(c)])
    probe = load_probe(src / "probe-seed0.pt")
    ev, rows = RE._load_chunks(
        R.VOL / "data" / "cot" / R.tag_for("gsm8k", 0, cfg["smoke"]),
        ["feats", "item_local", "event", "token_idx", "exit_think_tokens"],
    )
    item_idx = ev["item_local"].astype(np.int64)
    lg = probe.logits(ev["feats"], device=R.default_device())
    er = RP.first_exit_rows(item_idx, lg, thr, len(rows))
    online_all = cfg["eval_policy"] == "online"
    want = len(rows) if online_all else CHECK_ITEMS
    sel = RP.select_check_items([r["id"] for r in rows], er >= 0, want)
    pick = sel["indices"]
    tok = R.load_tokenizer()
    model = R.load_hf_model()

    def replay_of(i: int) -> tuple[int | None, int | None]:
        return (int(ev["event"][er[i]]), int(ev["exit_think_tokens"][er[i]])) if er[i] >= 0 else (None, None)

    def margin_at(i: int, ok: bool, want_ev: int | None, got_ev: int | None) -> float | None:
        # replay logit minus threshold at the first event where the two policies differ: bf16 full-forward vs KV-cache flips sit
        # right at the threshold, logic bugs do not
        rows_i = np.nonzero(item_idx == i)[0]
        e = None if ok else (got_ev if got_ev is not None else want_ev)
        return float(lg[rows_i[e]] - thr) if e is not None and e < len(rows_i) else None

    agree, detail, complete = 0, [], True
    for i in pick:  # primary: teacher-forced on the saved ids
        if not budget.ok(60.0):
            complete = False
            break
        r = rows[i]
        want_ev, want_n = replay_of(i)
        got_ev, got_n, _ = online_decode(
            model, tok, probe, thr, r["prompt_ids"], len(r["think_ids"]), cfg["events"], forced_ids=r["think_ids"]
        )
        ok = got_ev == want_ev and (got_ev is None or got_n == want_n)
        agree += int(ok)
        detail.append(
            {
                "id": r["id"], "replay": (want_ev, want_n), "online": (got_ev, got_n), "agree": ok,
                "replay_logit_minus_thr_at_difference": margin_at(i, ok, want_ev, got_ev),
            }
        )  # fmt: skip

    def free_check(i: int, limit: int) -> dict[str, Any]:
        r = rows[i]
        want_ev, want_n = replay_of(i)
        got_ev, got_n, gen = online_decode(model, tok, probe, thr, r["prompt_ids"], limit, cfg["events"])
        saved = r["think_ids"][: len(gen)]
        diverge = next((j for j, (x, y) in enumerate(zip(gen, saved, strict=False)) if x != y), None)
        ok = got_ev == want_ev and (got_ev is None or got_n == want_n)
        return {
            "id": r["id"],
            "replay": (want_ev, want_n),
            "online": (got_ev, got_n),
            "agree": ok,
            "first_token_divergence": diverge,
        }

    # secondary, disclosed, never the gate: free HF greedy decode (every FREE_DECODE_EVERY-th checked item; all of them for
    # --eval-policy online, which is that policy's whole point)
    free: list[dict[str, Any]] = []
    if complete:
        for i in pick if online_all else pick[::FREE_DECODE_EVERY]:
            if not budget.ok(120.0):
                complete = complete and not online_all  # a partial free-decode set is fine for T4, not for --eval-policy online
                break
            free.append(
                free_check(i, P.THINK_CAP if online_all else min(P.THINK_CAP, len(rows[i]["think_ids"]) + FREE_DECODE_SLACK))
            )
    free_agree = sum(d["agree"] for d in free)

    passed = complete and len(detail) == len(pick) > 0 and 20 * agree >= 19 * len(detail)  # >= 19/20, stricter when fewer items
    out = {
        "c": c, "source_run": cfg.get("source_run"), "gate": "teacher_forced_on_saved_ids", "complete": complete,
        "checked": len(detail), "agree": agree, "gate_passed": bool(passed), "selection": sel, "detail": detail,
        "free_decode_checked": len(free), "free_decode_agree": free_agree, "free_decode_detail": free,
    }  # fmt: skip
    (rd / "verify_replay.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    if not complete:
        return {"status": "cap_reached", "checked": len(detail), "agree": agree}
    return {"status": "ok", "checked": len(detail), "agree": agree, "gate_passed": bool(passed),
            "free_decode_checked": len(free), "free_decode_agree": free_agree}  # fmt: skip
