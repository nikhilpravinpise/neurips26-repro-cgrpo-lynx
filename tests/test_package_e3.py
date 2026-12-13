"""tools/package_e3.py: staging layout, adapter config rewrite, cards, refusals (no Modal, no upload)."""
import json
import shutil

import pytest

import build_results as B
import e1_common as C
import e1_fixtures as FX
import package_e3 as PK

RID = "v"


@pytest.fixture(scope="module")
def env(tmp_path_factory):
    base = tmp_path_factory.mktemp("e3")
    FX.make_run(base / "results", RID, "low", 0.02)
    assert B.main(["--run-id", RID, "--results-dir", str(base / "results"), "--out", str(base / "e1"),
                   "--no-figures", "--no-html"]) == 0
    deny = base / "deny.txt"
    deny.write_text("zq-fixture-secret-term\n", encoding="utf-8")
    return base, base / "e1" / "paper_vs_ours.json", deny


def run(env, tmp_path, vol, *extra, out_name="e3"):
    base, pj, deny = env
    out = tmp_path / out_name
    rc = PK.main(["--run-id", RID, "--volume-dir", str(vol), "--out", str(out), "--paper-json", str(pj),
                  "--denylist", str(deny), *extra])
    return rc, out


def test_stages_both_adapters_cards_and_dataset(env, tmp_path, capsys):
    vol = FX.make_volume(tmp_path / "vol", RID)
    rc, out = run(env, tmp_path, vol)
    assert rc == 0, capsys.readouterr().out
    for arm, folder in (("cgrpo", "cgrpo"), ("g32", "grpo-g32")):
        d = out / "model" / folder
        assert (d / "adapter_model.safetensors").is_file() and (d / "README.md").is_file()
        cfg = json.loads((d / "adapter_config.json").read_text(encoding="utf-8"))
        assert cfg["base_model_name_or_path"] == "Qwen/Qwen2.5-7B-Instruct"  # container path removed
        assert cfg["revision"] == "a09a35458c702b33eeacc393d103063234e8bc28"
        assert cfg["r"] == 16
        assert (out / "dataset" / "eval" / arm / "outputs.jsonl").is_file()
        assert (out / "dataset" / "eval" / arm / "results_eval.json").is_file()
        assert (out / "dataset" / "train" / arm / "metrics.jsonl").is_file()
        assert (out / "dataset" / "ledger" / f"train-{arm}" / "c1.json").is_file()
    assert "peft stub" not in (out / "model" / "cgrpo" / "README.md").read_text(encoding="utf-8")
    assert (out / "model" / "README.md").is_file() and (out / "dataset" / "README.md").is_file()
    assert (out / "dataset" / "paper_vs_ours.json").is_file()
    assert "staged" in capsys.readouterr().out


def test_cards_carry_base_pins_numbers_and_license(env, tmp_path):
    vol = FX.make_volume(tmp_path / "vol", RID)
    rc, out = run(env, tmp_path, vol)
    assert rc == 0
    p = json.loads(env[1].read_text(encoding="utf-8"))
    root = (out / "model" / "README.md").read_text(encoding="utf-8")
    assert "Qwen/Qwen2.5-7B-Instruct" in root and "a09a35458c702b33eeacc393d103063234e8bc28" in root
    assert "license: apache-2.0" in root and "base_model: Qwen/Qwen2.5-7B-Instruct" in root
    assert p["display"][f"runs.{RID}.arms.cgrpo.eval.ave32_pct"] in root
    assert "Honest scale" in root and "Limitations" in root and "## License" in root
    assert "snapshot_download" in root and 'allow_patterns=["cgrpo/*"]' in root
    card = (out / "model" / "grpo-g32" / "README.md").read_text(encoding="utf-8")
    assert "static GRPO, G=32" in card and p["display"][f"runs.{RID}.arms.g32.eval.ave32_pct"] in card
    ds = (out / "dataset" / "README.md").read_text(encoding="utf-8")
    assert "config_name: eval_cgrpo" in ds and "eval/cgrpo/outputs.jsonl" in ds
    assert "What is not saved" in ds and "Training rollout texts" in ds


def test_qhat_table_is_derived_from_step_logs(env, tmp_path):
    vol = FX.make_volume(tmp_path / "vol", RID, steps=120)
    rc, out = run(env, tmp_path, vol)
    assert rc == 0
    tab = json.loads((out / "dataset" / "calibration" / "cgrpo" / "qhats.json").read_text(encoding="utf-8"))
    steps = [r["valid_from_step"] for r in tab["thresholds_by_step"]]
    assert steps == [1, 50, 100]  # initial thresholds, then each recalibration (fixture changes every 50 steps)
    assert tab["final_qhats"]
    assert not (out / "dataset" / "calibration" / "g32").exists()


def test_arms_may_come_from_different_volumes(env, tmp_path):
    base, pj, deny = env
    v1 = FX.make_volume(tmp_path / "v1", RID, arms={"cgrpo": True, "g32": False})
    v2 = FX.make_volume(tmp_path / "v2", RID, arms={"cgrpo": False, "g32": True})
    out = tmp_path / "e3"
    rc = PK.main(["--run-id", RID, "--volume-dir", str(v1), "--volume-dir", str(v2), "--out", str(out),
                  "--paper-json", str(pj), "--denylist", str(deny)])
    assert rc == 0 and (out / "model" / "cgrpo").is_dir() and (out / "model" / "grpo-g32").is_dir()


