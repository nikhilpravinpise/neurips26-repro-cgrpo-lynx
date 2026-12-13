"""$0 local smoke: run the real stage bodies on CPU with stand-in engines (see local_backend.py).

    python lynx-repro/local_smoke.py --model-dir DIR [--model tiny|real] [--forced scripted|hf]

DIR must contain the pinned tokenizer files (and model.safetensors for `--model real`). Everything that does not
need vLLM runs through the same functions the Modal stages call: build-math, cot-eval, DEER row grading,
train-calib-eval (probe training, calibration, exit rule, replay, grading, verdict), the online-vs-replay check,
and falsify_lynx.py over the produced artifacts. Nothing touches Modal or the network (given local files).
"""

from __future__ import annotations

import argparse
import json
import random
import sys
import tempfile
from pathlib import Path
from typing import Any

import falsify_lynx as F
import ledger as L
import local_backend as LB
import protocol as P
import remote_common as R
import remote_eval as RE
import remote_online as RO
import remote_stages as RS


class FakeVolume:
    """Stands in for a Modal Volume (reload/commit are no-ops on a local directory)."""

    def reload(self) -> None:
        pass

    def commit(self) -> None:
        pass


def synthetic_math_items(per_cat_train: int, per_cat_calib: int) -> list[dict[str, Any]]:
    rnd = random.Random(0)
    items = []
    for cat in P.MATH_CATEGORIES:
        for split, n in (("train", per_cat_train), ("calib", per_cat_calib)):
            for _ in range(n):
                a, b = rnd.randint(2, 40), rnd.randint(2, 40)
                items.append(
                    {
                        "id": f"{cat}-train-{len(items)}",
                        "cat": cat,
                        "split": split,
                        "problem": f"Compute {a}+{b}. (#{len(items)})",
                        "gold": str(a + b),
                    }
                )
    return items


def synthetic_gsm_items(n: int) -> list[dict[str, Any]]:
    rnd = random.Random(1)
    out = []
    for i in range(n):
        a, b = rnd.randint(2, 40), rnd.randint(2, 40)
        out.append(
            {
                "id": f"gsm8k-test-{i}",
                "problem": f"Tom has {a} apples and buys {b} more. How many now? (#{i})",
                "gold": str(a + b),
            }
        )
    return out


def write_synthetic_deer_rows(vol: Path, items: list[dict[str, Any]], smoke: bool, arm: str = "cm") -> Path:
    """Rows in the format the patched DEER script writes (text, trial answers, id, final_state)."""
    rnd = random.Random(2)
    d = vol / "data" / "deer" / (arm + ("-smoke" if smoke else ""))
    d.mkdir(parents=True, exist_ok=True)
    bs = chr(92)
    with open(d / "rows.jsonl", "w", encoding="utf-8") as fh:
        for i, it in enumerate(items):
            right = rnd.random() < 0.6
            ans = it["gold"] if right else "-7"
            n_trials = rnd.randint(1, 4)
            text = f"Okay, quick think. {bs}boxed{{99}} is a draft.Wait" + "\n</think>\n\n" + f"The answer is {bs}boxed{{{ans}}}."
            fh.write(
                json.dumps(
                    {
                        "id": it["id"],
                        "question_index": i,
                        "generated_responses": [text],
                        "gold_answer": it["gold"],
                        "too_long": 0,
                        "final_state": "error" if i == 3 else "finished",
                        "trial_answers": [{"text": "42}", "n_tokens": rnd.randint(2, 6)} for _ in range(n_trials)],
                    }
                )
                + "\n"
            )
    return d / "rows.jsonl"


def make_protocol() -> dict[str, Any]:
    """The real runner's protocol record (so tests see exactly what a Modal run would write)."""
    import repro_lynx as RL

    return RL.make_protocol(RL.build_parser().parse_args(["--smoke", "--workspace", "W2"]))


