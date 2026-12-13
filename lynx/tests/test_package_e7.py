"""Tests for tools/package_e7.py on small synthetic fixtures: $0, CPU, no network, no Modal.

Imports tools/, which is not part of the public code bundle, so this file is not bundled either. The synthetic run uses the
real protocol pins with 7 items, a 6-dimensional probe input and a cap of 4 cue events per rollout; the denylist is a
synthetic file, never the project's.
"""

import ast
import json
import re
import shutil
import sys
from pathlib import Path

import exit_rule as X
import numpy as np
import protocol as P
import pytest
import replay as RP

torch = pytest.importorskip("torch")
pytest.importorskip("safetensors")
yaml = pytest.importorskip("yaml")

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import p2_common as C  # noqa: E402
import package_e7 as K  # noqa: E402

REAL_PAPER = ROOT / "spaces" / "P2-final" / "paper_vs_ours.json"
DENY_ENTRY = "zzdenyzz-private-name"
WORDS = ["Wait", "Hmm", "Alternatively"]
CUE_COUNTS = [2, 3, 0, 6, 1, 2, 3]  # item 2 has no cue; item 3 has more cues than the cap
MAX_EVENTS = 4
HIDDEN = 2
IN_DIM = HIDDEN * len(P.FEATURE_LAYERS)

pytestmark = pytest.mark.skipif(not REAL_PAPER.exists(), reason="spaces/P2-final not built")


