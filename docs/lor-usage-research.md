# Lor usage plan: one account, $100, web app

Status: plan for approval (PLAN.md v34, s6.4 step 4 and s7). Nothing has run on Lor. Revised Dec 7 after reading the Lor docs (login-gated; local capture of 83 pages, untracked).

## Decisions

- **Web app only.** All Lor work runs in the web app at `lor.mirendil.dev`. No CLI install and no `lor login` on this laptop.
  - The docs say `lor login` must not run on a machine where Lor agents run tool calls.
  - The only installer is `install.sh` (macOS, Linux or WSL), and it also connects the machine as a Lor computer.
  - This laptop has no Linux distro in WSL.
- **One account, `$100`.** There is no account B or C.
- **The packed C-GRPO seeds moved to Modal W4.** Lor's old L7 needed an 8x H100 node for hours (about `$172`), which is more than the account holds. Seeds 2-7 now run on W4.

## What the Lor docs say (and do not say)

- **Computers.** Tool calls need a computer.
  - Cloud computers are **Lor Computer** and **Fresh computer** (Preview). They "may not be enabled for every account": check **Settings > Computers**.
  - Without one, the web app is chat-only.
- **`lor compute` bills per whole node.** A 1-GPU job alone on an 8-GPU node is billed 8 GPU-hours each hour (Compute > Cost).
  - GPU instances bill until stopped or expired (default 1 day). Jobs stop billing when they end.
  - A `lor vm` GPU virtual machine bills per requested GPU (plus vCPUs and memory) instead, but it keeps billing until it is deleted. VMs "may not be enabled for every account".
- **No GPU prices in the docs.** The `$4/GPU-h` (8x H100 = `$32/h`) and "1x L4 is cheap" figures come from a competitor's trace (docs/02), not from Lor. S0 reads the real prices (`lor compute`, `lor vm limits`) before any GPU job.
- **Approvals.** Each GPU run opens an approval card with an estimated cost. An agent's job without a runtime estimate fails. **Approve compute runs automatically** must stay off.
- **Credits** (org card, docs/01): `$100` for participants after the first 500, valid one month from redemption, covers tokens and compute. Model token prices are not documented.

## Jobs (priority order; each cap is all-in: tokens plus any compute)

| # | Job | Runs on | Cap | Status |
|---|---|---|---|---|
| S0 | Smoke: one short self-contained task. Measures token cost per session and reads GPU and VM prices | Chat, plus a computer if enabled | $1 | Ready after setup |
| L1 | C-GRPO seed-0 log audit by a fresh agent (reads the saved logs and verdict inputs, not our conclusion) | Chat or CPU | $8 | Blocked until seed 0 has logs |
| L2 | **Blind re-implementation** of the LYNX exit rule and `c=0.90` verdict from `paper-only-spec.md`, over our saved per-cue features, labels and probe scores (no rollouts regenerated) | CPU on a Lor computer | $12 | Blocked until `paper-only-spec.md` exists and minimal has saved data |
| L5 | E5 explainer evidence bullets (prose stays with the user) | Chat | $5 | Blocked until results |
| L3 | Falsification probes from saved outputs | CPU | $15 | Only if a verdict is FALSIFIED |
| - | Token reserve | - | $30 | Not spent by any job above |
| - | Contingency | - | $25 | Only with the user's approval |

Total planned: $96, with $4 unallocated.

**Why L2 changed:** "re-run LYNX at `c=0.90` on 1x L4 for `$12`" cannot regenerate 1,319 GSM8K traces with a 13,000-token cap. Per-node billing makes that worse. A blind re-implementation over the saved per-cue data is the independent check that fits the budget.

## Setup (user, once)

1. Sign in at `lor.mirendil.dev` in the browser.
2. **Settings > Computers:** look for a **Lor Computer** section or a **Fresh computer** entry.
   - If neither is there, L2 and L3 drop.
   - L1, L5 and S0 can still run as chat.
3. **Settings > Billing:** confirm `$100`, record the redemption date (it expires one month later), and set a spending limit below the balance.
4. **Settings > Notifications:** keep **Approve compute runs automatically** off.
5. Log the balance before and after each session in `logs/lor.txt`.

## Rules for every session

- One fresh chat per job, with the brief as the first message.
  - L1 and L2 briefs state what the agent may read and never include our conclusion.
- GPU only as a `lor compute` job with an estimated runtime. Never a GPU instance, and never an 8x node.
- Stop the session at its cap.
- Export the chat trace after each job and scrub it (account IDs, emails, tokens, paths) before it enters the repo. No Lor run is listed as "ran on Modal".
- Spend what is left before the expiry, or list it as unused in `REPORT.md` at the Dec 11 closing check.
