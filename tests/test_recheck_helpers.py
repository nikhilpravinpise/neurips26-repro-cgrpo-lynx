"""Greedy re-check helpers: truncation counting, batching, agreement, ledger rate (pure, no GPU)."""
import pytest

import recheck_helpers as H


def test_trim_generated_keeps_through_first_im_end():
    assert H.trim_generated([5, 6, H.IM_END, H.ENDOFTEXT, H.ENDOFTEXT]) == [5, 6, H.IM_END]
    assert H.trim_generated([5, 6, 7]) == [5, 6, 7]


def test_first_stop_and_cut():
    assert H.first_stop([1, 2, H.ENDOFTEXT, H.IM_END]) == (2, H.ENDOFTEXT)
    assert H.first_stop([1, 2]) == (None, None)
    assert H.cut_at_first_stop([1, H.ENDOFTEXT, 9, H.IM_END]) == [1]
    assert H.cut_at_first_stop([1, 2, 3]) == [1, 2, 3]


def test_truncation_flags_three_cases():
    clean = H.truncation_flags([1, 2, H.IM_END])
    assert clean["no_stop"] is False and clean["missing_im_end"] is False and clean["via_endoftext"] is False
    assert clean["missing_im_end_stop2"] is False
    # clean stop on endoftext: strict count says not truncated, the 151645-only count says truncated
    eot = H.truncation_flags([1, 2, H.ENDOFTEXT, 3, 4])
    assert eot["no_stop"] is False and eot["missing_im_end"] is True and eot["via_endoftext"] is True
    assert eot["missing_im_end_stop2"] is True
    assert eot["first_stop_pos"] == 2 and eot["first_stop_id"] == H.ENDOFTEXT
    cut = H.truncation_flags([1, 2, 3])
    assert cut["no_stop"] is True and cut["missing_im_end"] is True and cut["via_endoftext"] is False
    assert cut["missing_im_end_stop2"] is True


def test_first_stop_wins_when_both_ids_present():
    f = H.truncation_flags([1, H.ENDOFTEXT, 2, H.IM_END])
    assert f["via_endoftext"] is True and f["no_stop"] is False and f["missing_im_end"] is False


def test_extract_completion_matches_loops_extract():
    assert H.extract_completion("PROMPT answer", "PROMPT") == " answer"
    assert H.extract_completion("other", "PROMPT") == "other"


def test_ours_batches_mirror_two_shards_of_four():
    b = H.ours_batches(10, 4, shards=2)
    # shard 0 holds 0,2,4,6,8 ; shard 1 holds 1,3,5,7,9
    assert b == [[0, 2, 4, 6], [8], [1, 3, 5, 7], [9]]
    assert sorted(p for batch in b for p in batch) == list(range(10))


def test_ours_batches_limit_is_per_shard():
    b = H.ours_batches(100, 4, shards=2, limit=16)
    assert sum(len(x) for x in b) == 16 and all(len(x) <= 4 for x in b)


def test_test_order_batches():
    assert H.test_order_batches(7, 3) == [[0, 1, 2], [3, 4, 5], [6]]
    assert H.test_order_batches(100, 16, limit=32) == [list(range(16)), list(range(16, 32))]


def _item(hit_full, hit_stop2, no_stop, missing, via):
    return {"hit_full": hit_full, "hit_stop2": hit_stop2, "no_stop": no_stop,
            "missing_im_end": missing, "via_endoftext": via, "missing_im_end_stop2": no_stop or via}


def test_summarize_items():
    items = [_item(1, 1, False, False, False), _item(0, 1, False, True, True), _item(0, 0, True, True, False),
             _item(1, 1, False, False, False)]
    s = H.summarize_items(items)
    assert s["n_items"] == 4 and s["n_correct_full"] == 2 and s["n_correct_stop2"] == 3
    assert s["acc_full"] == pytest.approx(0.5) and s["acc_stop2"] == pytest.approx(0.75)
    assert s["n_no_stop"] == 1 and s["n_missing_im_end"] == 2 and s["n_via_endoftext"] == 1
    assert s["trunc_no_stop"] == pytest.approx(0.25) and s["trunc_missing_im_end"] == pytest.approx(0.5)
    assert s["trunc_missing_im_end_stop2"] == pytest.approx(0.5)
    assert H.summarize_items([])["acc_full"] is None


def test_agreement_joins_on_common_keys_only():
    a = {0: 1, 1: 1, 2: 0, 3: 0, 9: 1}
    b = {0: 1, 1: 0, 2: 1, 3: 0, 7: 1}
    g = H.agreement(a, b)
    assert g == {"n_common": 4, "both_correct": 1, "only_first": 1, "only_second": 1, "both_wrong": 1,
                 "agree": 2, "agree_share": 0.5}
    assert H.agreement({}, {})["agree_share"] is None


