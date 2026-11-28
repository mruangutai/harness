# FEAT-2643 goal-check re-check, fix run 2026-11-28-05-fix-validator, at 9915590e

**BLUF: PASS.** GC-2 has landed. The DEC-262 D-labels now match `plan.yaml` D-01 to D-06, and all 22
amend and strike dispositions are met at the pin. The perspective grades are **operator MET,
code maintainer MET and orchestrator MET**. SC-17 (uat) is still pending until ship; that is not a
failure. Two new advisories are form-only, low, and both belong to T-03. GC-1's residual is
unchanged: five PF findings still read `open`, which is a label-only issue.

- The pin is review_sha `9915590efab322fe236797b08137863224be4596`, and the worktree HEAD is the
  same commit. Under `.claude` and `.harness/harness/docs`, the working tree is identical to the
  pin (`git diff --quiet` exit 0). The only uncommitted changes are this feature's `plan.yaml`
  (`building` → `review`), `feature.json` and the new run directory.
- The fix diff is `116a9c2f..9915590e`. Its `DECISIONS.md` hunks touch only line 3155 (DEC-138)
  and DEC-262 (lines 8907 to 8916, two lines added). DEC-262 is the last entry, so every
  disposition anchor in the c1 note is still at the same line.

## Item 1. GC-2, the intake-abandon branch record: RESOLVED

- **Text at the pin.** `git show 9915590e:.claude/skills/harness/SKILL.md`, lines 57 to 62, step 1,
  says:
  - "On the operator's yes, the main session first records `feature.json`'s `branch` as the intake
    worktree's branch, because abandon `--yes` runs only on the branch the record names."
  - "Then, when no `plan.yaml` exists yet, it writes the station-only `plan.yaml` … through
    `plan-merge.py apply`."
  - So the order is: record the branch, then write the station-only plan, then abandon.
- **The refusal it avoids.** In `gh-sync.py` at the pin, `_require_feature_branch` (lines 737 to
  750) refuses when `branch` is `""` or `"none"`, with "feature.json records no branch". If the
  recorded branch is set and equals the checkout's branch, it passes. Abandon calls it at lines
  1802 and 1828. So `abandon --yes` does not refuse for a missing branch when the step is followed
  [traced, not executed].
- **The amendment is inside T-03's files.** T-03 owns `.claude/skills/harness/SKILL.md` (anchor
  quote "Procedure and the return shape INV-44 grades").

## Item 2. Decision dispositions at 9915590e: all 22 met

| # | DEC · disposition · clause | Verdict | Pinned evidence (`git show 9915590e:.harness/harness/docs/DECISIONS.md`) |
|---|---|---|---|
| 1–3 | 252 amend ×3 (the station; the INV-28/30 sentence; what this gives up) | met | Lines 8295, 8322 and 8325, unchanged since c1 |
| 4–10 | 200 strike ×7 | met | Line 6096 retitled; the line 6098 strike record (DEC-188, successor DEC-262) is unchanged |
| 11–16 | 203 amend ×6 | met | Lines 6382, 6390, 6421, 6507, 6514–6518 and 6526, unchanged |
| 17 | 238 amend "Abandon prunes" | met | Line 8122, unchanged |
| 18–20 | 230 strike ×2 + amend "seven kinds" | met | Lines 7727 and 7732, unchanged |
| 21 | 138 amend "never from a string the mirror assembled" | met (better) | Line 3155 now reads "Beyond that fixed line the mirror *cannot* editorialize", which closes the c1 overclaim (c1 finding 3) |
| 22 | 252 amend "keep their checks (INV-44, INV-51)" | met | Line 8331, unchanged |

- **The D-labels now align** (c1 finding 2 / ADV-1 is resolved). DEC-262's Chose list at lines
  8902 to 8934 matches `plan.yaml` `decisions` at the pin:

  | DEC-262 label | `plan.yaml` decision |
  |---|---|
  | D-01 shipped derived | D-01 |
  | D-02 PR number not recorded | D-02 |
  | D-03 final records on the branch (`finalize`) | D-03 |
  | D-04 distill rides the PR | D-04 |
  | D-05 the PR window | D-05 |
  | D-06 one terminal outcome | D-06 |

  The ship sequence is now an unlabelled bullet, so no D-NN collides with it.
