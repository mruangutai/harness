# FEAT-2643 plan goal-check, run 03: does this plan deliver the operator's stated intent?

**BLUF.** Yes. The applied c3 plan (T-01, T-02, T-04, T-03; approval `pending`; base 0b5aa6e4)
delivers the grilling's stated intent as narrowed and widened by the operator's rulings OQ-1 to
OQ-12. OQ-10 removed run 02's only PARTIAL: an abandon before signature no longer commits a record
that can never merge. It deletes the worktree and branch through `feature-worktree.py discard`
once GitHub holds the record. `rejected` is gone, so no reject record needs to land.
Grades: **operator PASS, code maintainer PASS, orchestrator PASS.** Two things need attention at
signature, neither of them a gap in the intent: the panel record and one advisory corner (below).

Yardstick: `/Users/molchairuangutai/GitHub/harness/.harness/notes/grilling-ship-before-merge-2026-11-28.md`
plus `notes/answers-2026-11-28-plan-escalate.md` (both sections), not the BRIEF. Plan check: the
control-plane `plan-merge.py check --root <worktree>`, run this session at 0b5aa6e4, printed
`4 task(s), 68 anchor(s) resolved, 0 failure(s)` and one OVERLAP,
`tests/integration/test-check-plan-routes.py: T-01, T-04`. The overlap is answered: T-04 owns
`case_41a` only (quote anchor plus intent item 5), it depends on T-02 and T-02 on T-01, so the
edits are sequential.

## Per perspective

