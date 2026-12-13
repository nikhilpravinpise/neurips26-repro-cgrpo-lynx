"""workflow.json is consistent with the bound functions, and the pure node functions behave."""
from __future__ import annotations

import json
from pathlib import Path

import pytest

import replay_view as RV

ROOT = Path(__file__).resolve().parents[1]
GRAPH = json.loads((ROOT / "workflow.json").read_text(encoding="utf-8"))
EXPECTED_FNS = {
    "load_item", "run_base", "run_static_grpo", "run_cgrpo", "conformal_budget", "conformal_whatif",
    "verify_rewards",
    "compare_side_by_side", "aggregate_running",
}
EM_DASH = "—"


def nodes():
    return {n["id"]: n for k in ("references", "operators", "subjects") for n in GRAPH[k]}


def test_graph_schema_and_ports():
    assert GRAPH["schema_version"] == "2"
    ns = nodes()
    assert len(ns) == sum(len(GRAPH[k]) for k in ("references", "operators", "subjects")), "duplicate ids"
    for e in GRAPH["edges"]:
        src = next(p for p in ns[e["from_node_id"]]["outputs"] if p["id"] == e["from_port_id"])
        dst = next(p for p in ns[e["to_node_id"]]["inputs"] if p["id"] == e["to_port_id"])
        assert src["type"] == dst["type"] == e["type"], e
    for n in GRAPH["operators"]:
        assert n["kind"] == "fn"
        for port in n["inputs"]:
            fed = any(e["to_node_id"] == n["id"] and e["to_port_id"] == port["id"] for e in GRAPH["edges"])
            assert fed, (n["id"], port)


def test_graph_is_a_dag_with_two_free_inputs():
    from collections import deque

    ns = nodes()
    indeg = {i: 0 for i in ns}
    for e in GRAPH["edges"]:
        indeg[e["to_node_id"]] += 1
    q = deque(i for i, d in indeg.items() if d == 0)
    seen = 0
    while q:
        n = q.popleft()
        seen += 1
        for e in GRAPH["edges"]:
            if e["from_node_id"] == n:
                indeg[e["to_node_id"]] -= 1
                if indeg[e["to_node_id"]] == 0:
                    q.append(e["to_node_id"])
    assert seen == len(ns), "cycle"
    no_incoming = [i for i in ns if not any(e["to_node_id"] == i for e in GRAPH["edges"])]
    assert sorted(no_incoming) == ["ref_alpha", "ref_item"]


def test_fn_names_match_bound_functions_and_gradio_accepts_the_graph():
    assert {n["fn"] for n in GRAPH["operators"]} == EXPECTED_FNS
    try:
        from gradio.workflow_api import WorkflowGraph
    except ImportError:
        pytest.skip("gradio not installed in this environment")
    g = WorkflowGraph.from_json(json.dumps(GRAPH))
    assert g is not None and len(g.subjects) == 9


def test_workflow_name_carries_the_replay_label_and_no_em_dash():
    assert "replay of saved Modal outputs" in GRAPH["name"]
    assert EM_DASH not in (ROOT / "workflow.json").read_text(encoding="utf-8")


@pytest.fixture(scope="module")
def rp():
    return RV.load_replay(str(ROOT / "replay.sample.json"))


def test_item_out_of_range_has_a_clear_message(rp):
    for bad in (-1, rp.n, "x", None):
        with pytest.raises(ValueError, match="item index"):
            RV.node_item(rp, bad)


def test_nodes_chain_end_to_end_and_are_stateless(rp):
    def run(i):
        item, _ = RV.node_item(rp, i)
        base, _ = RV.node_policy(rp, "base", item)
        g32, _ = RV.node_policy(rp, "g32", item)
        cg, _ = RV.node_policy(rp, "cgrpo", item)
        bud, _ = RV.node_budget(rp, cg)
        ver, _ = RV.node_verify(rp, base, g32, cg)
        cmp_, md = RV.node_compare(rp, ver, bud)
        agg, agg_md = RV.node_aggregate(rp, json.dumps(cmp_))  # text form of a json port is accepted too
        return md, agg_md

    a, b = run(4), run(7)
    assert run(4) == a and run(7) == b
    assert "items 0 to 4" in a[1] and "items 0 to 7" in b[1]
    for md in a + b:
        assert "Smoke data, illustrative" in md and "Nothing on this page is generated live" in md
        assert EM_DASH not in md


def test_fence_survives_backticks_in_model_output():
    f = RV.fence("a ``` b")
    assert f.startswith("````\n") and f.endswith("\n````")


def test_aggregate_matches_hand_count(rp):
    run = RV.aggregate(rp, 9)
    base = [it["arms"]["base"]["correct"] for it in rp.items[:10]]
    assert run["arms"]["base"]["greedy_acc"] == pytest.approx(sum(base) / 10)
    assert run["arms"]["g32"] is None and run["rollouts"] is None


