# FEAT-2643 validate goal-check, cycle 1 (run 2026-11-28-04-validate-validator)

**BLUF: FAIL, on one unlanded operator ruling.** Every amend and strike row in `decisions_affected`
landed at `review_sha` 116a9c2f, 22 of 22 met. The decision record is complete. Grades:
**operator PARTIAL, code maintainer PASS, orchestrator PASS.** The partial comes from GC-2. The
operator accepted it as a T-03 in-build amendment ("the intake-abandon text records
`feature.json`'s branch before the station-only plan.yaml and abandon", `notes/answers-2026-11-28-plan-escalate.md`).
It is not at the pin. GC-1 is closed for gating; only stale `open` labels remain in the record.

- Diff reviewed: `git diff origin/main...116a9c2f`. The merge base is 99e623b7, which is
  `origin/main`.
- The worktree HEAD is 858571e5. It differs from the pin only in this feature's `feature.json`
  and `plan.yaml`, through the validate-entry commit.
- qa (NeatOrca) had not returned when this was written. Automated-SC evidence below is therefore
  the named case at the pin plus the build receipts. Each perspective grade assumes qa confirms
  those cases. A qa FAIL on any one reopens that line.

## Perspectives

- **operator: PARTIAL.**
  - SC-17 (uat) is pending until ship and is not failed here.
  - These SCs have named cases at the pin:
    - SC-01, SC-02 and SC-03: `test-gh-sync-ship.py` `_sc01_finalize_commits`,
      `_sc03_shipped_writes_nothing`, `_sc03_unshipped_without_auth` and
      `_sc03_worktree_copy_proceeds`.
    - SC-04, SC-18 and SC-22: `test-post-merge-sweep.py` `case_sc04_finalize_then_merge`,
      `case_sc18_landed_abandoned_not_shipped` and `case_sc22_abandon_on_branch_then_merge`.
    - SC-10: the `(window)` cases in the INV-26 file (receipt-t01).
    - SC-19 and SC-20: `test-gh-sync-abandon.py` `sc19_commit_cases` and `sc20_superseded_cases`.
    - SC-25 and SC-29: `case_sc25_unsigned_abandon_discards` and
      `case_sc29_discard_never_hits_the_wrong_checkout`.
  - Ship refuses an unshipped feature before `load_config` (`gh-sync.py`
    `_refuse_unshipped_ship`).
  - **The gap.** The perspective promises: "When I abandon a feature before signing it, its reason
    is posted and its tickets closed". The documented route for a wrong ticket at first-run intake
    cannot deliver that:
    - The route (`.claude/skills/harness/SKILL.md`, step 1, intake sentences) writes a
      station-only `plan.yaml` and then runs abandon.
    - `feature.json` `branch` is seeded `"none"` (`templates/feature.json`).
    - No code under `bin/` writes `branch`, and no live instruction does either: a `git grep` at the
      pin over `.omp`, `.claude/skills`, `AGENTS.md`, `CLAUDE.md` and `README.md` finds none.
    - So `abandon --yes` refuses at `_require_feature_branch` ("feature.json records no branch").
  - That refusal fails safe: no GitHub write and no deletion. But the documented procedure stops
    on every intake abandon until someone edits the record by hand.
  - At base, intake used `reject`, which did not need a recorded branch. This route is therefore a
    regression.
- **code maintainer: PASS.**
  - SC-05: `tests/unit/test-shipped.py` has one case per clause, `case_landed_on_both_refs`
    through `case_local_station_not_done`.
  - SC-06: every shipped reader calls `shipped.is_shipped`: `ctx.py`, `corpus.py` `_branch_entry`,
    `runner.py` and `check-plan-routes.py` `_is_shipped`. The one-line station regex is
    `shipped.py` `_STATUS_LINE` only. The other `^status:` regexes match `approved` or station
    rewrite lines.
  - SC-07: INV-17 `g.*`, INV-33 `c2` and INV-32 "the PR window included" cases.
  - SC-08: `CENSUS OK 48 compared 47 done` (receipt-t01).
  - SC-09: `tests.yml` fetches the default branch directly after `actions/checkout` in `checks`
    and in `integration-shards`.
  - SC-11: zero `git grep` hits for `record-pr`, `_record_pr` or `_merged_pull_requests` under
    `bin/`.
  - SC-13: all dispositions landed (table below).
  - SC-14: `git diff 0b5aa6e4 116a9c2f` changes only the deleted `("rejected", …)` row of
    `STATION_ROWS`, and no `harness.json`.
  - SC-24: the audit file is absent and nothing names it.
  - SC-26 to SC-28: refusal cases, plus `NO-REJECTED OK` (receipt-t04).
  - SC-15 and SC-16 are qa's. The build receipts record both suites at exit 0.
  - `gen-decisions-index.py --stdout` equals the committed index. I ran it at the pin's tree.
- **orchestrator: PASS.**
  - SC-12: `.omp/commands/harness-ship.md` gives steps 1–8 in the signed order. `harness.md`,
    `distillation.md` and `README.md` point to it. A `git grep` for clone or station-PR
    instructions and for `record-pr` finds nothing.
  - SC-02: five `_sc02_finalize_refused` cases.
  - SC-21: `sc21_branch_refusal_cases`.
  - SC-23: the intake `awaiting_user` question text is in `SKILL.md`. The two abandon paths are in
    the `harness.md` abandon row and in `github-mirror.md`.

## Decision dispositions at 116a9c2f (`.harness/harness/docs/DECISIONS.md`); owning task T-03

The rows below are amend and strike rows only; keep rows are not graded. They are numbered in the
order the rows appear in `plan.yaml` `decisions_affected`. Where a row's reason says DEC-260, it
means DEC-262 (operator ruling A).

| # | DEC · disposition · clause | Verdict | Pinned evidence |
|---|---|---|---|
| 1 | 252 amend "Shipped" is the station | met | :8295 derived rule, both refs, one line each |
| 2 | 252 amend INV-28/30 sentence | met | :8322 "which nothing records since DEC-262" |
| 3 | 252 amend What this gives up | met | :8325 PR window owes `handoff-validate.md` |
| 4–10 | 200 strike ×7 (derive PR number … No state check guards) | met | :6096 retitled; :6098 strike record under DEC-188, Successor DEC-262; all seven paragraphs absent; source-ticket and backfill paragraphs kept |
| 11 | 203 amend purpose 5 | met | :6390 retired, number kept (DEC-205) |
| 12 | 203 amend widening precedent | met | :6421 past tense |
| 13 | 203 amend heading EIGHT | met | :6382 "seven live purposes and the retired fifth slot" |
| 14 | 203 amend failed source write | met | :6514–6518 signed path only; unsigned keeps worktree |
| 15 | 203 amend unopened mirror | met | :6526 receipt split; reject sentence gone |
| 16 | 203 amend no-prefix rule | met | :6507 `--superseded-by` exception |
| 17 | 238 amend Abandon prunes | met | :8122 "after signature" + discard clause |
| 18–20 | 230 strike ×2 + amend seven kinds | met | :7727 six kinds; :7732 strike record naming DEC-262 |
| 21 | 138 amend assembled string | met | :3153 one successor-line exception |
| 22 | 252 amend Unchanged (INV-44) | met | :8331 `abandoned`/INV-51 only |

DEC-262 itself is at :8900. It covers when the records are written, how shipped is derived, why the
PR number is gone, when distillation runs, and the deletion of `rejected`.

## Prior goal-check items

- **GC-1 (stale dispositions): closed for gating.**
  - PF-6f18 now has an operator ruling in `approval.rulings` ("moot: rejected deleted").
  - `check-state.py --feature FEAT-2643-ship-before-merge --only INV-32` exits 0. I ran it on the
    worktree, which matches the pin's plan apart from the station line.
  - Residual, a record label only: PF-6048, PF-fcf4, PF-7075, PF-74e3 and PF-8b55 still read
    `disposition: open`, although each premise is dissolved at the pin. SC-17 is traced. The
    DEC-200 clause is struck. `record-pr` was never built. No `SHIPPED_PREDICATE_BASE` exists. The
    census is a verify line, not a test.
- **GC-2 (intake branch gap): OPEN.** The operator accepted it as a T-03 amendment. No T-03
  `amendment` judgement is in `feature.json` for it. Only the DEC-260→262 renumber is ledgered.
  The SKILL.md intake text at the pin does not record `branch`. The scenario is under "operator"
  above.

## Findings

1. **GC-2 unlanded** (substance, med, T-03, which owns `.claude/skills/harness/SKILL.md`).
   - Scenario: a wrong ticket at first-run intake. The operator says yes, and the main session
     writes the station-only `plan.yaml` exactly as instructed. `abandon --yes` then exits 1 with
     "feature.json records no branch", and nothing is posted.
   - Exposure: {trigger: plausible, vs_today: regression, control: harness}.
   - It is an operator-accepted amendment, so it is recommended `must_fix`.
   - Remedy: one sentence in the intake text, recording `feature.json` `branch` before the
     station-only plan and abandon.
2. **DEC-262's D-labels do not match the plan's D-NN** (form, low, T-03, which owns
   `DECISIONS.md`).
   - DEC-262 "D-02" is the plan's D-03 (`finalize`). Its "D-03" folds in the plan's D-02 (PR
     number). Its "D-05, the sequence" is not the plan's D-05 (PR-window checks), which DEC-262's
     Chose never states. That choice lives only in the amended DEC-252.
   - Yet its Record cites "plan decisions D-01 to D-06".
   - Scenario: a maintainer following DEC-262 "D-05" into `plan.yaml` reads a different choice.
   - Exposure: {plausible, no_worse, chance}.
3. **DEC-138 :3155 overclaims** (form, low, T-03).
   - It still says the mirror "has no text of its own to post", directly after naming the one fixed
     line it does post.
   - Exposure: {contrived, no_worse, chance}. Advisory only.
4. **`harness-ship.md` step 3 cites plan-local "(D-04)"** (form, low, T-03 files).
   - A live procedure points at a decision id that resolves only inside this feature's plan.
     DEC-262 is the durable citation.
   - Exposure: {plausible, no_worse, chance}. Advisory only.

Not a finding, but a risk to SC-17: `finalize` also needs `branch` recorded, and no step records
it. FEAT-2643's own `feature.json` records `feat/FEAT-2643-ship-before-merge`, so its own ship is
unaffected. 5 of the last 60 records on `main` read `"none"`.

## Principles applied

- harness-principles rule 15 (never falsify the record): the operator line is PARTIAL despite every
  operator SC having a case, because an accepted ruling did not land. It is not softened to an
  advisory.
- Expertise P-16: the signed affirmative prose was graded, not only the SC list. That surfaced
  findings 2 and 3.
