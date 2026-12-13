"""Pins, config-default asserts, reward set, patches, lockfile, hygiene (T3, T7)."""
import importlib.util
import re
import subprocess
from pathlib import Path
from types import SimpleNamespace

import pytest

import cgrpo_loops as CL
import cgrpo_protocol as P
import cgrpo_reward as R

ROOT = Path(__file__).resolve().parents[1]
CG = ROOT / "cgrpo-repro"
UP = CG / "upstream"


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture(scope="module")
def upstream_cfg_cls():
    return _load("upstream_config", UP / "config.py").TrainConfig


@pytest.fixture(scope="module")
def upstream_verifier():
    return _load("upstream_verifier", UP / "verifier.py")


# --- config-default asserts ---------------------------------------------------------------
def test_upstream_defaults_that_differ_from_pins_are_caught(upstream_cfg_cls):
    run = P.build_run_config()
    raw = upstream_cfg_cls()
    # docs/08 s2.4 mismatches: model, n_train, n_cal, k grid. Raw defaults must FAIL the asserts.
    for attr in ("model_key", "n_train", "n_cal", "k_values"):
        assert getattr(raw, attr) != P.expected_trainconfig_values(run)[attr]
    with pytest.raises(AssertionError):
        P.check_trainconfig(raw, run)


def test_build_cfg_satisfies_all_pins(upstream_cfg_cls):
    run = P.build_run_config(seed=3)
    cfg = CL.build_cfg(run, SimpleNamespace(TrainConfig=upstream_cfg_cls))
    P.check_trainconfig(cfg, run)
    assert (cfg.lora_r, cfg.lora_alpha, cfg.lora_dropout) == (16, 32, 0.05)
    assert cfg.lr == 2e-6 and cfg.beta_kl == 0.05 and cfg.batch_size == 4 and cfg.steps == 300
    assert cfg.n_train == 2000 and cfg.n_cal == 200 and cfg.recalibrate_every == 50
    assert tuple(cfg.k_values) == (2, 4, 8, 16, 32) and cfg.max_new_tokens == 256
    assert cfg.model_key == "QWEN2.5-7b" and cfg.auto_delta is True
    assert cfg.temperature == 0.7 and cfg.top_p == 0.9 and cfg.seed == 3
    assert cfg.use_wandb is False


@pytest.mark.parametrize("attr,bad", [("lr", 1e-5), ("steps", 100), ("n_cal", 400), ("beta_kl", 0.1),
                                      ("lora_r", 8), ("k_values", (2, 4, 8, 16)), ("temperature", 1.0)])
def test_each_drifted_pin_trips_the_assert(upstream_cfg_cls, attr, bad):
    run = P.build_run_config()
    cfg = CL.build_cfg(run, SimpleNamespace(TrainConfig=upstream_cfg_cls))
    setattr(cfg, attr, bad)
    with pytest.raises(AssertionError, match=attr):
        P.check_trainconfig(cfg, run)


def test_protocol_constants():
    assert P.UPSTREAM_SHA == "dd4af76dc38a8fbbdc27ab2dc068946b9ede9f05"
    assert P.MODEL_SNAPSHOT_SHA == "a09a35458c702b33eeacc393d103063234e8bc28"
    assert (P.K_MAX, P.EPSILON, P.BASELINE_N_ROLLOUTS) == (32, 0.05, 32)
    assert (P.EVAL_TEMPERATURE, P.EVAL_TOP_P, P.EVAL_AVE_K) == (1.0, 1.0, 32)
    assert P.REWARD_SET == (1.0, 0.0, -1.0)
    assert (P.GPU_STRING, P.CPU_CORES, P.MEMORY_MIB) == ("H100!", 4, 32768)


