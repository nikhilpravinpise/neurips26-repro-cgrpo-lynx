# Response 23: to `review-23-haiku.md` (plan v23)

**Plan file:** `docs/PLAN.md`, revision v23, 40,944 bytes (`wc -c`; under the 40,960-byte target). Scratch checks: `%USERPROFILE%\.claude\jobs\4893aafc\tmp\scratch-plan`.

**Primary-source checks run for this response (Dec 5-6):**
- GitHub licence endpoint for `farukakgul/LYNX`: `404` (review M1 and docs/09 s2.4 agree).
- PyPI `gitleaks`: `404`. GitHub release `gitleaks/gitleaks` tag `v8.30.1`: `200`.
- PyPI `harbor` 0.28.0: `requires_python >=3.12`.
- PyPI `vllm` 0.6.1: requires `torch==2.4.0`, `transformers>=4.43.2`. PyPI `vllm` 0.34.0: requires `torch==2.14.0`, `transformers<5.23.0,>=5.16.1`.
- `modal profile list`: two profiles, `<W1>` and `<W2-profile>`. The `<W2-profile>` profile maps to a workspace whose name differs from the profile name. v22 treated the profile name as the workspace name; v23 uses profile names in commands and says so. No workspace name is written into tracked files.
- `hf upload --help` (hf 2.2.0): `REPO_ID [LOCAL_PATH] [PATH_IN_REPO]`, `--type space`, `--private/--no-private`.
- `trackio` not installed locally (`find_spec` returns None). `lor` does not appear in `tmp\inventory.txt`.
- Verdict-power cells recomputed with `NormalDist` (scratch). n=1,319: unpaired D=0 34.3%, paired 51.6%, unpaired D=+2.4 79.9%, paired 94.9%. n=400: unpaired D=0 13.5%, paired 19.6%, unpaired D=+2.4 33.8%, paired 51.0%.
- docs/02 lines checked: 33 (Lor credits), 66 (sandbox-first guard), 71 ($0.00 budget), 194 (`l4x1` $0.80/h), 197 (`a100-large` $2.50/h), 277 (HTTP 429 on an unauthenticated check), 452 (Starter 10 GPU ceiling), 533-535 and 582 (Maritime LLM credits, not VMs), 585 (OpenAI format), 587-598 (Maritime playbook), 609 ($4/GPU-hr per whole node), 632 (`lor session inspect`), 639 (whole-node billing).
- docs/08 line 342 (row 12) reads "checkpoint every 100 steps; resume logic [UNVERIFIED]". The repo default is 300 steps (docs/08 config table).
- docs/05: section 3 has no subsections.
- docs/10 line 100: Lor credits "cover both model tokens and GPU/TPU compute"; discussion #8 reports tokens spent on agents. Supports M5.
- Org card line 15: "Everything must be public on the Hugging Face Hub". docs/00 line 22: each Modal credit sits in one account.

---

## Must-fix

**M1 (upstream code in traces or REPORT). Addressed.** T8 runs a content-overlap check: every published file and trace line is compared with a clean clone of the pinned upstream tree `e62c6c2`. A shared line of 40 or more non-whitespace characters, or 12 or more consecutive shared tokens, fails until it is rewritten or justified in `REDACTIONS.md`. Generic lines (argparse flags, imports) can be justified rather than blocking forever. Audit transcripts are withheld unless they pass (s6.6, s8 T8, R-LIC-01 / R-UPS-01).