def test_full_fixture_chain_shows_budget_and_savings(tmp_path):
    import fixture_data as F

    full = RV.Replay(F.build_fixture_replay(tmp_path, n_items=12))
    assert full.meta["illustrative"] is False
    for i in range(full.n):
        item, _ = RV.node_item(full, i)
        outs = [RV.node_policy(full, a, item)[0] for a in ("base", "g32", "cgrpo")]
        bud, bud_md = RV.node_budget(full, outs[2])
        b = full.items[i]["budget"]
        assert bud["k_consumed"] == b["k_consumed"] and f"{b['k_consumed']} of 32" in bud_md
        ver, ver_md = RV.node_verify(full, *outs)
        assert all(ver["arms"][a]["reward"] in (1.0, 0.0, -1.0) for a in ("base", "g32", "cgrpo"))
        cmp_, cmp_md = RV.node_compare(full, ver, bud)
        assert cmp_md.count("|") > 10 and "Smoke data" not in cmp_md
        _, agg_md = RV.node_aggregate(full, cmp_)
        assert "Rollouts saved" in agg_md and "per verdict" in agg_md


def test_graph_name_is_the_one_line_explanation():
    name = GRAPH["name"]
    assert "one GSM8K item" in name and "base" in name and "C-GRPO" in name
    assert len(name) < 160, "the name is the page title: keep it to one short line"


def test_app_css_balances_the_columns_without_hashed_selectors():
    pytest.importorskip("gradio")
    import app

    css = app.CSS
    assert "@media (min-width: 1100px)" in css
    assert "grid-template-columns: repeat(2" in css and "display: contents" in css
    assert ":has(span.md:empty)" in css, "unrendered cards must be hidden before the first Run"
    assert "svelte-" not in css, "gradio's hashed classes change between builds"
    assert all(sel in css for sel in ("#workflow-app", ".workflow-app-body", ".row", ".column"))
    assert EM_DASH not in css


# ---- canvas layout ---------------------------------------------------------------------------------------------
def test_canvas_layout_is_left_to_the_canvas_with_fixed_card_heights():
    """No x/y: gradio arranges the graph in columns and fits it to the view on load. A hand-set x/y that does not
    overlap would be kept at 100% zoom (cut off at 1440 wide); one that overlaps is rearranged from the heights
    measured before Run, so every card must declare its height and the output cards must keep it (manual_height)
    when Run fills them."""
    ns = nodes()
    assert all("x" not in n and "y" not in n for n in ns.values())
    assert all(isinstance(n.get("height"), int) and n["height"] > 0 for n in ns.values())
    for n in GRAPH["subjects"]:
        assert n["manual_height"] == n["height"], n["id"]


def test_declared_heights_give_gradio_columns_without_overlap():
    """Model of gradio 6.33's auto-arrange: one column per depth in the graph, cards stacked with a 30px gap."""
    ns = nodes()
    depth: dict = {}

    def d(i):
        if i not in depth:
            depth[i] = max([d(e["from_node_id"]) + 1 for e in GRAPH["edges"] if e["to_node_id"] == i], default=0)
        return depth[i]

    cols: dict = {}
    for i in ns:
        cols.setdefault(d(i), []).append(ns[i])
    assert len(cols) == 7 and sum(len(c) for c in cols.values()) == 20
    x, boxes = 80, []
    for k in sorted(cols):
        y = 80
        for n in cols[k]:
            boxes.append((x, y, x + n["width"], y + n["height"]))
            y += n["height"] + 30
        x += max(n["width"] for n in cols[k]) + 80
    for i, a in enumerate(boxes):
        for b in boxes[i + 1:]:
            assert a[2] <= b[0] or b[2] <= a[0] or a[3] <= b[1] or b[3] <= a[1]
    assert max(b[3] for b in boxes) < 2000 and max(b[2] for b in boxes) < 3200  # fits at >= 40% on 1440x900


# ---- text after the scored answer ------------------------------------------------------------------------------
SCORED = "Step 1: 4 * 1000.\n#### 4000"
AFTER = "\nYou are an AI assistant. User will you give you a math problem."


def test_split_scored_is_verbatim_and_cuts_after_the_first_answer():
    assert RV.split_scored(SCORED + AFTER) == (SCORED, AFTER)
    text = "a\n#### 12\nb\n#### 99\nc"
    scored, after = RV.split_scored(text)
    assert scored == "a\n#### 12" and scored + after == text
    for t in ("no answer marker, last number 7", "", "####", "#### x"):
        assert RV.split_scored(t) == (t, "")


def test_split_scored_follows_the_scorers_pattern():
    scored, after = RV.split_scored("x #### -42.\ny")
    assert scored == "x #### -42." and after == "\ny"  # trailing punctuation stays with the answer line
    scored, after = RV.split_scored("#### 4000 You are an AI")
    assert scored == "#### 4000" and after == " You are an AI"  # words on the same line are not scored either
    # the scorer (upstream verifier._FINAL_RE) accepts "####4000" and "#### 4000"
    assert RV.split_scored("####4000\nmore")[0] == "####4000"


