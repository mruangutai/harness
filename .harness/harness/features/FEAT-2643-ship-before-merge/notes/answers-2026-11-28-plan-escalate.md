# Operator rulings on plan run 01 (ESCALATE), 2026-11-28

Each open question from `runs/2026-11-28-01-plan-product/digest.md`, settled with the operator one at a time.

| OQ | Ruling |
|---|---|
| OQ-1 | **D-01 signed.** Shipped = `plan.yaml` reads `done` and the default branch's own `plan.yaml` reads `done`, with T-01 item 1's ref rule (origin first; both refs must agree; any doubt means not shipped). It replaces grilling Q1 because of the kaya FEAT-01 counterexample. |
| OQ-2 | **D-04 approved.** Feature-close distillation runs in the worktree after the operator says "ship" and before finalize. The one PR carries the Expertise changes and merges through `merge-gate.py merge-distill`. |
| OQ-3 | **D-02 dropped, as the lead decided.** The PR number is no longer recorded: `record-pr`, `--pr`, `_record_pr`, `_merged_pr_number` and `_merged_pull_requests` are deleted, and the DEC-200/DEC-203 PR-number paragraphs are struck or retired. |
| OQ-4 | **The operator chose to re-read; all five scope highs hold.** The main session checked T-01 and T-02 against PF-c412, PF-6877, PF-7a23, PF-2fd1 (moot under OQ-3) and PF-145c. They stay `open` in the panel record and are overruled at signature with the reason "fix applied in T-01/T-02; operator re-read verified (OQ-4)". |
| OQ-5 | **D-03 / SC-18 confirmed.** **New scope: abandon and reject are folded into this feature.** At main `0b5aa6e4`, `gh-sync.py abandon --yes` records `abandoned` through `_record_station` into whatever feature directory it is given and prunes `runs/`, but commits nothing, does not refuse worktree paths, and no procedure says how its record reaches the default branch. Its worktree therefore never lands cleanly: the sweep never sees it, or `remove` refuses with `WOULD DISCARD` or `DIFFERS`. Required: abandon (and reject, if it writes a terminal record the same way; pm to verify) write and commit their terminal record on the feature branch, as finalize does, so the record lands with that branch's merge and the sweep (D-03) removes the worktree. Add SCs, tests and the procedure text in `.omp/commands/harness.md` and the skill. |
| OQ-6 | **Accepted.** A retried ship after `FAILED` may post the ship-review comment twice; no idempotence work. |
| OQ-7 | **Out of scope, confirmed.** `recover-terminal` keeps its post-merge write. |
| OQ-8 | **Reproduced and split.** `env -u VAR cmd` being refused as a verify form is a real defect, filed as #2666 (out of scope; until it is fixed, verify lines must not start with `env`). The claim that `apply` writes unloadable plans did not reproduce: on a legal base, `apply` refuses with exit 5 `ILLEGAL PLAN`. The run-01 `APPLIED` was the intended do-no-harm rule acting on an already non-conforming base. |
| OQ-9 | **`docs/invalid-states-audit.html` is deleted in T-03.** It is a FEAT-33 point-in-time report that no live file references (only old feature notes do). The plan directs this feature's feature-close distillation (D-04) to revisit harness-orchestrator Expertise G-06 and G-10. |

# Operator rulings on plan run 02 (ESCALATE), 2026-11-28

| OQ | Ruling |
|---|---|
| OQ-10 | **Dissolved: `rejected` is deleted and folded into `abandoned`.** Evidence (main checkout, 2026-11-28): no plan.yaml at `rejected` or `abandoned`, no `reject` judgement in any feature.json, no GitHub issue labelled `superseded`. `rejected` has never been used. One terminal outcome, `abandoned`. `gh-sync.py abandon` gains `--superseded-by <issue\|none>`, the only reject behaviour worth keeping. Delete `gh-sync.py reject`, the `rejected` station, INV-44 and the `reject` judgement kind. Strike DEC-230's reject clause with a DEC-188 strike record, and amend DEC-203. Nothing to migrate. **Whatever abandons removes the worktree:** before signature (no Build-entry receipt), abandon runs its GitHub steps, then deletes the worktree and branch, refusing on uncommitted work unless the operator confirms; GitHub is the record. After signature, abandon commits `abandoned` on the branch, opens the feature-directory-only PR (OQ-11), merges, and the sweep (D-03) removes the worktree. DEC-220's receipt gate is NOT loosened. |
| OQ-11 | **Keep** the feature-directory-only check for an abandoned branch's PR. |
| OQ-12 | **Moot**: reject is deleted. |

# Operator rulings on plan run 03 (ESCALATE), 2026-11-28

| OQ | Ruling |
|---|---|
| OQ-4 | Unchanged: the five run-01 highs are overruled at signature. |
| OQ-16 | **The operator chose a re-read; all four c3 fixes hold** (critical: discard target binding; high: unlanded-write list; high: refusal (ii) on no reason comment; high: `--untracked-files=all`), each with its SC-29/SC-25/feature-worktree case. Overrule at signature with the reason "fix applied in T-02; operator re-read verified (OQ-16)". Residual edge accepted: a file created between the GitHub writes and the real discard makes discard refuse with exit 4 and keep the worktree (fails safe). |
| OQ-13 | Accepted. |
| OQ-14 | Accepted: amend DEC-138/DEC-203 for the successor prefix. |
| OQ-15 | Accepted. |
| GC-2 | Accepted, as a T-03 in-build amendment: the intake-abandon text records `feature.json`'s branch before the station-only plan.yaml and abandon. |
| Rework | Corrected to the proposal: 2 rounds, 90 minutes (operator, 2026-11-28). Signature recorded 3/0 in error. |

# Operator ruling during build, 2026-11-28: the decision number

FEAT-2622 landed DEC-260 (the practicality rule) on main while T-01 was being built, and DEC-261 is in flight in another session. **Ruling A: this feature's decision is DEC-262.** Every T-01 comment, the INV-44 RETIRED entry, the plan's task and decision text (each change ledgered by `plan-merge.py amend`) and the BRIEF (SC-11, SC-13, SC-23 and the DEC-230 constraint) now say DEC-262. The research and review notes, and the plan's `lanes` and `decisions_affected` reasons, keep the number as written at the time: there, DEC-260 means DEC-262. The two INV-29 findings on `chore-feat2581-proof-bulk` and `dec-261-verification-scratch` belong to that other session; per the operator, they are left alone.
