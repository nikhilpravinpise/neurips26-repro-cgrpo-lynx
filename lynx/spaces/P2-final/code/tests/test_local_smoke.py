"""Slow, $0 CPU smoke of the real stage bodies (no vLLM, no Modal). Run with: pytest -m slow

Uses the pinned model's real tokenizer (downloaded read-only from the Hub into the HF cache) and a tiny
random-weights Qwen2 with the real layer count, so layer indexing and the whole data flow are exercised.
"""

import json
from pathlib import Path

import exit_rule as X
import numpy as np
import protocol as P
import pytest

pytestmark = pytest.mark.slow
PROFILE_VALUE = "env-profile-do-not-record"


@pytest.fixture(scope="module")
def monkeypatch_module():
    with pytest.MonkeyPatch.context() as mp:
        yield mp


@pytest.fixture(scope="module")
def model_dir():
    hub = pytest.importorskip("huggingface_hub")
    try:
        p = hub.snapshot_download(
            P.MODEL_ID,
            revision=P.MODEL_REVISION,
            allow_patterns=["tokenizer.json", "tokenizer_config.json", "config.json", "generation_config.json"],
        )
    except Exception as exc:  # offline machine
        pytest.skip(f"tokenizer files not available: {exc}")
    return Path(p)


@pytest.fixture(scope="module")
def smoke(model_dir, tmp_path_factory, monkeypatch_module):
    monkeypatch_module.setenv("MODAL_PROFILE", PROFILE_VALUE)
    monkeypatch_module.setenv("MODAL_WORKSPACE", PROFILE_VALUE)
    pytest.importorskip("torch")
    pytest.importorskip("transformers")
    import local_smoke as LS

    out = LS.run_smoke(tmp_path_factory.mktemp("smoke"), model_dir, model="tiny", forced="scripted", cap_every=7)
    out["tiny_dir"] = Path(out["rundir"]).parents[1]
    return out


def test_all_stage_bodies_ran_and_ledger_was_charged(smoke):
    for name in ("build", "cot", "eval", "verify"):
        assert smoke["status"][name]["status"] == "ok", (name, smoke["status"][name])
    led = smoke["ledger"]
    assert len(led["entries"]) == 4 and led["spent_usd"] > 0
    assert led["attempts"][0]["attempt"] == 1


def test_build_chunk_events_prefix_and_labels(smoke):
    d = smoke["tiny_dir"] / "data" / "build" / "minimal-seed0-smoke"
    z = np.load(next(d.glob("chunk-*.npz")))
    n = len(z["label"])
    assert n > 100 and z["feats"].shape == (n, 3 * 32)
    assert z["feats"].dtype == np.float32
    # at most 25 events per rollout, in cue order, token positions increasing
    for item in np.unique(z["item_local"]):
        m = z["item_local"] == item
        assert m.sum() <= P.EVENTS_PER_ROLLOUT
        assert (np.diff(z["event"][m]) == 1).all() and (np.diff(z["token_idx"][m]) > 0).all()
    # scripted rule: correct iff the prefix (which EXCLUDES the cue token) holds >= 3 earlier cues == event index >= 3
    assert ((z["event"] >= 3).astype(int) == z["label"]).all()
    assert set(z["is_calib"].tolist()) == {0, 1}
    # groups are per problem
    assert len(np.unique(z["group"])) == len(np.unique(z["item_local"]))


def test_features_equal_an_independent_reforward_at_layers_9_16_28(smoke, model_dir):
    import local_backend as LB
    import torch

    rd = smoke["tiny_dir"]
    d = rd / "data" / "cot" / "gsm8k-seed0-smoke"
    rows = json.loads(next(d.glob("chunk-*.json")).read_text(encoding="utf-8"))
    z = np.load(next(d.glob("chunk-*.npz")))
    model = LB.tiny_qwen2()  # same seed -> same weights as the smoke run
    i = int(z["item_local"][0])
    ids = rows[i]["prompt_ids"] + rows[i]["think_ids"]
    pos = len(rows[i]["prompt_ids"]) + int(z["token_idx"][0])
    with torch.no_grad():
        out = model(input_ids=torch.tensor([ids]), output_hidden_states=True)
    hs = out.hidden_states
    assert len(hs) == P.NUM_LAYERS + 1 == 29
    want = torch.cat([hs[9][0, pos], hs[16][0, pos], hs[28][0, pos]]).float().numpy()
    assert np.array_equal(z["feats"][0], want)
    # index 28 is the model's last_hidden_state, i.e. AFTER the final RMSNorm (the tensor the LM head reads)
    with torch.no_grad():
        last = model.model(input_ids=torch.tensor([ids])).last_hidden_state
    assert torch.equal(hs[28], last)


