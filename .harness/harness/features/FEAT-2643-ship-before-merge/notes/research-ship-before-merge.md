# Research — ship writes final records before the merge (FEAT-2643)

Observed at worktree base 0b5aa6e40d4bcf541addf40a4fdb7863303e3362 (= main at drafting). Symbols, not lines.
Reconciled with the applied plan.yaml after apply cycle 1: plan.yaml D-01..D-05, the tasks and
`decisions_affected` govern; where this note and plan.yaml ever disagree, plan.yaml wins.

## Bottom line

- One shared predicate, new module `bin/shipped.py` `is_shipped` (D-01, T-01): shipped = the local
  `plan.yaml` one-line station is `done` AND the default branch's snapshot of the same repo-relative
  `plan.yaml` reads `done` by the same one-line rule. Reading the LANDED plan (not mere directory
  presence) is the `worktree_terminal.classify_feature` rule (`_landed_plan_classification`) and
  closes a hole the bare "dir in tree" rule leaves open: `.harness/kaya/features/FEAT-01-kaya-platform`
  is on main at `ready`, so a served feature's records can land before its work ships. Dir-presence +
  local `done` would call it shipped the moment its branch writes `done`.
- The snapshot (D-01): `refs/remotes/origin/<default>` is authoritative when it resolves, else
  `refs/heads/<default>`. When both resolve, both must read `done`; a disagreeing ref means not
  shipped, so a stale or diverged ref only ever causes more checking. Neither resolvable, or any git
  failure → not shipped (fail toward checking). The default branch comes from `feature-worktree.py`
  `resolve_repo("harness")`, loaded through `harness_boundary.load_repo_module` (`shipped.default_branch`);
  no underscore-prefixed `worktree_terminal` helper is called. Every feature directory lives in the
  harness repository, fleet segments included.
- CI (T-01 item 6): `actions/checkout@v4` at depth 1 has no default-branch ref; both the `checks` and
  `integration-shards` jobs gain a `Fetch the default branch` step directly after checkout, fetching
  `+refs/heads/<default>:refs/remotes/origin/<default>`.

## Census — readers of `done`-as-shipped

