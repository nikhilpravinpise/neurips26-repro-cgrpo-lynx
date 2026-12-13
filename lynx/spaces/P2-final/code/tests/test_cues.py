import cues as C
import protocol as P
import pytest
import subsets as S


def pieces(text, size=3):
    return [text[i : i + size] for i in range(0, len(text), size)]


def test_whole_word_case_insensitive():
    text = "ok. Hmm, let me WAIT... Alternatively, await waiting hmmm Waits wait-what"
    got = [(c.word, text[c.start : c.end]) for c in C.find_cues(text)]
    assert got == [("hmm", "Hmm"), ("wait", "WAIT"), ("alternatively", "Alternatively"), ("wait", "wait")]


def test_cue_token_contains_first_char_and_lookahead_cost():
    ps = ["So", " the", " answer", ".", " Wait", ",", " let", " me", " check"]
    ev = C.cue_events(ps, 25)
    assert len(ev) == 1
    e = ev[0]
    assert e.token_idx == 4  # the " Wait" token
    # char after the word is "," in token 5 -> 6 thinking tokens consumed (cue + lookahead)
    assert e.exit_think_tokens == 6


def test_cue_ending_the_text_consumes_all_tokens():
    ev = C.cue_events(["a", " b", " Wait"], 25)
    assert ev[0].token_idx == 2 and ev[0].exit_think_tokens == 3


def test_cue_inside_larger_token_is_attributed_to_that_token():
    ev = C.cue_events(["foo", "(Wait", ")", " x"], 25)
    assert ev[0].token_idx == 1


def test_first_events_only():
    text = "wait " * 40
    ev = C.cue_events(pieces(text), 25)
    assert len(ev) == 25 and [e.event for e in ev] == list(range(25))
    assert ev[0].token_idx < ev[-1].token_idx


def test_char_to_token_outside():
    with pytest.raises(ValueError):
        C.char_to_token([(0, 2), (2, 4)], 4)


def test_forced_answer_brace_matching():
    assert C.forced_answer("42}") == ("42", True)
    assert C.forced_answer("\\frac{1}{2}} trailing") == ("\\frac{1}{2}", True)
    assert C.forced_answer("12") == ("12", False)
    assert C.forced_answer("\\frac{1}{2") == ("\\frac{1}{2", False)


def test_forced_answer_token_count_through_closing_brace():
    n, ans, closed = C.forced_answer_token_count(["\\frac", "{", "1", "}{", "2", "}", "}", " extra"])
    assert (n, ans, closed) == (7, "\\frac{1}{2}", True)
    n, ans, closed = C.forced_answer_token_count(["1", "2", "3"])
    assert (n, closed) == (3, False)
    n, ans, closed = C.forced_answer_token_count(["7}", "tail"])
    assert (n, ans, closed) == (1, "7", True)


def test_last_boxed():
    assert C.last_boxed("so \\boxed{3} then \\boxed{\\frac{1}{2}}") == "\\frac{1}{2}"
    assert C.last_boxed("no box, answer 4") is None
    assert C.last_boxed("\\boxed{open") is None
    assert C.last_boxed("\\boxed{5} and \\boxed{unclosed") == "5"


def test_subsets_nested_disjoint_deterministic():
    for cat in P.MATH_CATEGORIES:
        n = 1000
        mini = S.draw(n, cat, "minimal")
        full = S.draw(n, cat, "full")
        rest = S.draw(n, cat, "full-rest")
        assert (len(mini["train"]), len(mini["calib"])) == (140, 70)
        assert (len(full["train"]), len(full["calib"])) == (400, 200)
        assert set(mini["train"]) < set(full["train"]) and set(mini["calib"]) < set(full["calib"])
        assert not set(full["train"]) & set(full["calib"])
        assert not set(mini["train"]) & set(full["calib"])
        assert not set(mini["calib"]) & set(full["train"])
        assert set(rest["train"]) | set(mini["train"]) == set(full["train"])
        assert len(rest["train"]) == 260 and len(rest["calib"]) == 130
        assert S.draw(n, cat, "minimal") == mini
    assert S.draw(1000, "algebra", "minimal") != S.draw(1000, "geometry", "minimal")


def test_subset_needs_600_rows():
    with pytest.raises(ValueError):
        S.draw(599, "algebra", "full")