def build_fixture(root: Path) -> dict:
    """A tiny but complete run folder, CoT folder and paper_vs_ours.json that agree with each other."""
    from torch import nn

    rng = np.random.default_rng(0)
    run, cot = root / "run", root / "cot"
    run.mkdir()
    cot.mkdir()
    rows = []
    for i, k in enumerate(CUE_COUNTS):
        text = "Okay. " + " ".join(f"{WORDS[j % 3]}, step {j}." for j in range(k)) + " Done."
        rows.append(
            {
                "id": f"gsm8k-test-{i}", "gold": str(i), "natural_end": True, "n_think": 10 + i, "tokens": 50 + 7 * i,
                "correct": bool(i % 2), "too_long": False, "think_text": text, "answer_text": f"The answer is {i}.",
                "text_len": len(text), "think_ids": list(range(10 + i)), "prompt_ids": [1, 2, 3],
            }
        )  # fmt: skip
    item, event = [], []
    for i, k in enumerate(CUE_COUNTS):
        for e in range(min(MAX_EVENTS, k)):
            item.append(i)
            event.append(e)
    item, event = np.array(item, dtype=np.int64), np.array(event, dtype=np.int32)
    n_ev = len(item)
    token_idx = (event * 3 + 1).astype(np.int32)
    think_tok = (token_idx + 2).astype(np.int32)
    feats = rng.normal(size=(n_ev, IN_DIM)).astype(np.float32)
    # two chunks (items 0-3 and 4-6) so the global item index has to be rebuilt
    for c, (lo, hi) in enumerate([(0, 4), (4, 7)]):
        m = (item >= lo) & (item < hi)
        np.savez(
            cot / f"chunk-{c:05d}.npz",
            feats=feats[m], item_local=(item[m] - lo).astype(np.int32), event=event[m], token_idx=token_idx[m],
            exit_think_tokens=think_tok[m],
        )  # fmt: skip
        (cot / f"chunk-{c:05d}.json").write_text(json.dumps(rows[lo:hi]), encoding="utf-8")

    ex_correct = rng.random(n_ev) > 0.5
    ex_ans = rng.integers(1, 6, n_ev)
    ex_cue = rng.integers(5, 9, n_ev)
    logits = {}
    results_probes: dict[str, dict] = {}
    calib = {}
    for s in P.PROBE_SEEDS:
        torch.manual_seed(s)
        net = nn.Sequential(nn.Linear(IN_DIM, 256), nn.GELU(), nn.Linear(256, 64), nn.GELU(), nn.Linear(64, 1)).eval()
        mean = rng.normal(size=IN_DIM).astype(np.float32)
        std = (rng.uniform(0.5, 2.0, IN_DIM) + 1e-6).astype(np.float32)
        torch.save({"state": net.state_dict(), "mean": mean, "std": std, "activation": "gelu"}, run / f"probe-seed{s}.pt")
        with torch.no_grad():
            logits[s] = net(torch.from_numpy((feats - mean) / std)).squeeze(-1).numpy().astype(np.float32)
        cl = rng.normal(loc=-5.0, size=400).astype(np.float32)  # low thresholds: most items exit at their first cue
        cy = (rng.random(400) > 0.5).astype(np.int32)
        np.savez(run / f"calib-seed{s}.npz", logits=cl, labels=cy)
        wrong = cl[cy == 0]
        thr = X.thresholds_for_grid(wrong, P.C_GRID)
        results_probes[str(s)] = {
            "m0": int(len(wrong)), "n_calib_cues": 400, "positive_rate_calib": float(cy.mean()),
            "k": {str(c): X.exit_k(len(wrong), c) for c in P.C_GRID}, "thr": {str(c): float(t) for c, t in thr.items()},
            "epochs": 5, "best_val_loss": 0.5,
        }  # fmt: skip
        calib[s] = (cl, cy)
    np.savez(
        run / "cot_events.npz", item=item, event=event, token_idx=token_idx, exit_think_tokens=think_tok, exit_correct=ex_correct,
        exit_ans_tokens=ex_ans.astype(np.int64), exit_cue_tokens=ex_cue.astype(np.int64),
        **{f"logits_seed{s}": logits[s] for s in P.PROBE_SEEDS},
    )  # fmt: skip

    cot_correct = np.array([r["correct"] for r in rows])
    cot_tokens = np.array([r["tokens"] for r in rows], dtype=np.int64)
    n_items = len(rows)
    lynx_by_seed, per_lynx = {}, {}
    for s in P.PROBE_SEEDS:
        lynx_by_seed[str(s)] = {}
        for c in P.C_GRID:
            er = RP.first_exit_rows(item, logits[s], results_probes[str(s)]["thr"][str(c)], n_items)
            a = RP.lynx_arm(er, cot_correct, cot_tokens, think_tok.astype(np.int64), ex_cue, ex_ans, ex_correct)
            lynx_by_seed[str(s)][str(c)] = {
                "acc": float(a["correct"].mean()),
                "mean_tokens": float(a["tokens"].mean()),
                "exit_rate": float(a["exited"].mean()),
            }  # fmt: skip
            if s == 0:
                per_lynx[str(c)] = {"correct": a["correct"].tolist(), "tokens": a["tokens"].tolist()}
    proto = P.protocol_record(
        subset="minimal", smoke=False, seed=0, events_per_rollout=MAX_EVENTS, eval_policy="replay", c_values=P.C_GRID
    )
    results = {
        "protocol": proto, "run_id": "lynx-minimal-seed0", "n_items": n_items, "probes": results_probes,
        "lynx_by_seed": lynx_by_seed,
    }  # fmt: skip
    per_item = {
        "ids": [r["id"] for r in rows],
        "cot": {"correct": cot_correct.tolist(), "tokens": cot_tokens.tolist(), "too_long": [False] * n_items},
        "deer": {"ran": False}, "lynx": per_lynx,
    }  # fmt: skip
    (run / "results.json").write_text(json.dumps(results), encoding="utf-8")
    (run / "per_item.json").write_text(json.dumps(per_item), encoding="utf-8")
    (run / "ledger.json").write_text(json.dumps({"run_id": "lynx-minimal-seed0", "spent_usd": 1.0}), encoding="utf-8")

    paper = json.loads(REAL_PAPER.read_text(encoding="utf-8"))
    paper["run"]["id"] = "lynx-minimal-seed0"
    for s in P.PROBE_SEEDS:
        for c in P.C_GRID:
            paper["ours"][f"seed{s}"][C.ckey(c)]["thr"] = results_probes[str(s)]["thr"][str(c)]
    paper_path = root / "paper.json"
    paper_path.write_text(json.dumps(paper), encoding="utf-8")
    deny = root / "deny.txt"
    deny.write_text(f"# synthetic\n{DENY_ENTRY}\n", encoding="utf-8")
    return {"run": run, "cot": cot, "paper": paper_path, "deny": deny, "rows": rows, "logits": logits, "item": item}


@pytest.fixture(scope="module")
def staged(tmp_path_factory):
    root = tmp_path_factory.mktemp("e7")
    fx = build_fixture(root)
    info = K.package(fx["run"], fx["cot"], root / "out", fx["paper"], C.load_denylist(fx["deny"]))
    return {**fx, "info": info, "out": root / "out", "root": root}


