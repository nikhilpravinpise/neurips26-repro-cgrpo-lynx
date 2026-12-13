# Response to External Audit (`review-02.md`)

**Plan revision:** [`docs/PLAN.md`](../PLAN.md) v3 (2026-12-05)  
**Review addressed:** [`docs/plan-reviews/review-02.md`](review-02.md)

---

## 1. MUST-FIX Items

None reported in `review-02.md` (all 9 MUST-FIX items from `review-01.md` were verified resolved).

---

## 2. SHOULD-FIX Items

| # | Review Item | Disposition | How Addressed / Evidence |
|---|---|---|---|
| 1 | **`winget install gitleaks` ambiguity** (Section 6 Phase 0 step 3) | **Accepted & Fixed** | Changed `winget install gitleaks` to `winget install --id Gitleaks.Gitleaks -e` in Phase 0 step 3 so installation is unambiguous and non-interactive (matches `winget search gitleaks --exact` returning both `Gitleaks.Gitleaks` and `Betterleaks.Betterleaks`). |
| 2 | **PowerShell `$LASTEXITCODE` guard on `$HF_TOK` & `--force` on `modal secret create`** (Section 6 Phase 0 step 1, plus step 3) | **Accepted & Fixed** | Added `if ($LASTEXITCODE -ne 0) { throw "Missing cached HF token" }` immediately after both `$HF_TOK = python -c ...` calls (Phase 0 step 1 and step 3), and added `--force` to `modal secret create huggingface ...` (verified via `modal secret create --help`) so re-runs do not fail on existing secrets. |
| 3 | **Exact `trackio sync` command** (Section 6 Phase 2 step 3) | **Accepted & Fixed** | Added the explicit `modal volume get` + `TRACKIO_DIR` + `trackio sync --project ... --space-id T0X1N/neurips26-conformal-trackio` commands in Phase 2 step 3, matching [`docs/11-toolchain-agentic-stack.md`](../11-toolchain-agentic-stack.md) s2.5. |

---

## 3. Hygiene Verification

- Checked `docs/PLAN.md` and `docs/plan-reviews/response-02.md` for em-dashes (`\u2014`) and en-dashes (`\u2013`): 0 found.
- Only `docs/PLAN.md` and `docs/plan-reviews/response-02.md` were modified.