- **Index.** `gen-decisions-index.py --stdout`, run on a tree equal to the pin, exits 0. `cmp`
  against `git show 9915590e:.harness/harness/docs/DECISIONS-INDEX.md` also exits 0.
- **Adjacent items from c1 findings 2–4 are fixed.**
  - `table.py` RETIRED INV-28 now reads "nothing records the PR since DEC-262", which matches
    DEC-252 at line 8322.
  - `harness-ship.md` step 2 gives `<nature>:<title>` with nature `bug`, `chore` or
    `enhancement`. That matches the gh-sync `backlog` parser at `gh-sync.py:2127`.
  - `harness-ship.md` step 3 cites DEC-262, not the plan-local D-04. No D-NN remains in
    `harness-ship.md`, `SKILL.md`, `github-mirror.md` or `distillation.md` (grep finds no hits).

## Item 3. GC-1 residual: unchanged, label only

At the pin, `plan.yaml` `panel.findings` still records:

| Finding | Disposition | Severity |
|---|---|---|
| PF-60488e01… | open | med |
| PF-fcf4e92e… | open | med |
| PF-707500ee… | open | med |
| PF-74e3b873… | open | low |
| PF-8b55dd4b… | open | low |

Each one's premise dissolved at the pin, as c1 recorded. PF-6f18 is still `open` (high) but has its
`approval.rulings` entry ("moot: rejected deleted…"). These labels block nothing. Ruling them is the
operator's job; pm never edits a severity or disposition (DEC-229).

## Perspectives at 9915590e

- **operator: MET.** SC-17 (uat) is pending until ship.
  - The GC-2 gap that made c1 partial is closed (item 1).
  - The other operator SCs keep their c1 named cases. The fix diff adds discriminating cases for
    SC-04 (symlinked note never posted), SC-29 (foreign worktree) and SC-25 (the "lies inside the
    worktree" cause), and corrects the `_sc03_shipped_writes_nothing` stub.
  - Whether those cases pass is qa's to confirm in this run. A qa FAIL on any of them reopens this
    line.
- **code maintainer: MET.**
  - SC-13: dispositions 22 of 22, the index regenerates byte-equal, and DEC-262 labels align.
  - SC-15 and SC-16 (suites green) are qa's in this run. That includes the restored `_one_saying`
    and `case_2095_pr_window_is_checked`. The same qa condition applies.
- **orchestrator: MET.** SC-12: the `harness-ship.md` steps are in the signed order, and steps 2
  and 3 are now correct (item 2). SC-23: the intake question text is in `SKILL.md`.

## Advisories (new; neither is must-fix)

1. **DEC-262 D-06's intake clause omits the branch record** (kind: form, severity: low; T-03 owns
   `DECISIONS.md`).
   - At line 8934 it reads "the main session first writing a station-only `plan.yaml` naming the
     ticket when none exists". The live procedure in `SKILL.md` puts the `feature.json` `branch`
     record first.
   - The clause is incomplete, not false. The binding step lives in the procedure.
   - Exposure: {trigger: contrived (someone follows the decision text instead of SKILL.md),
     vs_today: no_worse, control: chance}.
2. **The GC-2 amendment is not ledgered** (kind: form, severity: low; T-03).
   - `feature.json` at the pin has no `amendment` judgement for it.
   - T-03's `intent` still describes only the station-only plan. The operator ruling
     (`notes/answers-2026-11-28-plan-escalate.md`, GC-2 row) and commit 9915590e are the record.
     This is consistent with the dispatch's main-session-direct framing.
   - Exposure: {trigger: plausible (an auditor compares the intent with the diff), vs_today:
     no_worse, control: chance}.

## Principles applied

- Expertise P-06: GC-2 was closed by re-measuring its premise, the `_require_feature_branch`
  predicate against the new procedure order. A green suite was not taken as proof.
- Expertise P-16: DEC-262's whole Chose list was read against the procedure. That is how
  advisory 1 surfaced.
- harness-principles rule 15: the GC-1 labels are reported as still open, not as closed.