def run_smoke(
    workdir: Path,
    model_dir: Path,
    *,
    model: str = "tiny",
    forced: str = "scripted",
    per_cat: tuple[int, int] = (6, 4),
    n_gsm: int = 20,
    cues_range: tuple[int, int] = (3, 12),
    min_cues: int = 3,
    cap_every: int = 0,
) -> dict[str, Any]:
    import torch
    from transformers import AutoModelForCausalLM

    vol = workdir / "vol"
    vol.mkdir(parents=True, exist_ok=True)
    R.VOL, R.MODEL_DIR = vol, model_dir
    tok = R.load_tokenizer()
    hf = LB.tiny_qwen2() if model == "tiny" else AutoModelForCausalLM.from_pretrained(str(model_dir), dtype=torch.bfloat16).eval()
    math_items = synthetic_math_items(*per_cat)
    gsm_items = synthetic_gsm_items(n_gsm)
    gold = {it["problem"]: it["gold"] for it in [*math_items, *gsm_items]}
    backend = LB.ScriptedBackend(
        hf, tok, gold.__getitem__, forced=forced, cues_range=cues_range, min_cues=min_cues, cap_every=cap_every
    )

    R.make_llm = lambda seed, util: backend
    R.load_hf_model = lambda: hf
    RS._math_items = lambda cfg: math_items
    RS._gsm8k_items = lambda cfg: gsm_items

    cfg: dict[str, Any] = {
        "run_id": "local-smoke", "cap_usd": 3.5, "seed": 0, "subset": "minimal", "smoke": True, "events": P.EVENTS_PER_ROLLOUT,
        "c_values": list(P.C_GRID), "shards": 1, "eval_policy": "replay", "build_subset": "minimal", "protocol": make_protocol(),
    }  # fmt: skip
    led = L.Ledger(cfg["run_id"], cfg["cap_usd"])
    cfg["attempt"] = led.start_attempt(P.MAX_ATTEMPTS, "local")
    R.save_ledger_header(led)
    volume = FakeVolume()
    status: dict[str, Any] = {}
    status["build"] = R.run_stage_body(cfg, "build-math", L.CPU_STAGE, lambda b: RS.build_math_body(cfg, 0, b), volume)
    status["cot"] = R.run_stage_body(cfg, "cot-eval", L.CPU_STAGE, lambda b: RS.cot_eval_body(cfg, 0, b), volume)
    write_synthetic_deer_rows(vol, gsm_items, True, "cm")
    write_synthetic_deer_rows(vol, gsm_items, True, "repo")
    status["eval"] = R.run_stage_body(cfg, "train-calib-eval", L.CPU_STAGE, lambda b: RE.train_calib_eval_body(cfg, b), volume)

    rd = vol / "runs" / cfg["run_id"]
    # online-vs-replay: same hidden states and KV cache, argmax forced to the saved trace
    ev, rows = RE._load_chunks(
        vol / "data" / "cot" / R.tag_for("gsm8k", 0, True), ["feats", "item_local", "event", "token_idx", "exit_think_tokens"]
    )
    end_id = tok.convert_tokens_to_ids(P.THINK_END)
    scripts = {tuple(r["prompt_ids"]): [*r["think_ids"], end_id] for r in rows}
    R.load_hf_model = lambda: LB.ForcedModel(hf, scripts)
    status["verify"] = R.run_stage_body(cfg, "verify-replay", L.CPU_STAGE, lambda b: RO.verify_body(cfg, b), volume)
    R.load_hf_model = lambda: hf  # plain model: free decode now diverges from the saved ids, as vLLM vs HF does on a GPU
    # T4-L shape: a fresh run id (own ledger) that reads the probe and results of the earlier run
    cfg2 = {**cfg, "run_id": "local-smoke-t4", "cap_usd": 1.0, "source_run": cfg["run_id"]}
    led2 = L.Ledger(cfg2["run_id"], cfg2["cap_usd"])
    cfg2["attempt"] = led2.start_attempt(P.MAX_ATTEMPTS, "local")
    R.save_ledger_header(led2)
    status["verify_source_run"] = R.run_stage_body(cfg2, "verify-replay", L.CPU_STAGE, lambda b: RO.verify_body(cfg2, b), volume)
    out = {
        "status": status,
        "results": json.loads((rd / "results.json").read_text(encoding="utf-8")),
        "falsify": F.variants(rd),
        "ledger": R.load_ledger(cfg["run_id"]).to_dict(),
    }
    if (rd / "verify_replay.json").exists():
        out["verify"] = json.loads((rd / "verify_replay.json").read_text(encoding="utf-8"))
    t4 = vol / "runs" / cfg2["run_id"] / "verify_replay.json"
    out["verify_source_run"] = json.loads(t4.read_text(encoding="utf-8"))
    out["rundir"] = str(rd)
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--model-dir", required=True)
    ap.add_argument("--model", choices=("tiny", "real"), default="tiny")
    ap.add_argument("--forced", choices=("scripted", "hf"), default="scripted")
    ap.add_argument("--per-cat", type=int, nargs=2, default=(6, 4), metavar=("TRAIN", "CALIB"))
    ap.add_argument("--gsm", type=int, default=20)
    ap.add_argument("--cues", type=int, nargs=2, default=(3, 12), metavar=("LO", "HI"))
    ap.add_argument("--out", default=None)
    args = ap.parse_args(argv)
    with tempfile.TemporaryDirectory() as td:
        res = run_smoke(
            Path(td),
            Path(args.model_dir),
            model=args.model,
            forced=args.forced,
            per_cat=tuple(args.per_cat),
            n_gsm=args.gsm,
            cues_range=tuple(args.cues),
        )
    text = json.dumps(res, indent=2, default=str)
    if args.out:
        Path(args.out).write_text(text, encoding="utf-8")
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