- **operator: PASS.** The ship half is carried by SC-01, SC-03, SC-04, SC-10 and SC-17. T-02
  builds `finalize`, makes post-merge ship write no file, refuses an unshipped feature before the
  auth probe, and has the sweep pass `--body-file`. T-01 checks INV-26 during the PR window. T-03
  writes the sequence docs and carries the SC-17 uat. Together these cover the grilling Destination
  and Q2/Q3: one PR, no clean clone, no station PR, `remove` in one call, and a `done` that never
  merged is not shipped. The abandon half, per OQ-5 and OQ-10, is carried in T-02:
  - Before signature: SC-25 and SC-29. Abandon refuses a run that would post no reason comment
    (OQ-10's "GitHub is the record"). It refuses an ineligible or mismatched target, and refuses
    uncommitted or untracked work unless `--discard-uncommitted` is given ("unless the operator
    confirms"). It deletes only after every reason comment and close has landed.
  - After signature: SC-19 and SC-22. Abandon commits on the branch, the merge lands it, and the
    sweep removes the worktree. SC-18 keeps the sweep from feeding ship an abandoned worktree.
  - Successor naming: SC-20, `--superseded-by N|none`.
  - DEC-220 is not loosened, per OQ-10. No task touches `feature_record/binding.py`, and DEC-220
    is held at `keep` in `decisions_affected`.
  - Per OQ-11, the feature-directory-only PR check is kept as a procedure step (T-03 item 2,
    graded by SC-23).
  - OQ-6 and OQ-7 are honoured as out of scope.
- **code maintainer: PASS.**
  - One shipped predicate reads the default branch: SC-05, SC-06, SC-08 and SC-09, all in T-01.
    Per OQ-1 it uses D-01's own-`plan.yaml` rule (origin first; both refs must agree), and a
    stale or unreadable ref means not shipped, which keeps the grilling's "fail toward more
    checking".
  - A `done` feature in the PR window is fully checked: SC-07 and SC-10 (T-01, D-05).
  - No migration is needed: the SC-08 census (T-01 verify line 6).
  - The PR-number record is deleted: SC-11 (T-02 item 3; OQ-3).
  - `rejected` is gone with nothing to migrate: SC-26, SC-27 and SC-28 (T-01 item 8 retires
    INV-44; T-02 item 6 deletes the `reject` verb; T-04 deletes the station, the judgement kind
    and the digest status; the NO-REJECTED census is in T-04 verify line 4).
  - The decision record is updated: SC-13 and SC-23 (T-03 items 3–8). The record covers DEC-252,
    DEC-200's strike record, DEC-203, DEC-230's strike, DEC-138 and DEC-238, plus DEC-260, which
    says when the records are written, how shipped is derived, why the PR number is not recorded,
    why `rejected` is gone and when distillation runs.
  - No new station or board column: SC-14 (T-04).
  - OQ-9: `docs/invalid-states-audit.html` is deleted (SC-24, T-03 item 9).
  - Both suites pass: SC-15 and SC-16, owned by the terminal task, T-03.
- **orchestrator: PASS.**
  - One ship order: SC-12 (T-03 item 1). The order is prune, backlog, distill (D-04/OQ-2),
    commit, `finalize`, push and PR, merge (via `merge-distill` when the PR carries Expertise
    changes), then the sweep's ship.
  - The pre-merge verb refuses with a cause and writes nothing: SC-02, five cases (T-02 item 1).
    This closes the grilling's "verb's name and contract" item, including BUG-1129's validate
    refusal, which now runs before the merge.
  - Abandon refuses off-branch before any GitHub write: SC-21 (T-02 item 5, through the shared
    `_require_feature_branch`).
  - A wrong ticket at first-run intake becomes one `awaiting_user` question that recommends
    `abandon --superseded-by`: SC-23 for the SKILL.md text (T-03 item 2), and SC-26/SC-27 for the
    schema and validator refusing `rejected` (T-04 item 4).

## Grilling "Not yet specified" items: all resolved

1. Board/plan comparison during the PR window: INV-26 PR-window acceptance (T-01 item 4, SC-10).
   The ship audit's STATION class is already silent for `done`: `board_lifecycle._active_plan` at
   0b5aa6e4 returns no active plan for `done` ("done is ship-only"). I confirmed this by reading
   the source this session; no test pins it (advisory 3).
2. Other readers of done-as-shipped: ctx, corpus, runner and `check-plan-routes` `_is_shipped`
   (SC-06), plus the station-keyed exemptions INV-33, INV-32 and INV-17 seams (D-05).
   `worktree_terminal` already reads the default branch's tree.
3. The pre-merge verb's contract: `finalize` (D-03, SC-01, SC-02).

## Advisories (not gaps in the stated intent)

1. **Panel record vs rulings.** `panel.findings` still lists as `open` the following:
   - PF-6f18… (high): its premise, a reject record that cannot land, is dissolved by OQ-10.
   - PF-7075… (med): `record-pr` should not be built. That is moot under OQ-3.
   - PF-6048… (med): SC-17 is orphaned. It is now traced by T-03.
   - The five OQ-4 highs, which OQ-4 overrules at signature.

   A main-session ruling or disposition has to settle the open ones before signature. That
   belongs to the panel's recording, not to this grade.
2. **Recovery-required corner (PF-8444…, info, open).** Abandon splits on whether a receipt is
   present, so a `build_entry: recovery-required` record takes the commit-on-branch path. At
   0b5aa6e4, `binding.receipt_allows_merge` refuses that receipt, so the merge waits for the
   explicit recovery that DEC-220 already prescribes for every feature (BRIEF Constraints says so;
   T-02 item 9 stages these cases). The worktree is removed only after that recovery. This is
   consistent with OQ-10's "DEC-220 is NOT loosened", and it is a recorded, operator-visible
   exception to "whatever abandons removes the worktree".
3. **Intake abandon needs a recorded branch.** `templates/feature.json` seeds `branch: "none"`. The
   intake route (SKILL.md, T-03 item 2) has the main session write a station-only `plan.yaml` but
   says nothing about `feature.json` `branch`. If the branch is unset, `_require_feature_branch`
   refuses with a named cause (D-06(d)), so the failure is loud, not silent. Not verified: which
   step records `branch` before first-run intake.
4. Carried directives that no plan gate can verify: the OQ-9 distill revisit of
   harness-orchestrator G-06/G-10 (T-03 item 10, to be checked at the ship-time distill), and
   OQ-11's feature-directory-only diff check, which is a procedure step that SC-22's fixture does
   not exercise.

## Principles applied

- harness-principles rule 15 (never falsify the record): the operator line is graded PASS only
  after checking OQ-10's three abandon clauses (record lands on GitHub, deletion only after it
  lands, DEC-220 unloosened) against SC-25, SC-29 and T-02 item 5 one at a time. The
  recovery-required corner is reported as an exception to "whatever abandons removes the
  worktree"; it is not folded into a clean pass.