def test_smoke_results_are_refused(env, tmp_path):
    vol = FX.make_volume(tmp_path / "vol", RID, smoke=True)
    rc, out = run(env, tmp_path, vol)
    assert rc == 2 and not out.exists()


def test_capped_adapter_is_refused_unless_partial_and_then_skipped(env, tmp_path):
    vol = FX.make_volume(tmp_path / "vol", RID, arms={"cgrpo": True, "g32": False}, capped=True)
    rc, out = run(env, tmp_path, vol)
    assert rc == 2
    vol2 = FX.make_volume(tmp_path / "vol2", RID, arms={"cgrpo": True, "g32": False})
    FX.make_volume(tmp_path / "vol2", RID, arms={"g32": True}, capped=True)
    rc, out = run(env, tmp_path, vol2, "--allow-partial", out_name="e3b")
    assert rc == 0
    assert (out / "model" / "cgrpo").is_dir() and not (out / "model" / "grpo-g32").exists()
    assert "none staged" not in (out / "model" / "README.md").read_text(encoding="utf-8")


def test_no_adapter_at_all_is_an_error(env, tmp_path):
    (tmp_path / "vol" / "runs").mkdir(parents=True)
    rc, out = run(env, tmp_path, tmp_path / "vol", "--allow-partial")
    assert rc == 2


def test_denylist_hit_in_outputs_fails_the_staging(env, tmp_path, capsys):
    vol = FX.make_volume(tmp_path / "vol", RID)
    f = vol / "eval" / f"{RID}-eval-cgrpo" / "outputs.jsonl"
    f.write_text(f.read_text(encoding="utf-8") + json.dumps({"samples": ["ZQ-fixture-secret-term"]}) + "\n",
                 encoding="utf-8")
    rc, out = run(env, tmp_path, vol)
    cap = capsys.readouterr().out
    assert rc == 1 and "denylist entry #1" in cap and "zq-fixture-secret-term" not in cap.lower()


def test_em_dash_in_model_outputs_is_data_not_a_finding(env, tmp_path):
    vol = FX.make_volume(tmp_path / "vol", RID)
    f = vol / "eval" / f"{RID}-eval-cgrpo" / "outputs.jsonl"
    f.write_text(f.read_text(encoding="utf-8") + json.dumps({"samples": [f"a {C.EM_DASH} b"]}, ensure_ascii=False)
                 + "\n", encoding="utf-8")
    rc, _ = run(env, tmp_path, vol)
    assert rc == 0


def test_number_not_in_paper_json_fails_the_card_check(env, tmp_path, monkeypatch):
    # a card template with a hand-typed number must be caught by the same checker
    tdir = tmp_path / "tmpl"
    shutil.copytree(C.TEMPLATES_DIR, tdir)
    f = tdir / "E3-model-root.md.tmpl"
    f.write_text(f.read_text(encoding="utf-8") + "\nReached 98.76 on the leaderboard.\n", encoding="utf-8")
    vol = FX.make_volume(tmp_path / "vol", RID)
    base, pj, deny = env
    rc = PK.main(["--run-id", RID, "--volume-dir", str(vol), "--out", str(tmp_path / "e3"), "--paper-json", str(pj),
                  "--denylist", str(deny), "--templates-dir", str(tdir)])
    assert rc == 1


def test_fetch_commands_and_usage_errors(env, tmp_path, capsys):
    assert PK.main(["--run-id", "seed0", "--print-fetch"]) == 0
    out = capsys.readouterr().out
    assert "runs/seed0-train-cgrpo/adapter" in out and "eval/seed0-eval-g32/outputs.jsonl" in out
    assert "models/" not in out and "ckpt/" not in out
    assert PK.main(["--run-id", "seed0", "--out", str(tmp_path / "x")]) == 2  # no --volume-dir
    assert PK.main(["--run-id", "seed0", "--volume-dir", str(tmp_path), "--paper-json",
                    str(tmp_path / "missing.json")]) == 2
    base, pj, deny = env
    assert PK.main(["--run-id", "nope", "--volume-dir", str(tmp_path), "--paper-json", str(pj)]) == 2


def test_never_clears_a_directory_it_did_not_create(env, tmp_path):
    vol = FX.make_volume(tmp_path / "vol", RID)
    precious = tmp_path / "staging"
    (precious / "traces").mkdir(parents=True)
    (precious / "traces" / "unscrubbed.jsonl").write_text("keep me\n", encoding="utf-8")
    rc, out = run(env, tmp_path, vol, out_name="staging")
    assert rc == 2 and (precious / "traces" / "unscrubbed.jsonl").read_text(encoding="utf-8") == "keep me\n"
    # its own earlier output (marked) is replaced, an empty or new directory is fine
    rc, out = run(env, tmp_path, vol, out_name="e3")
    assert rc == 0 and (out / PK.MARKER).is_file()
    (out / "stale.txt").write_text("old\n", encoding="utf-8")
    rc, out = run(env, tmp_path, vol, out_name="e3")
    assert rc == 0 and not (out / "stale.txt").exists()
    empty = tmp_path / "empty"
    empty.mkdir()
    assert run(env, tmp_path, vol, out_name="empty")[0] == 0


def test_g32_training_log_has_no_viewer_config(env, tmp_path):
    vol = FX.make_volume(tmp_path / "vol", RID)
    rc, out = run(env, tmp_path, vol)
    assert rc == 0
    ds = (out / "dataset" / "README.md").read_text(encoding="utf-8")
    assert "config_name: train_cgrpo" in ds and "train_g32" not in ds
    assert (out / "dataset" / "train" / "g32" / "metrics.jsonl").is_file()  # the file itself is still published