def test_completion_markdown_marks_the_after_part_and_keeps_text_verbatim():
    body, n = RV.completion_markdown(SCORED + AFTER)
    assert n == len(AFTER) and RV.AFTER_LABEL in body
    assert body.index(SCORED) < body.index(RV.AFTER_LABEL) < body.index(AFTER.strip())
    assert 'class="cgrpo-after"' in body and body.count("```") == 4
    plain, n0 = RV.completion_markdown("just a truncated answer 12")
    assert n0 == 0 and RV.AFTER_LABEL not in plain
    bare, n1 = RV.completion_markdown(SCORED + "\n  \n")  # only whitespace after the answer: nothing to mark
    assert n1 == 0 and RV.AFTER_LABEL not in bare


def test_policy_card_carries_the_label_and_the_one_line_note():
    data = json.loads((ROOT / "replay.sample.json").read_text(encoding="utf-8"))
    for arm in ("base", "cgrpo"):
        data["items"][0]["arms"][arm]["completion"] = SCORED + AFTER
    rp2 = RV.Replay(data)
    item, _ = RV.node_item(rp2, 0)
    payload, md = RV.node_policy(rp2, "cgrpo", item)
    assert payload["after_answer_chars"] == len(AFTER)
    assert RV.AFTER_LABEL in md and md.count(RV.AFTER_NOTE) == 1 and AFTER.strip() in md
    assert data["items"][0]["arms"]["cgrpo"]["completion"] == SCORED + AFTER  # the stored text is untouched
    _, md_none = RV.node_policy(rp2, "cgrpo", {"i": 1})
    assert RV.AFTER_NOTE not in md_none


def test_shipped_replay_after_part_is_never_lost():
    rp = RV.load_replay(str(ROOT / "replay.json"))
    marked = 0
    for it in rp.items[:40]:
        for arm in ("base", "g32", "cgrpo"):
            text = it["arms"][arm]["completion"]
            scored, after = RV.split_scored(text)
            assert scored + after == text
            marked += bool(after.strip())
    assert marked > 0


# ---- css ---------------------------------------------------------------------------------------------------------
def test_app_css_wraps_code_and_clears_the_view_toggle():
    pytest.importorskip("gradio")
    import app

    css = app.CSS
    assert "white-space: pre-wrap !important" in css and "overflow-wrap: anywhere !important" in css
    assert ".cgrpo-after {" in css and "opacity" in css and ".cgrpo-after-label" in css
    assert "#workflow-app { padding-bottom: 72px; }" in css
    assert "padding-left: max(0px, calc(216px" in css  # 196px pill + clearance, from 1100px wide


# ---- seeds in the running-totals card ---------------------------------------------------------------------------
def test_running_totals_show_every_seed_with_its_cost(tmp_path):
    import build_replay as BR
    import fixture_data as F

    data = F.build_fixture_replay(tmp_path / "fx", n_items=6)
    run = data["meta"]["sources"]["train_cgrpo"]["run_id"]
    led = {"train_cgrpo": 20.0, "train_g32": 40.0, "eval_g32": 12.0, "eval_cgrpo": 11.0}
    s0 = F.write_seed_dir(tmp_path / "a", run, "INCONCLUSIVE", {**led, "eval_base": 10.0}, d_pp=-2.5, k_bar=9.5)
    s1 = F.write_seed_dir(tmp_path / "b", "seed1", "FALSIFIED", led, d_pp=-3.6, k_bar=8.9)
    BR.add_seed_summaries(data, [s0, s1])
    rp2 = RV.Replay(data)
    item, _ = RV.node_item(rp2, 2)
    outs = [RV.node_policy(rp2, a, item)[0] for a in ("base", "g32", "cgrpo")]
    bud, _ = RV.node_budget(rp2, outs[2])
    ver, _ = RV.node_verify(rp2, *outs)
    cmp_, _ = RV.node_compare(rp2, ver, bud)
    _, md = RV.node_aggregate(rp2, cmp_)
    flat = md.replace("\u00a0", " ")  # the table keeps "Seed 0" unbroken with no-break spaces
    assert "\u00a0" in md
    assert "INCONCLUSIVE" in md and "FALSIFIED" in md and "$83.00" in flat and "$93.00" not in flat
    assert "The 2 seeds disagree" in md and "$83.00 per verdict" in md and "$166.00" in md and "for 2 verdicts" in md
    assert f"Base-model eval, not part of any verdict: {run} $10.00." in md and "(5 runs)" not in flat
    assert "-2.50" in md and "-3.60" in md and "8.90" in md
    assert f"Per-item outputs and the rollout replay above: {run} only." in md
    assert EM_DASH not in md
    data["meta"]["seeds"][1]["verdict"] = "INCONCLUSIVE"
    _, agree = RV.node_aggregate(RV.Replay(data), cmp_)
    assert "The 2 seeds agree: INCONCLUSIVE." in agree