def test_check_pins_rejects_wrong_values():
    good = {"k_max": 32, "smoke": False, "epsilon": 0.05, "delta_min": 0.05, "delta_max": 0.95,
            "baseline_n_rollouts": 32, "reward_set": R.REWARD_SET, "eval_temperature": 1.0, "eval_top_p": 1.0,
            "model_snapshot_sha": P.MODEL_SNAPSHOT_SHA, "upstream_sha": P.UPSTREAM_SHA}
    P.check_pins(good)
    for k, v in (("epsilon", 0.1), ("baseline_n_rollouts", 16), ("eval_temperature", 0.7),
                 ("reward_set", (1.0, 0.1, 0.0, -1.0)), ("model_snapshot_sha", "abc"), ("k_max", 64)):
        with pytest.raises(AssertionError):
            P.check_pins({**good, k: v})


def test_upstream_conformal_epsilon_defaults_match_pins():
    src = (UP / "conformal.py").read_text(encoding="utf-8")
    assert "safety_margin: float = 0.05" in src
    assert "delta_min: float = 0.05" in src and "delta_max: float = 0.95" in src


# --- smoke scoping ---------------------------------------------------------------------------
def test_pinned_values_cannot_change_outside_smoke():
    for kw in ({"steps": 20}, {"k_max": 8}, {"recalibrate_every": 4}, {"n_cal": 40}, {"n_eval": 50}):
        with pytest.raises(P.ProtocolError):
            P.build_run_config(**kw)


def test_scale_deviation_allows_only_steps():
    r = P.build_run_config(steps=200, scale_deviation=True)
    assert r.steps == 200 and r.scale_deviation is True
    with pytest.raises(P.ProtocolError):
        P.build_run_config(steps=200, k_max=8, scale_deviation=True)


def test_smoke_defaults_and_overrides():
    r = P.build_run_config(smoke=True, steps=10, recalibrate_every=4, k_max=8)
    assert (r.steps, r.n_cal, r.n_eval, r.recalibrate_every, r.k_values) == (10, 40, 50, 4, (2, 4, 8))
    assert r.caps_usd["train-cgrpo"] == 6.50 and r.caps_usd["train-g32"] == 1.00


def test_default_caps_and_cap_override():
    r = P.build_run_config()
    assert r.caps_usd["train-cgrpo"] == 45.0 and r.caps_usd["train-g32"] == 40.0 and r.caps_usd["eval-cgrpo"] == 18.0
    assert P.build_run_config(cap_usd=3.0).caps_usd["train-g32"] == 3.0


def test_kill_hook_requires_smoke():
    with pytest.raises(P.ProtocolError):
        P.build_run_config(kill_at_step=3)
    assert P.build_run_config(smoke=True, kill_at_step=6, steps=10).kill_at_step == 6


def test_run_id_rules():
    with pytest.raises(P.ProtocolError):
        P.build_run_config(stage="prefetch", confirm_gpu_cost=True)  # run id required for Modal stages
    with pytest.raises(P.ProtocolError):
        P.build_run_config(run_id="bad id")
    with pytest.raises(P.ProtocolError):
        P.build_run_config(run_id="my-smoke-run")  # non-smoke run must not look like smoke
    assert P.arm_run_id("R", "train-cgrpo") != P.arm_run_id("R", "eval-cgrpo")


def test_protocol_record_has_s41_fields():
    rec = P.protocol_record(P.build_run_config())
    for k in ("reward_set", "eval_temperature", "baseline_n_rollouts", "delta_mode", "epsilon", "upstream_sha",
              "model_snapshot_sha", "workspace", "k_max", "in_loop_eval", "final_recalibration", "resume_enabled"):
        assert k in rec
    assert rec["reward_set"] == [1.0, 0.0, -1.0] and rec["delta_mode"] == "auto"
    assert rec["final_recalibration"] is False  # disclosed deviation: step-300 recalibration skipped