@pytest.fixture
def fresh(tmp_path):
    return build_fixture(tmp_path) | {"root": tmp_path}


def _front_matter(text: str) -> dict:
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    assert m, "no front matter"
    return yaml.safe_load(m.group(1))


def _jsonl(path: Path) -> list[dict]:
    return [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines()]


# ---------------------------------------------------------------------------------------------
def test_staged_layout_and_marker(staged):
    out = staged["out"]
    assert (out / K.MARKER).is_file()
    names = {p.relative_to(out).as_posix() for p in out.rglob("*") if p.is_file()}
    want = {
        K.MARKER, "model/config.json", "model/README.md", "model/LICENSE", "dataset/README.md", "dataset/LICENSE",
        "dataset/data/items.jsonl", "dataset/data/events.jsonl", "dataset/data/token_ids.jsonl", "dataset/cot_events.npz",
        "dataset/results.json", "dataset/per_item.json", "dataset/ledger.json", K.FEATURES_FILE.join(["dataset/", ""]),
        *[f"model/probe-seed{s}.safetensors" for s in P.PROBE_SEEDS],
        *[f"dataset/calibration/calib-seed{s}.npz" for s in P.PROBE_SEEDS],
    }  # fmt: skip
    assert names == want
    assert not [n for n in names if n.endswith(".pt")]


def test_safetensors_hold_exactly_the_checkpoint(staged):
    from safetensors import safe_open
    from safetensors.torch import load_file

    for s in P.PROBE_SEEDS:
        ck = torch.load(staged["run"] / f"probe-seed{s}.pt", map_location="cpu", weights_only=False)
        path = staged["out"] / "model" / f"probe-seed{s}.safetensors"
        t = load_file(str(path))
        assert set(t) == set(K.STATE_KEYS) | {"input_mean", "input_std"}
        for k in K.STATE_KEYS:
            assert t[k].dtype == torch.float32 and torch.equal(t[k], ck["state"][k])
        assert np.array_equal(t["input_mean"].numpy(), ck["mean"]) and np.array_equal(t["input_std"].numpy(), ck["std"])
        with safe_open(str(path), framework="pt") as f:
            meta = f.metadata()
        assert meta["seed"] == str(s) and meta["base_model"] == P.MODEL_ID and meta["base_model_revision"] == P.MODEL_REVISION


def test_config_values(staged):
    cfg = json.loads((staged["out"] / "model" / "config.json").read_text(encoding="utf-8"))
    res = json.loads((staged["run"] / "results.json").read_text(encoding="utf-8"))
    assert cfg["feature"]["layers"] == [9, 16, 28] and cfg["feature"]["in_dim"] == IN_DIM
    assert cfg["base_model"] == {"id": P.MODEL_ID, "revision": P.MODEL_REVISION, "num_layers": 28, "hidden_size": HIDDEN}
    assert cfg["probe"]["hidden"] == [256, 64] and cfg["probe"]["activation"] == "gelu"
    assert cfg["calibration"] == res["probes"]  # thresholds, k and m0 copied verbatim, keys like "0.9"
    assert cfg["decision_seed"] == 0 and cfg["reported_seeds"] == [1, 2]
    for v in cfg["round_trip_check"]["seeds"].values():
        assert v["max_abs_logit_diff"] < K.LOGIT_TOL and set(v["exit_decision_flips_by_c"].values()) == {0}


def test_model_card(staged):
    text = (staged["out"] / "model" / "README.md").read_text(encoding="utf-8")
    fm = _front_matter(text)
    assert fm["datasets"] == [P.MATH_ID]  # training data only; GSM8K was evaluation
    assert f"base_model: {P.MODEL_ID}  # revision {P.MODEL_REVISION}" in text
    assert fm["license"] == "mit" and fm["base_model"] == P.MODEL_ID and "lynx" in fm["tags"] and "safetensors" in fm["tags"]
    assert "neurips-2026" in fm["tags"] and f"arxiv:{P.ARXIV_ID}" in fm["tags"]
    for needle in (
        "INCONCLUSIVE",
        "35% of the paper's probe scale",
        "not the paper's guarantee",
        "above nominal",
        "T0X1N/repro-2512.05325-lynx",
    ):
        assert needle in text
    assert P.MODEL_REVISION in text
    blocks = re.findall(r"```python\n(.*?)```", text, re.S)
    assert blocks == [K.SNIPPET_LOAD, K.SNIPPET_FEATURE]
    for b in blocks:
        ast.parse(b)