def test_text_identity_strips_whitespace():
    g = H.text_identity({0: " abc", 1: "x"}, {0: "abc\n", 1: "y", 2: "z"})
    assert g == {"n_common": 2, "n_identical": 1, "identical_share": 0.5}


def test_no_newline_prompt_drops_only_the_final_newline():
    up = "Solve it.\nProblem: q\nAnswer:\n"
    assert H.no_newline_prompt(up) == "Solve it.\nProblem: q\nAnswer:"
    with pytest.raises(AssertionError):
        H.no_newline_prompt("no answer marker")


def test_summarize_reports_alt_scorer_only_when_present():
    base = _item(1, 1, False, False, False)
    assert "acc_full_vg" not in H.summarize_items([base])
    alt = dict(base, hit_full_vg=0, hit_stop2_vg=1)
    s = H.summarize_items([alt])
    assert s["n_correct_full_vg"] == 0 and s["n_correct_stop2_vg"] == 1


def test_mcnemar_exact_p_known_values():
    assert H.mcnemar_exact_p(0, 0) == 1.0
    assert H.mcnemar_exact_p(5, 5) == 1.0
    assert H.mcnemar_exact_p(0, 10) == pytest.approx(2 * 0.5 ** 10)
    assert H.mcnemar_exact_p(10, 0) == H.mcnemar_exact_p(0, 10)
    # n=10, k=2: tail = (1 + 10 + 45) / 1024, doubled
    assert H.mcnemar_exact_p(2, 8) == pytest.approx(2 * 56 / 1024)


def test_paired_compare_uses_common_items_only():
    # base covers 0..5, other covers 2..7: common = 2..5, so accuracies must be over those four items
    base = {0: 1, 1: 1, 2: 1, 3: 0, 4: 1, 5: 0}
    other = {2: 0, 3: 0, 4: 1, 5: 1, 6: 1, 7: 1}
    r = H.paired_compare(base, other, b=500, seed=3)
    assert r["n_common"] == 4
    assert (r["n_correct_base"], r["n_correct_other"]) == (2, 2)
    assert r["acc_base_pct"] == pytest.approx(50.0) and r["acc_other_pct"] == pytest.approx(50.0)
    assert (r["only_base"], r["only_other"]) == (1, 1)
    assert r["delta_pp"] == pytest.approx(0.0) and r["mcnemar_p"] == 1.0
    assert r["delta_lo"] <= r["delta_pp"] <= r["delta_hi"]


def test_paired_compare_sign_and_interval():
    base = {i: 0 for i in range(200)}
    other = {i: int(i < 30) for i in range(200)}  # 30 items flip to correct, none the other way
    r = H.paired_compare(base, other, b=1000, seed=0)
    assert r["delta_pp"] == pytest.approx(15.0)
    assert 0 < r["delta_lo"] < 15.0 < r["delta_hi"]
    assert r["only_other"] == 30 and r["only_base"] == 0 and r["mcnemar_p"] < 1e-6
    with pytest.raises(ValueError):
        H.paired_compare({0: 1}, {1: 1})


def test_endoftext_ending_is_a_clean_stop_not_truncation():
    # the seed-0 adapter ends answers with 151643 and keeps generating (eos is 151645 only): never missing a stop
    ids = [10, 11, H.ENDOFTEXT] + [12] * 10
    f = H.truncation_flags(ids)
    assert f["missing_im_end"] is True and f["no_stop"] is False and f["via_endoftext"] is True


def test_analyzer_contrast_restricts_to_the_subset_and_chain_telescopes():
    import recheck_analyze as RA

    maps = {
        "X": {i: int(i % 2 == 0) for i in range(100)},
        "Y": {i: int(i % 4 == 0) for i in range(100)},
        "Z": {i: int(i % 8 == 0) for i in range(50)},  # a partial config, as R is
    }
    sub = list(range(50))
    c = RA.run_contrast(maps, "X", "Y", sub, b=200)
    assert c["n_common"] == 50 and c["acc_base_pct"] == pytest.approx(50.0) and c["acc_other_pct"] == pytest.approx(26.0)
    full = RA.run_contrast(maps, "X", "Z", None, b=200)
    assert full["n_common"] == 50  # Z only covers 50 items; common-key accuracy, not each side's own total
    contrasts = {"s1": RA.run_contrast(maps, "X", "Y", sub, b=200), "s2": RA.run_contrast(maps, "Y", "Z", sub, b=200)}
    ch = RA.chain_table(contrasts, ["s1", "s2"])
    assert ch["sum_delta_pp"] == pytest.approx(ch["end_pct"] - ch["start_pct"])


def test_analyzer_prefix_match_share():
    import recheck_analyze as RA

    r = RA.prefix_match_share({0: " abcdef", 1: "xyz"}, {0: "abcXYZ", 1: "xyz", 2: "q"}, n_chars=3)
    assert r == {"n_common": 2, "n_chars": 3, "n_match": 2, "share": 1.0}
