"""tools/log_trackio.py: local Trackio round trip against trackio_metrics.json (no Space, no network)."""
import json

import build_results as B
import e1_fixtures as FX
import log_trackio as LT


def small_metrics(tmp_path):
    FX.make_run(tmp_path / "results", "v", "low", 0.02, steps=12, n_items=20)
    out = tmp_path / "out"
    assert B.main(["--run-id", "v", "--results-dir", str(tmp_path / "results"), "--out", str(out),
                   "--no-figures", "--no-html"]) == 0
    tm = json.loads((out / "trackio_metrics.json").read_text(encoding="utf-8"))
    # keep the number of `trackio get metric` subprocess calls small
    tm["series"] = {"v": {k: tm["series"]["v"][k] for k in ("cgrpo/k_generated_mean", "cgrpo/loss")}}
    (out / "trackio_metrics.json").write_text(json.dumps(tm), encoding="utf-8")
    return out, tm


def test_round_trip_equals_and_a_tampered_store_is_detected(tmp_path, capsys):
    out, tm = small_metrics(tmp_path)
    store = tmp_path / "store"
    assert LT.main(["--dir", str(out), "--trackio-dir", str(store)]) == 0
    assert "readback equals trackio_metrics.json" in capsys.readouterr().out
    assert (store / f"{tm['project']}.db").is_file()
    # the readback comparison really compares: change the expected numbers after logging
    tm["summary"]["runs.v.arms.cgrpo.eval.ave32_pct"] += 0.5
    tm["series"]["v"]["cgrpo/loss"][0][1] += 0.5
    bad = LT.verify(tm, store)
    assert any("runs.v.arms.cgrpo.eval.ave32_pct" in b for b in bad) and any("cgrpo/loss" in b for b in bad)


def test_rerun_replaces_the_local_project(tmp_path):
    out, tm = small_metrics(tmp_path)
    store = tmp_path / "store"
    assert LT.main(["--dir", str(out), "--trackio-dir", str(store), "--no-verify"]) == 0
    assert LT.main(["--dir", str(out), "--trackio-dir", str(store)]) == 0


def test_missing_input_is_a_usage_error(tmp_path):
    assert LT.main(["--dir", str(tmp_path), "--trackio-dir", str(tmp_path / "s")]) == 2