| Reader | Today | Plan |
|---|---|---|
| `check_state/ctx.py` `is_shipped`, `_landed_entry`, `_split_shipped` | one-line `done` | use `shipped.is_shipped`; ctx's copy deleted, no alias (T-01 item 2) |
| `check_state/corpus.py` `_branch_entry` (INV-52) | ctx `is_shipped` | import `shipped.is_shipped` |
| `check_state/runner.py` `_shipped_selection` (`--feature` note) | ctx `is_shipped` | import `shipped.is_shipped` |
| `check-plan-routes.py` `_is_shipped` | strict loader, `FINISHED_STATIONS` | abandoned/rejected unchanged; `done` skipped only when `shipped.is_shipped` |
| `check_state/board.py` `_inv26_feature_numbers`, `_inv26_feature` (INV-26 candidate filter and comparison) | skip every finished station | `Ctx.is_finished` (D-05): a `done` feature not shipped is in the PR window, compared as at `review` and also accepting `done` for every card |
| `check_state/feature_record.py` `inv_33` (terminal silence) | stored finished station | `Ctx.is_finished` (D-05): silent only for abandoned, rejected and shipped |
| `check_state/plan.py` `_inv32_shape` (panel-shape exemption) | stored finished station | `Ctx.is_finished` (D-05): exempt only abandoned, rejected and shipped |
| `check_state/ctx.py` `SEAM_NOTES['done']` (INV-17) | empty (DEC-252) | `["plan", "build", "validate"]` (D-05): the validate seam is owed in the PR window |
| `board_lifecycle.py` `_active_plan` (STATUS class), `_station_findings` (STATION class) | `done` not active; STATION = closed issue off Done | keep: the window produces no finding in either class |
| `worktree_terminal.classify*` | landed station on default branch | keep: already the derived form; under the new flow the merge itself lands `done` |
| `feature-worktree.py` `_gate_landed` | diff vs local default branch | keep: worktree equals main after merge |
| `gh-sync.py` `cmd_ship` BUG-1129 validate refusal | in `cmd_ship` | extracted to `_require_validate_handoff`, called by both `finalize` and `cmd_ship` (D-03, T-02) |
| `gh-sync.py` `cmd_ship` worktree refusal (#1986) | refuses any feature dir under `.claude/worktrees/` | delete; replaced by a refusal of any feature not `shipped.is_shipped`, in `main()` before `load_config` (D-03) |
| `post-merge-sweep.py` `_handle_record` | ships every landed terminal candidate | abandoned/rejected skip ship and go straight to the receipt gate (D-03, SC-18) |

## Post-merge file writes found

- `cmd_ship` tail: `_record_pr` (feature.json `pr`), `_record_station` (plan.yaml `done`),
  `_commit_terminal_station`. All three leave ship (D-03). The `done` write moves to the new
  pre-merge `finalize` verb; the `pr` record is not moved anywhere: D-02 deletes it outright.
  `feature.json` `pr` is written only by `gh-sync.py` `_record_pr` and read by nothing else in
  `bin/`, so `record-pr`, `--pr`, `_record_pr`, `_merged_pr_number` and `_merged_pull_requests` are
  deleted (T-02), with the matching `canonical-reader-classification.json` rows and the record-pr
  entries in `test-gh-sync-open.py`. Recording the number on the branch after the PR opens was
  considered and rejected (DEC-260 Over): it needs a second post-open commit whose silent failure
  leaves the merged record incomplete, for a field nothing reads.
- `cmd_backlog` writes `backlog-issues.json` into whatever dir it is given; the sequence runs it in
  the worktree before `finalize`, which commits it.
- `recover-terminal` writes feature.json receipts for an already-merged feature: a recovery path,
  not ship. Residual, not in scope.
- The ship-review comment: the sweep calls `gh-sync.py ship <dir>` with no `--body-file`, so today the
  comment is posted only by the main session's manual ship. The operator wants it from the sweep, so
  the sweep passes the newest landed `notes/ship-review-*.md` (T-02). Cost accepted: a ship that
  reports FAILED keeps the worktree, and the next pull re-posts the comment.
- `notes/research-plan-proposal.md` is the exact proposal `plan-merge.py apply` took. A heredoc was
  refused by bash-write-guard because the text holds angle-bracket placeholders.

## Distillation timing (D-04)

`references/distillation.md` runs distill "once the feature's pull request has MERGED", in the
feature worktree, and recent history shows a separate distill PR after every ship (#2536, #2545,
#2553). Under the new flow the merge lands `done`, so the first `git pull` fires the sweep, which
ships and removes the worktree before a post-merge distill can run in it. D-04: distill runs in the
worktree after the operator's "ship" and before `finalize`, so the one PR carries code, records and
Expertise; DEC-253 already routes a PR with Expertise changes through `merge-gate.py merge-distill`.
T-03 rewrites distillation.md and the ship sequence; DEC-145 and DEC-253 are kept (`decisions_affected`),
DEC-260 records the timing.

## Test exposure

Fixtures that rely on the shipped skip must commit their `done` features to `main` in a fixture git
repo (T-01 item 7): `tests/unit/test-check-state-shipped-ctx.py`,
`tests/integration/test-check-state-shipped.py`, `test-check-state-handoff.py`,
`test-check-state-plans.py`, `test-check-plan-routes.py`, `test-check-state-feat59.py` (43.j2) and
`test-check-state-records.py` (INV-32 done, INV-33 terminal). New PR-window cases land in those files
and `test-check-state-inv26.py`; `tests/unit/test-shipped.py` is new. T-02 touches
`test-gh-sync-ship.py`, `test-gh-sync-record.py`, `test-gh-sync-open.py` (ship entries in the fleet
and bound command lists would otherwise hit the new refusal before `load_config`),
`test-gh-sync-abandon.py` (the ship-records-done case) and `test-post-merge-sweep.py`.
`test-prune-run-evidence.py` pins `harness-ship.md`'s prune bullet and order, forbids the words
`git add` in that file, and requires DEC-257 to stay byte-identical (T-03).
`test-plan-merge.py` and `test-worktree-terminal.py` also carry `done` fixtures but neither module
calls the predicate. Suite timings were not measured [INFERENCE: the targeted files run well under
a minute each].

## Sweep terminal set

`_handle_record` calls ship for every landed terminal candidate, abandoned and rejected included.
[INFERENCE, from reading the code; not run] At base, an abandoned feature exempt from the validate
check would have its cards moved to Done and its station overwritten to `done`. T-02 routes those
candidates past ship to the receipt gate (SC-18).

## Stale Expertise after build (not editable here)

`.harness/harness/expertise/harness-orchestrator.md` G-06 and G-10 describe ship's main-checkout
refusal and status ordering; both go stale. Operator ruling OQ-9: this feature's feature-close
distillation (D-04) revisits them; T-03 item 9 carries the directive.

## Abandon and reject (cycle 2, operator ruling OQ-5)

Read at base 0b5aa6e4, `.claude/skills/harness/bin/gh-sync.py`:

- **abandon** writes its terminal record at `gh-sync.py:1871`
  (`if already_abandoned or _record_station(feat_dir, "abandoned")`), then prunes `runs/` through
  `_prune_abandoned_runs` (`:1934`). Nothing after it commits. `_record_station` (`:652`) only runs
  `plan-merge.py set-feature-station`.
- **reject** writes the same way, but only on the numeric-successor path:
  `gh-sync.py:2112` `if successor is not None and not _record_station(feat_dir, "rejected")`, after
  `_run_reject_steps` (`:2111`). With `--superseded-by none` it writes no station. The caller
  writes it with `plan-merge.py set-feature-station` (`references/reject-path.md` step 4; DEC-230
  "records `rejected` last on the numeric-successor path"). Reject never prunes and never commits.
- Both reach `main()`'s `load_config` (`:2656`) before dispatch, so the provenance refusal (exit
  2) and the gh-auth SKIP still come before anything they do. That is why D-06's branch refusal
  sits inside each verb under `--yes`, after the dry-run return and before the first GitHub write,
  not before `load_config`. `tests/integration/test-gh-sync-open.py`
  `fleet_unproven_command_cases` asserts exit 2 for `abandon --yes` and `reject --yes`, and it stays
  green.

**Placement: T-02, not a new task.** Every file the change needs is T-02's: `gh-sync.py`,
`gh_sync_support.py`, `test-gh-sync-abandon.py` (which holds the reject cases too), `test-gh-sync-open.py`
and `test-post-merge-sweep.py`. A new task would OVERLAP T-02 on all five. Finalize's checks (a)
and (b) are also the abandon/reject refusal, so one helper serves all three verbs inside one task.

**Consumers.**
- `tests/unit/test-gh-sync-abandon-sources.py` calls `cmd_abandon` in-process with `yes=True` in
  non-git temp directories, stubbing `_record_station` and `_prune_abandoned_runs` (its `NAMES`).
  The new refusal and commit would break it, so it moves to T-02 (the only task that touches it).
- `tests/integration/test-worktree-terminal.py` classifies landed `rejected` and `abandoned` plans
  through `worktree_terminal`. It never calls gh-sync, so it is unaffected and in no task.
- `test-check-state-inv51.py`, `test-gh-close-gate.py` and `omp-hooks.test.ts` only name the command
  string. `test-gh-sync-ship.py`'s SC-12 regression guard runs abandon without `--yes`, which is
  never refused.

**The receipt gap (OQ-10).** INV-37 (`check_state/board.py` `_inv37_feature`), `merge-gate.py`
`_enforce_receipt` and `post-merge-sweep.py` `_receipt_allows_removal` all require
`feature_record/binding.py` `receipt_allows_merge`. That predicate passes only `opened`,
`recovered-terminal`, or `not-applicable` on an unbound sync-off record, and nothing exempts a
station. A rejected feature never has a receipt, because DEC-230 places rejection at first-run
intake, before `open`. A feature abandoned before signature has none either. In this sync-on
repository, such a branch's merge is refused, its PR's CI is red on INV-37, and the sweep keeps its
worktree. `recovery_command_for` would even prescribe `open`, which creates a parent issue for the
dead feature. At base no feature in the tree is abandoned or rejected (45 plans, `git grep` at
0b5aa6e4), so this has never fired. D-06 and SC-22 therefore promise landing only for an abandoned
feature that carries a receipt.

**Abandoned branches carry unfinished work.** Merging an abandoned feature's branch as it stands
would land its partial code on the default branch. D-06 and T-03 item 2 have the PR carry only the
feature directory: paths outside it are restored to the default branch first. The operator may
strike this (OQ-11).

**#2666 rewrite.** Every former `env -u HARNESS_AGENT_TYPE` verify line is now a `python3 -c` driver.
It drops the variable from a copied environment and runs the same test files in the same order,
stopping at the first failure. The audit line folds stderr into stdout, as `2>&1 | tail -1`
did. The census pops the variable in-process. Each driver was compiled, and the audit driver was
run at base, where it printed `0 unresolved reader site(s) across 112 Python file(s)`.