def test_card_snippet_reproduces_saved_logits(staged):
    ns = {}
    with K._cwd(staged["out"] / "model"):
        exec(compile(K.SNIPPET_LOAD, "<card>", "exec"), ns)
        feats = np.load(staged["out"] / "dataset" / K.FEATURES_FILE)["feats"]
        got = ns["cue_logits"](torch.from_numpy(feats), 1).numpy()
        ex = ns["should_exit"](torch.from_numpy(feats), 0.9, 0).numpy()
    assert np.max(np.abs(got - staged["logits"][1])) < 1e-4
    cfg = json.loads((staged["out"] / "model" / "config.json").read_text(encoding="utf-8"))
    assert np.array_equal(ex, staged["logits"][0] > cfg["calibration"]["0"]["thr"]["0.9"])


def test_items_table(staged):
    items = _jsonl(staged["out"] / "dataset" / "data" / "items.jsonl")
    events = _jsonl(staged["out"] / "dataset" / "data" / "events.jsonl")
    assert len(items) == len(CUE_COUNTS) and len({tuple(r) for r in items}) == 1  # same keys on every row
    assert [r["n_cues"] for r in items] == CUE_COUNTS
    assert [r["n_events"] for r in items] == [min(MAX_EVENTS, k) for k in CUE_COUNTS]
    assert len(events) == sum(r["n_events"] for r in items)
    per_item = json.loads((staged["run"] / "per_item.json").read_text(encoding="utf-8"))
    exited_any = False
    for r in items:
        i = int(r["id"].rsplit("-", 1)[1])
        for c in P.C_GRID:
            tag = f"lynx_{C.ckey(c)}"
            assert r[f"{tag}_correct"] == per_item["lynx"][str(c)]["correct"][i]
            assert r[f"{tag}_tokens"] == per_item["lynx"][str(c)]["tokens"][i]
            if r[f"{tag}_exited"]:
                exited_any = True
                ev = next(e for e in events if e["id"] == r["id"] and e["event"] == r[f"{tag}_event"])
                assert ev["cue_word"] == r[f"{tag}_cue_word"] == WORDS[ev["event"] % 3].lower()
                assert ev["token_idx"] == r[f"{tag}_token_idx"] and ev["exit_think_tokens"] == r[f"{tag}_exit_think_tokens"]
                assert r[f"{tag}_correct"] == ev["exit_correct"]
                assert r[f"{tag}_tokens"] == ev["exit_think_tokens"] + ev["exit_cue_tokens"] + ev["exit_answer_tokens"]
            else:
                assert r[f"{tag}_event"] is None and r[f"{tag}_cue_word"] is None and r[f"{tag}_token_idx"] is None
                assert r[f"{tag}_tokens"] == r["tokens"] and r[f"{tag}_correct"] == r["correct"]
    assert exited_any and items[2]["lynx_c090_exited"] is False  # the item without a cue never exits
    # model text is shipped exactly as saved
    assert [r["think_text"] for r in items] == [r["think_text"] for r in staged["rows"]]


def test_events_logits_and_token_ids(staged):
    events = _jsonl(staged["out"] / "dataset" / "data" / "events.jsonl")
    for s in P.PROBE_SEEDS:
        assert np.array_equal(np.array([e[f"logit_seed{s}"] for e in events], dtype=np.float32), staged["logits"][s])
    tok = _jsonl(staged["out"] / "dataset" / "data" / "token_ids.jsonl")
    assert [t["id"] for t in tok] == [r["id"] for r in staged["rows"]]
    assert all(len(t["think_ids"]) == r["n_think"] for t, r in zip(tok, staged["rows"], strict=True))


