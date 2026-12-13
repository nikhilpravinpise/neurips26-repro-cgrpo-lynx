"""build_replay.py: fail-closed joins, recomputed correctness, the stopping rule, allowlisted output."""
from __future__ import annotations

import json
from pathlib import Path

import pytest

import build_replay as BR
import fixture_data as F

N = 12
EM_DASH = "—"
DENY_KEYS = {"workspace", "adapter_dir", "model_path", "cap_message"}


@pytest.fixture(scope="module")
def built(tmp_path_factory):
    root = tmp_path_factory.mktemp("fix")
    files = F.write_fixture(root, n_items=N)
    replay = BR.build_replay(
        outputs={a: files[f"{a}_outputs"] for a in BR.ARMS}, cgrpo_train=files["cgrpo_train"],
        g32_train=files["g32_train"], evals={a: files[f"{a}_eval"] for a in BR.ARMS}, n_items=N,
        gsm8k_rows=files["gsm8k_rows"],
    )
    return files, replay


def rebuild(files, **over):
    kw = dict(
        outputs={a: files[f"{a}_outputs"] for a in BR.ARMS}, cgrpo_train=files["cgrpo_train"],
        g32_train=files["g32_train"], evals={a: files[f"{a}_eval"] for a in BR.ARMS}, n_items=N,
        gsm8k_rows=files["gsm8k_rows"],
    )
    kw.update(over)
    return BR.build_replay(**kw)


def rewrite(path: Path, fn):
    recs = [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines() if x.strip()]
    fn(recs)
    out = path.with_name(path.stem + "_mut.jsonl")
    out.write_text("\n".join(json.dumps(r) for r in recs) + "\n", encoding="utf-8")
    return out


def test_shape_and_provenance(built):
    _, r = built
    assert r["meta"]["schema"] == BR.SCHEMA and r["meta"]["n_items"] == N and len(r["items"]) == N
    assert r["meta"]["illustrative"] is False
    assert r["meta"]["label"] == BR.REPLAY_LABEL
    assert [it["pos"] for it in r["items"]] == list(range(N))
    it = r["items"][0]
    assert set(it["arms"]) == set(BR.ARMS) and it["budget"]["sample_answers"]
    c = r["meta"]["cost"]  # four verdict-input stages only: 30 + 25 + 15 + 16; the 14 base eval is kept apart
    assert c["usd_per_verdict"] == 86.0 and c["total_usd"] == 86.0 and c["missing_ledgers"] == []
    assert c["base_eval_usd"] == 14.0 and c["ledger_usd"]["eval_base"] == 14.0
    assert r["meta"]["training"]["cgrpo"]["k_bar_window"]["n_prompts"] == 200


def test_correctness_and_reward_recomputed_from_text(built):
    files, r = built
    raw = {int(json.loads(x)["pos"]): json.loads(x) for x in files["cgrpo_outputs"].read_text().splitlines()}
    for it in r["items"]:
        rec = it["arms"]["cgrpo"]
        assert rec["correct"] == raw[it["pos"]]["greedy"]
        assert rec["reward"] == float(rec["correct"])
        assert rec["n_correct_sampled"] == sum(raw[it["pos"]]["ave_correct"])


def test_degenerate_completion_gets_minus_one(built, tmp_path):
    files, _ = built

    def mut(recs):
        recs[0]["greedy_text"] = "   "
        recs[0]["greedy"] = 0

    out = rewrite(files["base_outputs"], mut)
    r = rebuild(files, outputs={"base": out, "g32": files["g32_outputs"], "cgrpo": files["cgrpo_outputs"]})
    assert r["items"][0]["arms"]["base"]["reward"] == -1.0


