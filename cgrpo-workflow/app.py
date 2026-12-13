"""C-GRPO workflow: base vs static GRPO (G=32) vs C-GRPO on one GSM8K item, replayed from saved Modal outputs.

A top-level gr.Workflow (gradio 6.33.0, never inside gr.Blocks). The graph lives in workflow.json
(schema v2); every operator is a bound Python function that reads a precomputed replay (replay.json, built
by build_replay.py). Nothing is generated live: the page says so on every card.
"""
from __future__ import annotations

from typing import Any, Dict, Tuple

import gradio as gr

from replay_view import (
    load_replay,
    node_aggregate,
    node_budget,
    node_compare,
    node_item,
    node_policy,
    node_verify,
    node_whatif,
)

REPLAY = load_replay()

Out = Tuple[Dict[str, Any], str]


def load_item(index: float) -> Out:
    """Node 1: the GSM8K test item (question, gold answer) at this replay index."""
    return node_item(REPLAY, index)


def run_base(item: Any) -> Out:
    """Node 2a: the untrained base model's saved output for the item."""
    return node_policy(REPLAY, "base", item)


def run_static_grpo(item: Any) -> Out:
    """Node 2b: the static GRPO (G=32) policy's saved output for the item."""
    return node_policy(REPLAY, "g32", item)


def run_cgrpo(item: Any) -> Out:
    """Node 2c: the C-GRPO policy's saved output for the item."""
    return node_policy(REPLAY, "cgrpo", item)


def conformal_budget(cgrpo: Any) -> Out:
    """Node 3: the calibrated qhat per k and the rollouts the stopping rule spends on this prompt."""
    return node_budget(REPLAY, cgrpo)


def conformal_whatif(cgrpo: Any, alpha: Any) -> Out:
    """Node 3b: visitor-set alpha; qhat, set sizes and stopping k recomputed over the saved eval samples."""
    return node_whatif(REPLAY, cgrpo, alpha)


def verify_rewards(base: Any, g32: Any, cgrpo: Any) -> Out:
    """Node 4: binary reward {1, 0, -1} for each policy's answer."""
    return node_verify(REPLAY, base, g32, cgrpo)


def compare_side_by_side(verdicts: Any, budget: Any) -> Out:
    """Node 5: correctness, rollouts spent and tokens for the three policies side by side."""
    return node_compare(REPLAY, verdicts, budget)


def aggregate_running(compare: Any) -> Out:
    """Node 6: running accuracy and rollout savings over replay items 0..i, plus cost per verdict."""
    return node_aggregate(REPLAY, compare)


BOUND = [
    load_item, run_base, run_static_grpo, run_cgrpo, conformal_budget, conformal_whatif,
    verify_rewards, compare_side_by_side, aggregate_running,
]

# App view layout plus card styling. Cards: wrap long model output (!important: gradio's own `.md pre` rule has a
# higher specificity and sets white-space: pre, which on a Space cuts long lines off at the card edge instead of
# wrapping them), keep words whole in table cells, scroll wide tables inside the card. Text the model wrote after
# its scored answer is shown dimmed under a small label (classes written by replay_view.completion_markdown).
# Layout: gr.Workflow's app view puts the inputs and Run in the left column and every output card in the right one,
# which leaves the left column empty under Run. From 1100px the row becomes a two-column grid and the outputs
# column dissolves into it (display: contents), so the cards flow in reading order across both columns, starting
# beside the input. The fixed App/Workflow pill (.view-toggle, gradio's own control, bottom left, 16px to 196px
# wide) must never cover content: from 1100px the app is indented so its left edge clears the pill, and at every
# width the page ends with room for it.
# Selectors use only the structural classes gradio sets on the app view (#workflow-app, .workflow-app-body, .row,
# .column, .block), never the hashed svelte-* classes. Cards that have not rendered yet (before the first Run) are
# hidden instead of showing empty outlines.
CSS = """
.prose pre, .prose pre code, .md pre, .md pre code {
  white-space: pre-wrap !important; overflow-wrap: anywhere !important;
}
.cgrpo-after { opacity: 0.55; }
.cgrpo-after pre { border-left: 3px solid rgba(128, 128, 128, 0.5); }
.cgrpo-after-label { font-size: 12px; font-style: italic; opacity: 0.75; margin: 6px 0 2px; }
span.md.prose { display: block; max-width: 100%; overflow-x: auto; }
.prose th, .prose td, .md th, .md td { word-break: normal; overflow-wrap: normal; hyphens: manual; }
#workflow-app .workflow-app-body > .row .block:has(span.md:empty) { display: none; }
#workflow-app .workflow-app-body h1 { font-size: 1.6rem; line-height: 1.3; }
#workflow-app { padding-bottom: 72px; }
@media (min-width: 1100px) {
  #workflow-app { padding-left: max(0px, calc(216px - (100vw - 100%) / 2)); }
  #workflow-app .workflow-app-body > .row {
    display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 16px; align-items: stretch;
  }
  #workflow-app .workflow-app-body > .row > .column:last-child { display: contents; }
  #workflow-app .workflow-app-body > .row > .column:first-child { min-width: 0; }
}
@media (max-width: 600px) {
  #workflow-app .workflow-app-body h1 { font-size: 1.2rem; }
  .prose th, .prose td, .md th, .md td { padding: 3px 5px !important; font-size: 12px !important; }
}
"""

demo = gr.Workflow(graph="workflow.json", bind={fn.__name__: fn for fn in BOUND})

if __name__ == "__main__":
    demo.launch(css=CSS)