def test_viewer_loadable_and_dataset_card(staged):
    pj = pytest.importorskip("pyarrow.json")
    d = staged["out"] / "dataset"
    assert staged["info"]["loadable_rows"] == {"items": 7, "events": len(_jsonl(d / "data" / "events.jsonl")), "token_ids": 7}
    for name in ("items", "events", "token_ids"):
        assert pj.read_json(str(d / "data" / f"{name}.jsonl")).num_rows > 0
    text = (d / "README.md").read_text(encoding="utf-8")
    fm = _front_matter(text)
    assert fm["license"] == "mit"
    for cfg in fm["configs"]:
        for df in cfg["data_files"]:
            assert (d / df["path"]).is_file() and df["path"].endswith(".jsonl")  # only files the viewer can load
    assert sum(1 for c in fm["configs"] if c.get("default")) == 1
    for needle in ("Run `lynx-minimal-seed0`", "Excluded", "Licence", "MIT", "Schema", "think_text"):
        assert needle in text
    items_cols = set(_jsonl(d / "data" / "items.jsonl")[0])
    documented = set(
        re.findall(
            r"^\| `([A-Za-z_0-9<>]+)` \|",
            text.split("## Schema: `data/items.jsonl`")[1].split("## Schema: `data/events")[0],
            re.M,
        )
    )
    assert {c for c in items_cols if not c.startswith("lynx_")} <= documented
    assert {c.replace("c<NNN>", "c090") for c in documented if c.startswith("lynx_")} == {
        c for c in items_cols if c.startswith("lynx_c090_")
    }


def test_our_text_has_no_em_dash_or_crlf(staged):
    for rel in ("model/README.md", "model/config.json", "dataset/README.md", "dataset/LICENSE", "model/LICENSE"):
        raw = (staged["out"] / rel).read_bytes()
        assert C.EM_DASH.encode() not in raw and b"\r" not in raw


def test_no_features_option(tmp_path):
    fx = build_fixture(tmp_path)
    info = K.package(fx["run"], fx["cot"], tmp_path / "out", fx["paper"], C.load_denylist(fx["deny"]), features=False)
    assert not (tmp_path / "out" / "dataset" / "features").exists()
    assert "--no-features" in (tmp_path / "out" / "dataset" / "README.md").read_text(encoding="utf-8")
    assert info["round_trip"]["seeds"]  # the round trip still ran on the features read from the CoT folder


# ---------------------------------------------------------------------------------------------
# output folder safety
# ---------------------------------------------------------------------------------------------
def test_marker_protects_foreign_folder_and_allows_rerun(tmp_path):
    fx = build_fixture(tmp_path)
    out = tmp_path / "out"
    out.mkdir()
    (out / "precious.txt").write_text("keep", encoding="utf-8")
    with pytest.raises(K.PackageError, match="marker"):
        K.package(fx["run"], fx["cot"], out, fx["paper"], [])
    assert (out / "precious.txt").read_text(encoding="utf-8") == "keep"
    shutil.rmtree(out)
    K.package(fx["run"], fx["cot"], out, fx["paper"], [])
    (out / "stale.txt").write_text("old", encoding="utf-8")
    K.package(fx["run"], fx["cot"], out, fx["paper"], [])  # own marker: cleared and rebuilt
    assert not (out / "stale.txt").exists() and (out / "model" / "config.json").is_file()


def test_empty_existing_out_is_fine_and_overlap_is_refused(tmp_path):
    fx = build_fixture(tmp_path)
    (tmp_path / "empty").mkdir()
    K.package(fx["run"], fx["cot"], tmp_path / "empty", fx["paper"], [])
    with pytest.raises(K.PackageError, match="overlaps"):
        K.package(fx["run"], fx["cot"], fx["run"] / "sub", fx["paper"], [])
    with pytest.raises(K.PackageError, match="overlaps"):
        K.package(fx["run"], fx["cot"], tmp_path, fx["paper"], [])


def test_failed_validation_leaves_out_untouched(fresh):
    out = fresh["root"] / "out"
    out.mkdir()
    (out / K.MARKER).write_text("x", encoding="utf-8")
    (out / "keep.txt").write_text("keep", encoding="utf-8")
    per = json.loads((fresh["run"] / "per_item.json").read_text(encoding="utf-8"))
    per["cot"]["correct"][0] = not per["cot"]["correct"][0]
    (fresh["run"] / "per_item.json").write_text(json.dumps(per), encoding="utf-8")
    with pytest.raises(K.PackageError):
        K.package(fresh["run"], fresh["cot"], out, fresh["paper"], [])
    assert (out / "keep.txt").exists()


# ---------------------------------------------------------------------------------------------
# hard checks
# ---------------------------------------------------------------------------------------------
def _edit_json(path: Path, fn) -> None:
    d = json.loads(path.read_text(encoding="utf-8"))
    fn(d)
    path.write_text(json.dumps(d), encoding="utf-8")


