"""The pure helpers of qa_playwright.py (no browser): overlap check, viewport check, the one ignored console 404."""
from __future__ import annotations

import qa_playwright as QA


def box(label, x, y, w, h):
    return {"label": label, "x": x, "y": y, "right": x + w, "bottom": y + h}


def test_overlapping_pairs_finds_overlaps_and_ignores_touching_edges():
    a, b, c = box("a", 0, 0, 100, 100), box("b", 50, 50, 100, 100), box("c", 100, 0, 50, 40)
    assert QA.overlapping_pairs([a, b]) == [("a", "b")]
    assert QA.overlapping_pairs([a, b, c]) == [("a", "b")]  # b spans x 50-150 but starts below c (y 50 vs 0-40)
    assert QA.overlapping_pairs([a, c]) == []  # c starts where a ends
    assert QA.overlapping_pairs([box("p", 0, 0, 10, 10), box("q", 0, 10, 10, 10)]) == []


def test_canvas_problems_flags_overlap_count_and_off_screen_nodes():
    ok = [box(f"n{i}", 10 + 70 * i, 10, 60, 50) for i in range(20)]
    assert QA.canvas_problems("t", 1440, 900, ok) == []
    assert any("expected 20" in p for p in QA.canvas_problems("t", 1440, 900, ok[:19]))
    bad = ok[:19] + [box("late", 20, 20, 80, 50)]
    assert any("overlap" in p and "late" in p for p in QA.canvas_problems("t", 1440, 900, bad))
    far = ok[:19] + [box("far", 1500, 10, 80, 50)]
    assert any("outside the default view" in p for p in QA.canvas_problems("t", 1440, 900, far))
    assert not any("outside" in p for p in QA.canvas_problems("t", 375, 812, far))  # phone: canvas min zoom 15%


def test_pill_problems():
    pill = {"x": 16, "y": 850, "right": 195, "bottom": 884}
    clear = {"x": 292, "right": 800, "y": 800, "h": 200}
    under = {"x": 112, "right": 700, "y": 800, "h": 200}
    assert QA.pill_problems("t", pill, [clear]) == []
    assert len(QA.pill_problems("t", pill, [under])) == 1
    assert QA.pill_problems("t", None, [])


def test_only_the_org_avatar_404_is_ignored():
    url = "https://huggingface.co/api/users/Neurips-2026-MLIntern-Repro/avatar"
    msg = "Failed to load resource: the server responded with a status of 404 ()"
    assert QA.is_ignored_console_error(msg, url)
    assert not QA.is_ignored_console_error(msg, url + "x")
    assert not QA.is_ignored_console_error(msg, "https://huggingface.co/api/users/someone-else/avatar")
    assert not QA.is_ignored_console_error(msg, "http://127.0.0.1:7862/missing.js")
    assert not QA.is_ignored_console_error("Uncaught TypeError: x is undefined", url)
    assert not QA.is_ignored_console_error(msg, "")