def test_thresholds_and_replay_match_the_pure_rule(smoke):
    rd = Path(smoke["rundir"])
    cal = np.load(rd / "calib-seed0.npz")
    wrong = cal["logits"][cal["labels"] == 0]
    info = smoke["results"]["probes"]["0"]
    assert info["m0"] == len(wrong)
    for c in P.C_GRID:
        assert info["k"][str(c)] == X.exit_k(len(wrong), c)
        assert info["thr"][str(c)] == X.threshold(wrong, c)
    ev = np.load(rd / "cot_events.npz")
    per_item = json.loads((rd / "per_item.json").read_text(encoding="utf-8"))
    cot_tokens = per_item["cot"]["tokens"]
    for c in P.C_GRID:
        thr = X.threshold(wrong, c)
        for item in range(len(per_item["ids"])):
            m = np.nonzero(ev["item"] == item)[0]
            hit = [r for r in m if ev["logits_seed0"][r] > thr]
            tok = per_item["lynx"][str(c)]["tokens"][item]
            if hit:
                r = hit[0]
                assert tok == ev["exit_think_tokens"][r] + ev["exit_cue_tokens"][r] + ev["exit_ans_tokens"][r]
                assert per_item["lynx"][str(c)]["correct"][item] == bool(ev["exit_correct"][r])
            else:
                assert tok == cot_tokens[item]


def test_cap_case_and_cot_rows(smoke):
    d = smoke["tiny_dir"] / "data" / "cot" / "gsm8k-seed0-smoke"
    rows = json.loads(next(d.glob("chunk-*.json")).read_text(encoding="utf-8"))
    assert any(not r["natural_end"] for r in rows) and any(r["natural_end"] for r in rows)
    for r in rows:
        assert r["tokens"] > r["n_think"]  # thinking + inserted </think> text + answer
        assert r["correct"] is True and r["too_long"] is False  # scripted answer is always right and boxed


def test_deer_rows_graded_from_saved_text_error_rows_wrong_and_trials_counted(smoke):
    r = smoke["results"]["deer_cap_matched"]
    assert r["mean_trial_tokens"] > 0
    per_item = json.loads((Path(smoke["rundir"]) / "per_item.json").read_text(encoding="utf-8"))
    deer = per_item["deer"]
    assert deer["ran"] and len(deer["correct"]) == 20
    assert deer["correct"][3] is False  # error row (final_state == "error") counts wrong
    assert all(t > 0 for t in deer["trial_tokens"])


def test_teacher_forced_streaming_agrees_with_replay_up_to_bf16_noise(smoke):
    """T4 gate (>= 19 of 20): streaming KV-cache decisions on the SAVED ids vs the full re-forward replay.

    bf16 hidden states from a full forward and from a KV-cache forward differ by about one bf16 ulp, which can flip a
    decision whose logit sits within ~0.2 of the threshold (seen on the capped item of this smoke)."""
    v = smoke["verify"]
    assert v["gate"] == "teacher_forced_on_saved_ids" and v["complete"] and v["gate_passed"]
    assert v["checked"] == 20 and v["agree"] >= 19
    for d in v["detail"]:
        assert "first_token_divergence" not in d  # the gate never depends on free decoding
        if not d["agree"]:
            assert abs(d["replay_logit_minus_thr_at_difference"]) < 0.5
    sel = v["selection"]
    assert sel["n_available"] == 20 and sel["short_reason"] is None
    assert sel["n_exiting_picked"] + sel["n_staying_picked"] == 20
    ids = [d["id"] for d in v["detail"]]
    assert ids == sorted(ids)
    # free decode is a disclosed secondary: ForcedModel makes it follow the saved ids, so it agrees where the gate does
    assert v["free_decode_checked"] == 7 and all(d["first_token_divergence"] is None for d in v["free_decode_detail"])


