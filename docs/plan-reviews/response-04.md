# Response to Independent Plan Audit (`review-04.md`)

**Target revised:** [PLAN.md](file:///C:/Dev/NeuripsXMLIntern/.claude/worktrees/hackathon-research/docs/PLAN.md) (`v4` -> `v5`, 2026-12-05)
**Audit source:** [review-04.md](file:///C:/Dev/NeuripsXMLIntern/.claude/worktrees/hackathon-research/docs/plan-reviews/review-04.md) (Score: 9/10; 0 MUST-FIX, 3 SHOULD-FIX)

---

## MUST-FIX Items

None in `review-04.md`.

---

## SHOULD-FIX Items

1. **Core budget lower-bound arithmetic typo (`PLAN.md` Section 1.3, Section 6 Phase 2, Section 7)**
   - **Status:** Accepted and fixed.
   - **Changes made:**
     - Updated Section 1.3 budget compliance from `$119-147` (reserve `~$203-231`) to **`$114-147`** (reserve **`~$203-236`** against the `~$350` pool).
     - Updated Section 6 Phase 2 cumulative core total from `$119-147` to **`$114-147`** (`~$6-7` Phase 1 smoke + `~$107-140` Phase 2).
     - Updated Section 7 cumulative column across all rows: Row 2 `$80-97`, Row 3 `$82-99`, Row 4 **`$114-147 (Core Total)`**, Row 5 `$147 - $281`, and Row 6 `$157 - $296`.

2. **`requirements-container.txt` relative path in T5 (`PLAN.md` Section 4.1, Section 6 Phase 1, Section 8 Test T5)**
   - **Status:** Accepted and fixed.
   - **Changes made:**
     - Updated Section 4.1, Section 6 Phase 1 (Tasks 1 and 3), and Section 8 Test T5 to specify `Path(__file__).parent / "requirements-container.txt"` inside `modal.Image.pip_install_from_requirements(...)` (with `modal` and `pathlib.Path` as the only top-level imports in `repro_cgrpo.py` and `repro_lynx.py`), ensuring identical resolution whether launched from repo root (`modal run ... cgrpo-repro/repro_cgrpo.py`) or inside the cloned Space directory during T5.

3. **`<W1>` single-workspace headroom (`PLAN.md` Section 6 Phase 0 Task 1, Section 7 Hard Stop Rule 1)**
   - **Status:** Accepted and fixed.
   - **Changes made:**
     - Updated Phase 0 Task 1 to explicitly verify the exact remaining credit balance on `<W1>`, `<W2-profile>`, and `account3`, and to enforce the `$15` C-GRPO `Ave@32` eval cap strictly if `<W1>` has a `$100.00` limit without a `$30` Starter grant `[INFERRED]`.
     - Updated Section 7 Hard Stop Rule 1 to flag the `$3-20` headroom on `<W1>` (`$80-97` vs `$100.00` `[INFERRED]`) and require strict enforcement of the `$15` eval cap unless `>= $120` credit is verified.