def test_stopping_rule_matches_training_logic(built):
    files, _ = built
    from build_replay import Repro, stop_rule

    repro = Repro()
    q = {int(k): v for k, v in F.QHATS.items()}
    ks = [2, 4, 8, 16, 32]
    # two equal answers at k=2 with qhat 1.0: singleton set, stop at 2
    s = stop_rule(repro, ["7", "7"] + ["7"] * 30, q, ks)
    assert (s["k_generated"], s["k_consumed"]) == (2, 2) and s["trace"][-1]["stop"]
    # first two disagree: generate all 32; k=4 [7,8,7,7] p=.75 < qhat .9 -> set {7,8}, continue;
    # k=8 has seven 7s and one 8: .875 >= .85 -> stop at 8
    s = stop_rule(repro, ["7", "8", "7", "7", "7", "7", "7", "7"] + ["7"] * 24, q, ks)
    assert s["k_generated"] == 32 and s["k_consumed"] == 8
    assert [t["k"] for t in s["trace"]] == [2, 4, 8] and [t["stop"] for t in s["trace"]] == [False, False, True]
    assert s["saved_vs_static"] == pytest.approx(0.75)
    # never a singleton: all 32 used
    s = stop_rule(repro, [str(i) for i in range(32)], q, ks)
    assert (s["k_generated"], s["k_consumed"]) == (32, 32) and not s["trace"][-1]["stop"]
    # empty answers are ignored by answer_freqs: no singleton, full budget
    s = stop_rule(repro, [""] * 32, q, ks)
    assert s["k_consumed"] == 32


def test_budget_tokens_use_only_consumed_rollouts(built):
    _, r = built
    for it in r["items"]:
        b = it["budget"]
        tok = it["arms"]["cgrpo"]["sample_tokens"]
        assert b["tokens_used"] == sum(tok[: b["k_consumed"]])
        assert b["tokens_static"] == sum(it["arms"]["g32"]["sample_tokens"])
        assert b["tokens_used"] <= sum(tok)


def test_fails_closed_on_missing_item(built):
    files, _ = built
    out = rewrite(files["g32_outputs"], lambda recs: recs.pop(5))
    with pytest.raises(BR.ReplayError, match="missing positions"):
        rebuild(files, outputs={"base": files["base_outputs"], "g32": out, "cgrpo": files["cgrpo_outputs"]})


def test_fails_closed_on_item_id_mismatch(built):
    files, _ = built
    out = rewrite(files["base_outputs"], lambda recs: recs[3].update(item_id="0003-deadbeef"))
    with pytest.raises(BR.ReplayError, match="item ids differ"):
        rebuild(files, outputs={"base": out, "g32": files["g32_outputs"], "cgrpo": files["cgrpo_outputs"]})


def test_fails_closed_on_wrong_question(built):
    files, _ = built
    rows = list(files["gsm8k_rows"])
    rows[0] = {"question": "a different question", "answer": rows[0]["answer"]}
    with pytest.raises(BR.ReplayError, match="hashes to"):
        rebuild(files, gsm8k_rows=rows)


def test_fails_when_saved_flag_disagrees_with_text(built):
    files, _ = built
    out = rewrite(files["cgrpo_outputs"], lambda recs: recs[2].update(greedy=1 - recs[2]["greedy"]))
    with pytest.raises(BR.ReplayError, match="saved text scores"):
        rebuild(files, outputs={"base": files["base_outputs"], "g32": files["g32_outputs"], "cgrpo": out})


def test_fails_when_saved_hits_disagree_with_samples(built):
    files, _ = built

    def mut(recs):
        recs[1]["ave_correct"][0] = 1 - recs[1]["ave_correct"][0]

    out = rewrite(files["g32_outputs"], mut)
    with pytest.raises(BR.ReplayError, match="ave_correct differs"):
        rebuild(files, outputs={"base": files["base_outputs"], "g32": out, "cgrpo": files["cgrpo_outputs"]})


def test_refuses_results_json_without_text(tmp_path):
    files = F.write_fixture(tmp_path, n_items=4, with_text=False)
    with pytest.raises(BR.ReplayError, match="no greedy_text"):
        BR.build_replay(
            outputs={a: files[f"{a}_outputs"] for a in BR.ARMS}, cgrpo_train=files["cgrpo_train"], n_items=4,
            gsm8k_rows=files["gsm8k_rows"],
        )