def _run(fx):
    return K.package(fx["run"], fx["cot"], fx["root"] / "out", fx["paper"], [])


def test_per_item_lynx_mismatch_fails(fresh):
    _edit_json(
        fresh["run"] / "per_item.json", lambda d: d["lynx"]["0.9"]["tokens"].__setitem__(0, d["lynx"]["0.9"]["tokens"][0] + 1)
    )
    with pytest.raises(K.PackageError, match=r"seed 0 c=0\.9: replay differs from per_item"):
        _run(fresh)


def test_summary_mismatch_fails(fresh):
    _edit_json(fresh["run"] / "results.json", lambda d: d["lynx_by_seed"]["1"]["0.8"].__setitem__("acc", 0.123))
    with pytest.raises(K.PackageError, match="replay summary differs"):
        _run(fresh)


def test_threshold_not_from_calibration_fails(fresh):
    _edit_json(fresh["run"] / "results.json", lambda d: d["probes"]["2"]["thr"].__setitem__("0.95", 99.0))
    with pytest.raises(K.PackageError, match="does not follow from the saved calibration"):
        _run(fresh)


def test_threshold_differs_from_paper_fails(fresh):
    _edit_json(fresh["paper"], lambda d: d["ours"]["seed0"]["c090"].__setitem__("thr", 123.0))
    with pytest.raises(K.PackageError, match="differs from paper_vs_ours"):
        _run(fresh)


def test_run_id_mismatch_fails(fresh):
    _edit_json(fresh["paper"], lambda d: d["run"].__setitem__("id", "other"))
    with pytest.raises(K.PackageError, match="run_id"):
        _run(fresh)


def test_chunk_ids_mismatch_fails(fresh):
    f = fresh["cot"] / "chunk-00001.json"
    rows = json.loads(f.read_text(encoding="utf-8"))
    rows[0]["id"] = "gsm8k-test-999"
    f.write_text(json.dumps(rows), encoding="utf-8")
    with pytest.raises(K.PackageError, match="ids differ"):
        _run(fresh)


def test_event_count_must_match_cues_in_text(fresh):
    f = fresh["cot"] / "chunk-00000.json"
    rows = json.loads(f.read_text(encoding="utf-8"))
    rows[1]["think_text"] = rows[1]["think_text"].replace("Hmm", "Humm")
    f.write_text(json.dumps(rows), encoding="utf-8")
    with pytest.raises(K.PackageError, match="do not match the .* cues"):
        _run(fresh)


def test_events_must_equal_chunk_events(fresh):
    ev = dict(np.load(fresh["run"] / "cot_events.npz"))
    ev["token_idx"] = ev["token_idx"] + 1
    np.savez(fresh["run"] / "cot_events.npz", **ev)
    with pytest.raises(K.PackageError, match="token_idx"):
        _run(fresh)


def test_probe_that_disagrees_with_saved_logits_fails(fresh):
    ev = dict(np.load(fresh["run"] / "cot_events.npz"))
    ev["logits_seed1"] = ev["logits_seed1"] + 0.5
    np.savez(fresh["run"] / "cot_events.npz", **ev)
    with pytest.raises(K.PackageError):  # the replay summary or the round trip catches it, whichever comes first
        _run(fresh)


def test_non_gelu_checkpoint_fails(fresh):
    ck = torch.load(fresh["run"] / "probe-seed2.pt", map_location="cpu", weights_only=False)
    ck["activation"] = "relu"
    torch.save(ck, fresh["run"] / "probe-seed2.pt")
    with pytest.raises(K.PackageError, match="activation"):
        _run(fresh)


def test_missing_input_file_fails(fresh):
    (fresh["run"] / "ledger.json").unlink()
    with pytest.raises(K.PackageError, match="ledger.json"):
        _run(fresh)


def test_paper_getters_raise_on_missing_keys():
    p = K.Paper({"display": {"a": "1"}, "x": {"y": 2}})
    assert p.disp("a") == "1" and p.raw("x", "y") == 2
    with pytest.raises(K.PackageError):
        p.disp("b")
    with pytest.raises(K.PackageError):
        p.raw("x", "z")


# ---------------------------------------------------------------------------------------------
# hygiene scan
# ---------------------------------------------------------------------------------------------
def _write(out: Path, rel: str, text: str) -> None:
    (out / rel).parent.mkdir(parents=True, exist_ok=True)
    (out / rel).write_bytes(text.encode("utf-8"))