# --- reward -----------------------------------------------------------------------------------
def test_reward_values_are_only_1_0_minus1(upstream_verifier):
    def verify(c, g):
        return upstream_verifier.verify_answer(c, g, "openai/gsm8k")

    gold = "Some reasoning\n#### 42"
    cases = [
        ("We compute 6*7. #### 42", 1.0),
        ("We compute and get #### 41 as the answer", 0.0),  # wrong answer WITH '####': no partial credit
        ("The answer is 42.", 1.0),
        ("I think the answer is 7 because reasons", 0.0),
        ("", -1.0),
        ("ab", -1.0),
        ("aaaaaaaaaaaaaaaaaaaaaaaaaaaa", -1.0),
        ("So 5 apples plus 7 pears is 12 items. #### 12", 0.0),
    ]
    seen = set()
    for text, want in cases:
        got = R.binary_reward(text, gold, verify)
        assert got == want, text
        seen.add(got)
    assert seen <= set(R.REWARD_SET)


def test_degenerate_rule_boundaries():
    assert R.is_degenerate("abcd") and not R.is_degenerate("abcde")  # < 5 stripped chars
    assert R.is_degenerate("a" * 21)  # > 20 chars, < 8 distinct
    assert not R.is_degenerate("abcdefgh" * 3)  # 8 distinct chars
    assert not R.is_degenerate("a" * 20)  # exactly 20 chars is not checked for diversity


def test_non_binary_verifier_output_is_rejected():
    with pytest.raises(AssertionError):
        R.binary_reward("a perfectly normal answer", "x", lambda c, g: 0.5)


def test_patched_upstream_train_has_no_partial_credit():
    src = (UP / "train.py").read_text(encoding="utf-8")
    assert "r = 0.1" not in src and "Partial credit" not in src
    assert "assert r in (0.0, 1.0)" in src
    assert "r = -1.0  # Strong penalty for degenerate output" in src


def test_patched_eval_uses_t1_sampling():
    src = (UP / "eval_pareto.py").read_text(encoding="utf-8")
    assert "EVAL_TEMPERATURE = 1.0" in src and "EVAL_TOP_P = 1.0" in src
    assert "temperature=EVAL_TEMPERATURE, top_p=EVAL_TOP_P" in src


# --- vendoring, patches, lock, hygiene ----------------------------------------------------------
def test_sha_recorded_and_matches_protocol():
    txt = (UP / "UPSTREAM_SHA.txt").read_text()
    assert P.UPSTREAM_SHA in txt
    assert (UP / "LICENSE").read_text().startswith("MIT License")