def test_requires_final_qhats(built, tmp_path):
    files, _ = built
    rec = json.loads(files["cgrpo_train"].read_text())
    rec["final_qhats"] = {}
    bad = tmp_path / "t.json"
    bad.write_text(json.dumps(rec))
    with pytest.raises(BR.ReplayError, match="final_qhats"):
        rebuild(files, cgrpo_train=bad)


def test_output_has_only_allowlisted_fields_and_no_em_dash(built, tmp_path):
    _, r = built
    paths = BR.write_replay(r, tmp_path)
    text = paths[0].read_text(encoding="utf-8")
    walk = [json.loads(text)]
    keys = set()
    while walk:
        o = walk.pop()
        if isinstance(o, dict):
            keys |= set(o)
            walk += list(o.values())
        elif isinstance(o, list):
            walk += o
    assert not keys & DENY_KEYS, keys & DENY_KEYS
    assert "SHOULD-NOT-LEAK" not in text and "/vol/" not in text
    assert EM_DASH not in text
    lines = paths[1].read_text(encoding="utf-8").splitlines()
    assert len(lines) == N and json.loads(lines[0])["pos"] == 0


def test_output_is_deterministic(built, tmp_path):
    files, r = built
    r2 = rebuild(files)
    assert json.dumps(r, sort_keys=True) == json.dumps(r2, sort_keys=True)


def test_partial_cost_is_not_a_per_verdict_figure(built):
    files, _ = built
    r = rebuild(files, evals={"base": files["base_eval"]})
    c = r["meta"]["cost"]
    assert c["usd_per_verdict"] is None and set(c["missing_ledgers"]) == {"eval_g32", "eval_cgrpo"}


def test_missing_base_eval_does_not_make_the_verdict_cost_partial(built):
    files, _ = built
    r = rebuild(files, evals={"g32": files["g32_eval"], "cgrpo": files["cgrpo_eval"]})
    c = r["meta"]["cost"]
    assert c["missing_ledgers"] == [] and c["usd_per_verdict"] == 86.0 and c["base_eval_usd"] is None


def test_shipped_sample_is_marked_smoke_and_has_no_invented_text():
    path = Path(__file__).resolve().parents[1] / "replay.sample.json"
    d = json.loads(path.read_text(encoding="utf-8"))
    assert d["meta"]["illustrative"] is True and "Smoke data, illustrative" in d["meta"]["label"]
    assert d["meta"]["arms"]["g32"]["available"] is False
    for it in d["items"]:
        assert it["budget"] is None and "g32" not in it["arms"]
        for rec in it["arms"].values():
            assert rec["completion"] is None
    assert EM_DASH not in path.read_text(encoding="utf-8")


# ---- per-seed verdict and cost summary -------------------------------------------------------------------------
FIVE = {"train_cgrpo": 20.0, "train_g32": 40.0, "eval_base": 10.0, "eval_g32": 12.0, "eval_cgrpo": 11.0}


def test_seed_summary_reads_verdict_and_ledgers(tmp_path):
    d = F.write_seed_dir(tmp_path / "s1", "seed1", "FALSIFIED", {k: v for k, v in FIVE.items() if k != "eval_base"},
                         d_pp=-3.6, k_bar=8.9)
    sd = BR.seed_summary(d)
    assert sd["run_id"] == "seed1" and sd["label"] == "Seed 1" and sd["verdict"] == "FALSIFIED"
    assert sd["D_pp"] == -3.6 and sd["k_bar"] == 8.9 and sd["n_items"] == 1319
    assert sd["n_ledgers"] == 4 and sd["cost_usd"] == pytest.approx(83.0) and "eval_base" not in sd["ledger_usd"]
    assert sd["base_eval_usd"] is None


def test_seed_summary_cost_excludes_the_base_eval(tmp_path):
    d = F.write_seed_dir(tmp_path / "s0", "seed0", "INCONCLUSIVE", FIVE)
    sd = BR.seed_summary(d)
    assert sd["n_ledgers"] == 4 and sd["cost_usd"] == pytest.approx(83.0)  # 20 + 40 + 12 + 11, not 93
    assert sd["base_eval_usd"] == 10.0 and sd["ledger_usd"]["eval_base"] == 10.0