def test_scan_flags_each_kind_without_printing_denylist(tmp_path):
    out = tmp_path
    _write(out, "a.md", f"fine\nbad {C.EM_DASH} dash\n")
    _write(out, "b.md", "see https://modal.com/apps/x\n")
    _write(out, "c.json", '{"p": "C:\\\\Users\\\\someone\\\\x"}\n')
    _write(out, "d.md", "mail someone@example.org\n")
    _write(out, "e.md", "token " + "hf_" + "a" * 30 + "\n")
    _write(out, "f.md", f"has {DENY_ENTRY.upper()} inside\n")
    _write(out, "g.md", "line\r\nwith crlf\n")
    found = K.scan_hygiene(out, [DENY_ENTRY])
    joined = "\n".join(found)
    for frag in (
        "a.md:2: em dash",
        "b.md:1: modal.com/apps",
        "c.json:1: home directory",
        "d.md:1: email",
        "e.md:1: token",
        "f.md:1: denylist entry #1",
        "g.md",
    ):
        assert frag in joined, frag
    assert DENY_ENTRY not in joined.lower()


def test_scan_jsonl_exempts_model_text_from_em_dash_only(tmp_path):
    out = tmp_path
    clean = {"id": "x", "think_text": f"model {C.EM_DASH} text", "answer_text": "ok", "gold": "1", "n": 1}
    _write(out, "data/ok.jsonl", json.dumps(clean, ensure_ascii=False) + "\n")
    assert K.scan_hygiene(out, [DENY_ENTRY]) == []
    ours = {**clean, "note": f"ours {C.EM_DASH} bad"}
    _write(out, "data/ok.jsonl", json.dumps(clean, ensure_ascii=False) + "\n" + json.dumps(ours, ensure_ascii=False) + "\n")
    assert K.scan_hygiene(out, [DENY_ENTRY]) == ["data/ok.jsonl:2: em dash"]
    leak = {**clean, "think_text": f"we saw {DENY_ENTRY} here and /home/someone/x"}
    _write(out, "data/ok.jsonl", json.dumps(leak) + "\n")
    got = K.scan_hygiene(out, [DENY_ENTRY])
    assert "data/ok.jsonl:1: denylist entry #1" in got and "data/ok.jsonl:1: home directory path" in got


def test_scan_reads_safetensors_header_and_npz_members(tmp_path):
    from safetensors.torch import save_file

    save_file({"w": torch.zeros(2)}, str(tmp_path / "m.safetensors"), metadata={"note": "built in /home/someone/work"})
    np.savez(tmp_path / "ok.npz", a=np.zeros(3))
    np.savez(tmp_path / "obj.npz", a=np.array([{"k": 1}], dtype=object))
    found = K.scan_hygiene(tmp_path, [])
    assert any(f.startswith("m.safetensors") and "home directory" in f for f in found)
    assert any(f.startswith("obj.npz") and "object" in f for f in found)
    assert not [f for f in found if f.startswith("ok.npz")]


def test_denylisted_model_text_blocks_the_package(fresh):
    f = fresh["cot"] / "chunk-00000.json"
    rows = json.loads(f.read_text(encoding="utf-8"))
    rows[0]["answer_text"] = f"mentions {DENY_ENTRY}"
    f.write_text(json.dumps(rows), encoding="utf-8")
    with pytest.raises(K.PackageError) as e:
        K.package(fresh["run"], fresh["cot"], fresh["root"] / "out", fresh["paper"], C.load_denylist(fresh["deny"]))
    assert "denylist entry #1" in str(e.value) and DENY_ENTRY not in str(e.value)


# ---------------------------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------------------------
def test_cli(fresh, capsys):
    common = [
        "--run-dir",
        str(fresh["run"]),
        "--cot-dir",
        str(fresh["cot"]),
        "--out",
        str(fresh["root"] / "out"),
        "--paper",
        str(fresh["paper"]),
    ]
    assert K.main(common) == 2  # no denylist given
    assert K.main([*common, "--denylist", str(fresh["root"] / "missing.txt")]) == 2
    assert K.main([*common, "--denylist", str(fresh["deny"])]) == 0
    out = capsys.readouterr().out
    assert "staged" in out and "round trip seed 0" in out and DENY_ENTRY not in out
    assert K.main([*common, "--no-denylist"]) == 0