**M2 (third Modal workspace unchecked; no fallback). Addressed, with one change to the reviewer's fallback.**
- G0 step (a) checks for the third profile; if absent, the two-workspace case applies.
- s6.1 gives both peaks. With W3 absent, Seed 1 runs beside Seed 0 on W1 only if W1 holds `>= $203.20`. W1 peaks at 8 H100 at 09:15-09:30 and again at ~21:00-21:25 (both G=32 evals, 4 shards each); both are under 10. (v22's "then 6" omitted the second eval overlap; corrected.)
- **Not adopted as default:** the reviewer's serial W1 fallback. Serial saves no money and only matters if G0 measures a lower ceiling; it is kept as that fallback. Timing check: a W1 run starting ~21:25 with 12.1 h of work ends about 09:30 the next morning.

**M3 (Row D and residual rows not tied to the funding rule). Addressed.** Residual rows carry their rule letter in s6.1 and s6.4. Rules A-D are exclusive and first-match (s7); non-firing rows are struck and logged. The unconditional Row D entry is gone.

**M4 (Lor L7 has no runtime gate). Addressed, with corrected numbers.** Gate LT1 (s6.3 step 6; s8): `1x L4` import smoke with the T1 lock hash, then one seed for 20 steps on the 8x H100 node with a `$6.00` cap. The reviewer's "10 minutes at $32/h" is $5.33, above the $5 stop it proposed, so the node is stopped at 9 minutes (`9 x $32/60 = $4.80`). L7 launches only after LT1 passes. Image transfer is named in s4.1 (clone at the recorded commit plus `uv pip sync`; `[UNVERIFIED until LT1]`).

**M5 (Lor agent tokens not in the ledger). Addressed, with a different stop rule.**
- Every Lor cap is all-in (compute plus agent tokens) (s7).
- The reviewer's "no new session once 50% of the Lor balance is spent" conflicts with reserving L7 first: a global 50% trigger can spend account A's L7 reserve on small sessions. The plan uses a per-account reservation: account A holds LT1 and L7 (`$181.00`); accounts B and C hold the small sessions (`$90.00`). A session starts only if its account's remaining balance covers its own cap plus the unstarted reservations on that account (s6.4 step 3). This keeps the reviewer's goal: L7 reserved first, no unbounded token spend.

---

## Should-fix

**S1 (Maritime credits and VM hosting). Accepted; fixed decision respected.** The grant is LLM credits (docs/02 lines 533-535, 582); VMs need a paid tier or card-backed trial. G0 step (c) is a Maritime box test that must not add a card or start a trial or paid tier (if the flow requires either, the result is recorded as fail). On fail, the `$30` hosting line moves to Maritime LLM baselines and judges (docs/02 lines 587-598). This keeps the fixed decision (credits usable for hosting if the mechanism works) and adds a tested fallback rather than re-opening it.

**S2 (Lor L4 rate cited to HF `l4x1`). Accepted.** The `$0.80/h` is docs/02 line 194 (HF `l4x1`). Removed from the L2 row; G0 step (d) records Lor's `1x L4` rate from a session's cost output. The $15 L2 cap is kept.

**S3 (ML Intern $0 budget and sandbox guard). Accepted.** G0 step (e): budget `$5` E-ML and `$1` triage (default `$0.00`, docs/02 line 71); `hf_sandbox` on `a100-large` created or the guard lift recorded (docs/02 line 66); `cpu-basic` smoke first. Both count inside the `$5`.

**S4 (DEER image vs "one shared image"). Partly rejected, with evidence.** The plan keeps two LYNX images under one runner pattern (s4.1). PyPI: `vllm==0.6.1` requires `torch==2.4.0`; `vllm==0.34.0` requires `torch==2.14.0`. Running the DEER baseline on the newer engine would change the baseline (R-MIS-07). The swap is not tested. The exception is stated, which meets the fixed decision.

**S5 (gitleaks not on PyPI). Accepted.** PyPI returns 404; GitHub release `v8.30.1` returns 200. Install the release binary with its checksum outside any venv (s6.2 step 6). The v22 "verified 8.30.1" claim is removed in both s5 and s6.2 step 6.

**S6 (harbor needs Python 3.12). Accepted.** `harbor==0.28.0` runs in `.venv-harbor` (s6.2 step 6, s4.3; T3).

**S7 (Lane L visitor quota). Accepted, and extended.** Lane L uses an owner token stored as a Space secret (s3.4). Added a call counter, a per-visitor rate limit and a kill switch at `$5.00`. The counter is **persisted** (Space storage or a private Hub dataset), so a restart cannot reset the cap; T6 tests the one-call cap and a forced restart; hard stop 7 and R-LAN-01 cite it. An in-memory counter would have let the cap reset on every Space restart, so this is a correction to the earlier suggestion.

**S8 (Lane L model not named). Accepted, with a narrower claim.** G3 names the served model and labels Lane L "served model + Seed 0 calibrated threshold, not the trained LoRA". Whether Inference Providers serve our LoRA is `[UNVERIFIED]`; the plan does not assume it.

**S9 (Lane R is a replay). Partly accepted.** Disclosure is added (s3.4; R-WF-01; s10). Lane L is not made mandatory for the Best workflow entry: its availability depends on an unverified HF path and on G3, and a mandatory live lane would tie the entry to that path. Lane R stays the always-built fallback.

**S10 (`lor` CLI not in the inventory). Accepted.** G0 step (d): `lor --help` and `lor session inspect --help`, logged. If either fails, Lor traces are dropped and Lor is not listed on the form.

**S11 (Agents.md rule 5 not applied to the Lor fan-out). Accepted, moved to G0.** One user approval at G0 covers every fan-out: up to 4 subagents, Lor L1-L7, ML Intern, Maritime (s2.2 rule 5; s6.2 G0 (g)).

**S12 (T8 denylist incomplete). Accepted, with a privacy constraint.** The denylist (gitignored `.local-denylist.txt`) gains the Modal workspace and profile names, token prefixes, `C:\Users\`, the email, the upstream repo path and an anchored app-ID pattern (s6.2 step 4; docs/13 R-RUL-03). The plan and this response name the second workspace only as the workspace behind the `<W2-profile>` profile.

**S13 (429 treated as flake). Accepted.** T9 retries HTTP 429 with backoff; a persistent 429 is "not checked", never a pass; re-run Dec 13 (s6.6 step 3, s8 T9). docs/02 line 277 records the 429.

**S14 (citations and table). Accepted; all four corrected.**
- The public-artifact rule cites the org card "Rules" (line 15), not docs/10 s7.
- s1.1 cites `docs/05 s3` (section 3 has no subsections).
- The T4 fail branch quotes docs/08 line 342 exactly and gives the repo default as 300 steps.
- Verdict-power cells: n=400 D=0 unpaired 13.5% and paired 19.6%, shown as 14% and 20%. The other six cells match the recomputation above.

**S15 (per-account balances may not fit W1). Accepted.** s6.1 and s7 give the decision: W1 needs `>= $108.20` for core and `>= $203.20` to host Seed 1; otherwise the balances decide which rule fires, and the split is disclosed.

**S16 (judge re-run runtime). Accepted.** The `--smoke` path is the documented judge route; T7 checks both READMEs state it and that it runs under 10 h (docs/13 R-JDG-01).

**S17 (Lor credit expiry). Accepted.** Claim date and expiry recorded in `logs/credits.txt`; L2 and L7 must finish inside the window (s6.2 step 2). The expiry is "under potential revision" (docs/10 s7), so the plan records it rather than assuming it.

---

## Implementation notes

- **I-1 (harbor Py 3.12).** Accepted; see S6.
- **I-2 (torch 2.5.1 index URL).** Accepted: s4.3 names `--index-url https://download.pytorch.org/whl/cu121`; T1's import smoke gates it.
- **I-3 (harbor `oracle` / `nop` names).** Accepted as G0 step (f): `harbor run --help`.
- **I-4 (trackio export).** Accepted: `trackio export --format lean` is marked `[UNVERIFIED until G0]`; `trackio` is not installed locally, so the JSON commands are also unrun here.
- **I-5 (cutting each Space from the monorepo).** Accepted: s4.2 names the method (copy to an empty directory, then `hf upload T0X1N/<id> <folder> . --type space`); flags checked with `hf upload --help`.
- **I-6 (timeouts).** Kept (`16,700 s` and `50,300 s`) and labelled as rounded down; `16,783 s` and `50,349 s` would be about `$0.10` over cap, as the reviewer computed.
- **I-7 (`gr.Workflow` media ports).** Stated in s6.5 step 1 (multi-output or media ports declared in the JSON). Note: the plan does not say T6 catches a missing declaration; T6 exercises the Workflow, which is the only check here.
- **I-8 (10-GPU ceiling).** Kept `[UNVERIFIED until G0]` with the queue fallback (s6.1; G0 (a)).
- **I-9 ("Publish Trace" label).** Kept `[UNVERIFIED label]`.

---

## Size and cuts

The plan is **40,944 bytes**, under the 40,960-byte target from the project context. Reaching it took several rounds. Cuts were to prose and duplicates: the file-by-file tree became a folder list; secondary pins moved to the lockfiles (the binding constraints stay in s4.3); CLI defaults moved to code and `T7`; the slug and app-ID regexes moved to the scan script and the local denylist; a duplicate launch line and a duplicate demo section were merged. Every gate, cap, rule, citation and credit assignment kept.

Restored after a diff check against v22 (advisor review): the W2 ceiling fallback; the R-CMP-07 and R-REP-06/07 risks (merged into R-BUD and R-MIS rows); the `workflow.json` canvas rule (Agents.md rule 2); the "A100-80GB if approved" recovery; the Community Choice line.

## Fixed decisions (not re-opened)

- **All credits usable now:** Modal (W1, W2, W3 if found) is primary compute; HF (E-ML, Lane L, E4 3B GRPO), Maritime (M-audit, E4 hosting or baselines, anti-hack judges) and Lor (LT1, L7, L1-L5, L2) each have a ledger (s7). Pool subtotals: Modal core `$153.71`; Modal residual at most `$155` (rule A); HF `$25.00`; Maritime `$45.00`; Lor `$271.00` (account A `$181.00`, accounts B/C `$90.00`).
- **Maximum parallelism:** s6.1 gives the schedule, the critical path (~13.4 h, G=32 arm plus eval) and the speedup (~35.6 h serial / 13.4 h = ~2.7x). Both C-GRPO arms, Seed 0 evals, LYNX stages and Lor sessions run concurrently where dependencies allow.
- **C-GRPO on Modal; one runner pattern per paper:** unchanged (exception for the LYNX DEER image stated in S4).
- **Human prose:** unchanged (s2.1).

## Ledger check (re-added)

- W1: `6.50 + 1.00 + 1.10 + 1.10 + 1.50 + 1.99 + 0.01 = 13.20`; `13.20 + 95.00 = 108.20`. Seed 1 on W1: `108.20 + 95.00 = 203.20`.
- W2: `3.50 + 1.00 + 1.00 + 0.01 = 5.51`; `5.51 + 40.00 = 45.51`.
- Core: `108.20 + 45.51 = 153.71`. Rule A residual: `95.00 + 60.00 = 155.00`; rule D: `2 x 25.00 = 50.00`.
- HF: `5.00 + 5.00 + 15.00 = 25.00`. Maritime: `5.00 + 30.00 + 10.00 = 45.00`.
- Lor account A: `6.00 + 165.00 + 10.00 = 181.00`. Lor accounts B/C: `10 + 10 + 15 + 15 + 40 = 90`. Lor total `271.00`.
- LT1: `9 min x $32/h = $4.80` under the `$6.00` cap.
- Speedup: `5.05 + 18.0 + 12.5 = 35.55 h`; `35.55 / 13.4 = 2.65`, shown as ~2.7x.