def test_seed_summary_needs_the_cgrpo_train_record(tmp_path):
    d = F.write_seed_dir(tmp_path / "s", "seed0", "VERIFIED", {"eval_g32": 1.0})
    with pytest.raises(BR.ReplayError, match="train_cgrpo"):
        BR.seed_summary(d)


def test_add_seed_summaries_totals_and_guards(tmp_path):
    s0 = F.write_seed_dir(tmp_path / "s0", "seed0", "INCONCLUSIVE", FIVE)
    s1 = F.write_seed_dir(tmp_path / "s1", "seed1", "FALSIFIED", {k: v for k, v in FIVE.items() if k != "eval_base"})
    replay = {"meta": {"sources": {"train_cgrpo": {"run_id": "seed0"}}}, "items": []}
    out = BR.add_seed_summaries(replay, [s0, s1])["meta"]
    assert [x["run_id"] for x in out["seeds"]] == ["seed0", "seed1"] and out["per_item_run"] == "seed0"
    assert out["cost_seeds"] == {"verdicts": 2, "total_usd": pytest.approx(83.0 + 83.0),
                                 "usd_per_verdict": pytest.approx(83.0)}  # same four stages for both seeds
    with pytest.raises(BR.ReplayError, match="repeat a run id"):
        BR.add_seed_summaries(replay, [s0, s0])
    with pytest.raises(BR.ReplayError, match="not among the seed folders"):
        BR.add_seed_summaries(replay, [s1])


def test_cli_add_seeds_rewrites_only_meta(built, tmp_path):
    _, r = built
    r = json.loads(json.dumps(r))
    r["meta"]["sources"]["train_cgrpo"]["run_id"] = "seed0"
    BR.write_replay(r, tmp_path)
    s0 = F.write_seed_dir(tmp_path / "s0", "seed0", "INCONCLUSIVE", FIVE)
    s1 = F.write_seed_dir(tmp_path / "s1", "seed1", "FALSIFIED", FIVE)
    assert BR.main(["--add-seeds", str(tmp_path / "replay.json"), "--seed-dir", str(s0), "--seed-dir", str(s1)]) == 0
    after = json.loads((tmp_path / "replay.json").read_text(encoding="utf-8"))
    assert after["items"] == r["items"] and len(after["meta"]["seeds"]) == 2
    assert after["meta"]["cost"] == BR.cost_block(after["meta"]["sources"])  # per-run cost refreshed to the same rule
    lines = (tmp_path / "replay.jsonl").read_text(encoding="utf-8").splitlines()
    assert [json.loads(x) for x in lines] == r["items"]


def test_shipped_replay_seeds_match_the_saved_results():
    root = Path(__file__).resolve().parents[2] / "results"
    replay = json.loads((Path(__file__).resolve().parents[1] / "replay.json").read_text(encoding="utf-8"))
    seeds = replay["meta"].get("seeds")
    assert seeds and len(seeds) == 2 and replay["meta"]["cost_seeds"]["verdicts"] == 2
    own = [sd for sd in seeds if sd["run_id"] == replay["meta"]["per_item_run"]][0]
    assert own["cost_usd"] == pytest.approx(replay["meta"]["cost"]["total_usd"])
    for sd in seeds:
        d = root / sd["run_id"]
        if d.is_dir():  # the results folder is not part of the Space
            assert BR.seed_summary(d) == sd
    assert replay["meta"]["cost_seeds"]["total_usd"] == pytest.approx(sum(sd["cost_usd"] for sd in seeds))
    for sd in seeds:  # one definition for every seed: the four verdict-input runs, base eval kept apart
        four = sum(sd["ledger_usd"][k] for k in BR.VERDICT_STAGES)
        assert sd["n_ledgers"] == 4 and sd["cost_usd"] == pytest.approx(four)
    assert replay["meta"]["cost"]["usd_per_verdict"] == pytest.approx(own["cost_usd"])