@pytest.mark.parametrize("name", ["01-binary-reward.patch", "02-eval-sampling-t1.patch"])
def test_patches_reverse_apply_to_vendored_tree(name):
    r = subprocess.run(["git", "apply", "-R", "--check", "--directory=cgrpo-repro/upstream",
                        f"cgrpo-repro/patches/{name}"], cwd=ROOT, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr


def test_lockfile_pins():
    lock = (CG / "requirements.lock").read_text()
    assert re.search(r"^torch==2\.5\.1\+cu121$", lock, re.M)
    assert re.search(r"^transformers==5\.1\.0$", lock, re.M)
    assert re.search(r"^trackio==0\.46\.0$", lock, re.M)
    for pkg in ("peft==0.18.1", "datasets==4.5.0", "accelerate==1.12.0", "numpy==1.26.4"):
        assert pkg in lock
    head = "\n".join(lock.splitlines()[:3])
    assert "autogenerated by uv" in head and "C:" not in head and "Users" not in head


def _own_files():
    files = [p for p in CG.rglob("*") if p.is_file() and "upstream" not in p.relative_to(CG).parts
             and "__pycache__" not in p.parts and p.suffix in (".py", ".md", ".in", ".lock", ".toml", ".patch")]
    files += [p for p in (ROOT / "tests").glob("*.py")]
    return files


def test_no_em_dash_no_absolute_paths_no_personal_names_in_own_files():
    em = chr(0x2014)
    for p in _own_files():
        if p.suffix == ".patch":
            continue
        text = p.read_text(encoding="utf-8")
        assert em not in text, f"em dash in {p}"
        assert not re.search(r"[A-Za-z]:\\\\?Users", text), f"absolute local path in {p}"
        assert ("Nik" + "hil") not in text, f"personal name in {p}"


def test_eval_cfg_uses_fixed_split_seed_and_passes_pins(upstream_cfg_cls):
    run = P.build_run_config(seed=3)
    cfg = CL.build_cfg(run, SimpleNamespace(TrainConfig=upstream_cfg_cls), for_eval=True)
    assert cfg.seed == P.EVAL_SPLIT_SEED == 0 and cfg.n_eval == P.EVAL_N_ITEMS
    P.check_trainconfig(cfg, CL.replace(run, seed=P.EVAL_SPLIT_SEED))


# --- gate budgets (PLAN s7) ---------------------------------------------------------------------
def _gate_run_cfgs(args):
    import repro_cgrpo as RC

    ns = RC.build_parser().parse_args(args + ["--confirm-gpu-cost", "--run-id", "gate"])
    return RC.config_from_args(ns)


@pytest.mark.parametrize("gate", sorted(P.GATES))
def test_gate_caps_sum_within_budget(gate):
    total = 0.0
    for args in P.GATES[gate]["runs"]:
        run = _gate_run_cfgs(args)
        if run.stage == "all":
            total += sum(run.caps_usd[s] for s in P.ALL_SPLIT)
        else:
            total += run.caps_usd[run.stage]
    assert total <= P.GATES[gate]["budget"] + 1e-9, (gate, total)


def test_smoke_all_profile_fits_t5a():
    run = P.build_run_config(stage="all", smoke=True, confirm_gpu_cost=True, run_id="s")
    assert (run.steps, run.n_cal, run.n_eval) == (2, 8, 8)
    assert sum(run.caps_usd[s] for s in P.ALL_SPLIT) == pytest.approx(1.99)


def test_all_non_smoke_keeps_default_caps():
    run = P.build_run_config(stage="all", confirm_gpu_cost=True, run_id="r")
    assert run.caps_usd["train-g32"] == 40.0 and run.caps_usd["eval-cgrpo"] == 18.0


def test_readme_lists_every_gate_command():
    readme = (CG / "README.md").read_text(encoding="utf-8")
    for gate, spec in P.GATES.items():
        for args in spec["runs"]:
            assert "--cap-usd " + args[args.index("--cap-usd") + 1] in readme, gate
            assert f"--stage {args[1]}" in readme, gate


# --- calibration batch size (disclosed deviation) ---------------------------------------------
def test_calib_batch_default_and_range():
    assert P.build_run_config().calib_batch_size == 16 == P.CALIB_BATCH_DEFAULT
    for bad in (3, 33, 0, -1):
        with pytest.raises(P.ProtocolError):
            P.build_run_config(calib_batch_size=bad)
    for ok in (4, 8, 32):
        assert P.build_run_config(calib_batch_size=ok).calib_batch_size == ok  # allowed outside smoke too


def test_calib_batch_leaves_training_pin_alone_and_is_recorded():
    run = P.build_run_config(calib_batch_size=32)
    assert P.expected_trainconfig_values(run)["batch_size"] == 4
    assert P.protocol_record(run)["calib_batch_size"] == 32
    assert run.as_dict()["calib_batch_size"] == 32


def test_calib_peak_memory_fits_h100_with_margin():
    budget = 0.85 * P.GPU_MEM_GIB
    # every allowed batch as actually run (upstream samples <= 8 sequences per prompt per generate call)
    for bs in range(P.CALIB_BATCH_MIN, P.CALIB_BATCH_MAX + 1):
        assert P.calib_peak_gib(bs) <= budget
    # the 512-sequence reading of the default (16 prompts x 32 rollouts, if there were no chunking)
    assert P.calib_peak_gib(16, seqs_per_prompt=32) <= budget
    assert P.QWEN7B_KV_BYTES_PER_TOKEN == 57344


def test_upstream_sample_chunk_matches_memory_assumption():
    src = (Path(P.__file__).parent / "upstream" / "generation.py").read_text(encoding="utf-8")
    assert f"_SAMPLE_CHUNK = {P.SAMPLE_CHUNK}" in src