def test_free_decode_divergence_is_disclosed_and_never_affects_the_gate(smoke):
    """A plain model decodes different tokens than the saved ones (as vLLM vs HF does): the gate must not care."""
    v = smoke["verify_source_run"]
    assert v["gate_passed"] and v["checked"] == 20 and v["agree"] >= 19
    assert v["free_decode_checked"] == len(v["free_decode_detail"]) > 0
    assert any(d["first_token_divergence"] is not None for d in v["free_decode_detail"])
    assert v["free_decode_agree"] < v["free_decode_checked"]
    assert [d["agree"] for d in v["detail"]] == [d["agree"] for d in smoke["verify"]["detail"]]


def test_verdict_cli_and_falsify_over_saved_artifacts(smoke, tmp_path):
    import falsify_lynx as F
    import verdict as V

    rd = Path(smoke["rundir"])
    assert V.main([str(rd / "per_item.json"), "--out", str(tmp_path / "v.json")]) == 0
    saved = json.loads((tmp_path / "v.json").read_text(encoding="utf-8"))
    assert saved["verdict"] == smoke["results"]["verdict"]["verdict"]
    assert F.main(["--from-saved", str(rd), "--out", str(tmp_path / "f.json")]) == 0
    out = json.loads((tmp_path / "f.json").read_text(encoding="utf-8"))
    assert set(out["variants"]) == {"primary", "literal_eq12", "class_conditional"}
    assert out["variants"]["primary"]["0.9"]["acc_pp"] == pytest.approx(smoke["results"]["lynx_by_seed"]["0"]["0.9"]["acc"] * 100)


def test_falsify_variants_survive_a_calibration_class_with_no_members(smoke, tmp_path):
    """Found by the real-model smoke: all calibration labels equal -> np.quantile of an empty class crashed."""
    import shutil

    import falsify_lynx as F

    rd = tmp_path / "run"
    shutil.copytree(smoke["rundir"], rd)
    z = np.load(rd / "calib-seed0.npz")
    logits = z["logits"]
    z.close()
    np.savez(rd / "calib-seed0.npz", logits=logits, labels=np.ones(len(logits)))
    out = F.variants(rd)
    # no incorrect cues: the pinned rule and the class-conditional variant have nothing to calibrate against -> never exit
    for name in ("primary", "class_conditional"):
        assert all(v["exit_rate"] == 0.0 for v in out[name].values()), name
    assert set(out) == {"primary", "literal_eq12", "class_conditional"}


def test_no_run_artifact_contains_the_env_profile_and_workspace_is_the_label(smoke):
    rd = Path(smoke["rundir"])
    assert smoke["results"]["protocol"]["workspace"] == "W2"
    for f in smoke["tiny_dir"].rglob("*"):
        if f.is_file() and f.suffix in (".json", ".jsonl", ".txt"):
            assert PROFILE_VALUE not in f.read_text(encoding="utf-8", errors="ignore"), f
    assert PROFILE_VALUE not in json.dumps(smoke["results"]) and (rd / "results.json").exists()


def test_deer_arms_are_distinct_files_with_per_arm_think_stats(smoke):
    r = smoke["results"]
    cm, repo = r["deer_cap_matched"], r["deer_repo_setting"]
    assert cm["rows_file"] != repo["rows_file"] and "cm-smoke" in cm["rows_file"] and "repo-smoke" in repo["rows_file"]
    assert cm["think_cap_tokens"] == 12740 and repo["think_cap_tokens"] == 7800
    for arm in (cm, repo):
        assert 0 < arm["max_think_tokens"] < 7800 and arm["n_rows_at_cap"] == 0 and arm["n_rows"] == 20
    assert r["deer_arms_check"]["distinct_files"] and r["deer_arms_check"]["legitimate"]


def test_verify_replay_under_a_new_run_id_reads_the_source_run(smoke):
    v, v2 = smoke["verify"], smoke["verify_source_run"]
    assert smoke["status"]["verify_source_run"]["status"] == "ok" and smoke["status"]["verify_source_run"]["gate_passed"]
    assert v2["source_run"] == "local-smoke"
    assert [d["replay"] for d in v2["detail"]] == [d["replay"] for d in v["detail"]]
    assert (Path(smoke["rundir"]).parent / "local-smoke-t4" / "verify_replay.json").exists()
