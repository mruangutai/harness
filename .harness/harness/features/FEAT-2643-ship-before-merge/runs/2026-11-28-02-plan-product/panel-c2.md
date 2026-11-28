# FEAT-2643 plan panel, cycle 2: reader fan-in (product lead)

**BLUF.** The scope reader returned FAIL on the cycle-2 delta with two high and two med substance
findings plus one low form finding. should-not-exist ran and returned four findings (one high).
design self-scoped out. Both readers independently confirm that OQ-10 is real and blocking: the
DEC-220 receipt gate (`feature_record/binding.py:95-107`) stops every rejected feature, since
reject happens before `open`, and every abandon made before signature. No reader re-raised a
settled ruling. All findings go to pm's apply.

Reader notes:
- scope: `.harness/harness/features/FEAT-2643-ship-before-merge/notes/review-harness-code-reviewer-plan-c2.md`
- design: `.harness/harness/features/FEAT-2643-ship-before-merge/notes/review-harness-ui-reviewer-plan-c2.md`
- should-not-exist: fable-advisor has no write grant. Its block is transcribed below with severity and kind unchanged.

## Lead resolutions for apply

1. **OQ-10 is the operator's call; the plan text must stop promising what the gate forbids.**
   Both readers agree. Until the operator rules, D-06, the BRIEF's done-when, SC-20 and SC-22 promise
   landing and sweep removal only where a Build-entry receipt exists. They state that a rejected
   feature, and an abandon made before signature, commit their record on the branch but cannot merge
   under DEC-220 as it stands. pm rewrites OQ-10 as one blocking signature question with two options:
   (a) accept and dispose of those worktrees by hand; (b) a new D-NN amending DEC-220 so a terminal
   record with no receipt passes `receipt_allows_merge`. For each option, OQ-10 names exactly which
   SCs, tasks and files change. pm does not build option (b) into the plan now.
2. **OQ-11: keep the restore step, but state it honestly.** Both readers say keep. D-06 says the
   restriction to the feature directory is a procedure step that no gate enforces. The T-03 procedure
   adds a check, before the PR opens, that the branch diff against the default branch touches only
   the feature directory. No new gate is planned: that would be scope creep, and the operator may ask
   for one at signature.
3. **Bind the terminal writer to the feature's own branch (scope, high).** `_require_feature_branch`
   also refuses when the current branch is not the `feature.json` `branch` (precedent:
   `merge-gate.py:222-230`). Add a test on a different named branch.
4. **None-path reject versus a mirror SKIP (scope, high).** T-03's none-path procedure must make the
   caller confirm that reject actually completed, from its printed completion line rather than exit 0,
   before it writes or commits. Specify that the commit carries the complete rejection record: the
   rejection judgement and the run evidence INV-44 reads. This also satisfies scope's condition on
   OQ-12. OQ-12 stays a non-blocking operator question; should-not-exist's view that it is moot
   until OQ-10 rules goes into its text.
5. **PYTHONOPTIMIZE (scope, med):** the rewritten verify drivers use explicit `if ...: sys.exit(...)`,
   never `assert`, for every gating check.
6. **SC-21 detached dry-run (scope, med):** add the detached-HEAD dry-run cases that SC-21 promises.
7. **DEC-230 (scope, form):** add a `decisions_affected` amend row for DEC-230's reject commit order.
   Keep its intake, preview and fail-closed rules.
8. **Refusal remedy (should-not-exist, low):** the abandon/reject refusal remedy also covers a feature
   that has already landed with no worktree: cut a branch from the default branch first.
9. Run-01's five high findings stay `open` (OQ-4). No `scope: mission` finding exists, so no
   downgrade is recommended.

```yaml
VERDICT: FAIL
DIGEST:
  readers:
    - reader: scope
      status: ran
      persona: harness-code-reviewer
      reason: FAIL on the c2 delta; 2 high substance, 2 med substance, 1 low form
    - reader: should-not-exist
      status: ran
      persona: fable-advisor
      reason: returned 4 findings (1 high substance, 1 med substance, 2 low substance)
    - reader: design
      status: ran
      persona: harness-ui-reviewer
      reason: PASS; self-scoped out, plan touches no user-facing surface
  findings:
    - reader: code-reviewer
      summary: T-02 checks for a non-default branch, not the branch that owns the feature.
      severity: high
      kind: substance
    - reader: code-reviewer
      summary: T-03's none-path procedure can commit rejected after a mirror SKIP.
      severity: high
      kind: substance
    - reader: code-reviewer
      summary: Both rewritten canonical-reader audit gates lose their assertion under PYTHONOPTIMIZE.
      severity: med
      kind: substance
    - reader: code-reviewer
      summary: T-02 omits the detached-HEAD dry-run tests promised by SC-21.
      severity: med
      kind: substance
    - reader: code-reviewer
      summary: Record D-06's reject commit order as an amendment to DEC-230, not an unchanged clause.
      severity: low
      kind: form
    - reader: should-not-exist
      summary: "D-06's reject-landing promise is categorically voided by the DEC-220 receipt gate the plan leaves unchanged; sign nothing until OQ-10 is ruled into the plan text, because the no-change ruling makes SC-20's commit work deliver a stranded record"
      severity: high
      kind: substance
    - reader: should-not-exist
      summary: "Keep the OQ-11 restore step (striking it lands half-built code on main), but D-06 states 'the pull request carries only the feature directory' as a guaranteed property when it is an untested manual doc step enforced nowhere"
      severity: med
      kind: substance
    - reader: should-not-exist
      summary: "The abandon/reject default-branch refusal remedy ('run the verb in the feature's worktree on its feature branch') is a dead end for a feature already landed on the default branch with no live worktree — the exact kaya shape the BRIEF itself cites"
      severity: low
      kind: substance
    - reader: should-not-exist
      summary: "OQ-12 (who commits on reject's none path) is moot until OQ-10 rules and should not be settled, or built against, first"
      severity: low
      kind: substance
  severity_max: high
```
