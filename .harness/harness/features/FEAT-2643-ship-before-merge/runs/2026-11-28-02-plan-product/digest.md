# FEAT-2643 plan run 2026-11-28-02-plan-product: team report

**BLUF.** The plan has been revised to the operator's run-01 rulings, re-panelled on the delta, applied
and goal-checked. It is still `pending`. Abandon and reject are folded into T-02 as D-06, and their
procedure text is in T-03. Six SCs were added (SC-19..SC-24) and five changed (SC-02, SC-20..SC-23).
T-03 deletes `docs/invalid-states-audit.html` and carries the G-06/G-10 distill directive. No verify
line starts with `env`. **The verdict is ESCALATE because of one new blocking ruling, OQ-10.** DEC-220's
receipt gate (`feature_record/binding.py` `receipt_allows_merge`) refuses every rejected feature
and every abandon made before signature. So OQ-5's "the record lands with the merge and the sweep
removes the worktree" holds only for an abandon that carries a receipt. pm, scope and
should-not-exist each found this independently.

## Steps

|Step|Persona|Verdict|Artifact|
|---|---|---|---|
|draft (revise)|harness-pm|PASS|BRIEF.md, plan.yaml, notes/research-ship-before-merge.md|
|scope|harness-code-reviewer|FAIL (on the delta)|notes/review-harness-code-reviewer-plan-c2.md|
|should-not-exist|fable-advisor|ran, 4 findings|transcribed in panel-c2.md|
|design|harness-ui-reviewer|PASS (self-scoped out)|notes/review-harness-ui-reviewer-plan-c2.md|
|apply|harness-pm|PASS|plan.yaml, BRIEF.md, notes/research-apply-c2-reader-wave-proposal.md|
|goalcheck|harness-pm|ESCALATE (operator partial; maintainer, orchestrator met)|notes/research-FEAT-2643-ship-before-merge-goalcheck-plan.md|

## SCs added or changed

- Added: SC-19 abandon `--yes` commits its record and the `runs/` prune on the branch. SC-20 reject's
  numeric path commits, the none path prints a completion line, and a SKIP prints none. SC-21 abandon
  and reject refuse under `--yes` on a detached HEAD, on the default branch, or on a branch that is not
  `feature.json`'s; dry runs are not refused. SC-22 a receipted abandon is merged, swept and removed.
  SC-23 the procedure text in harness.md, github-mirror.md and reject-path.md. SC-24
  `docs/invalid-states-audit.html` is absent.
- Changed at apply: SC-02 gains refusal (e), finalize on the wrong named branch. SC-20 and SC-22 now
  state the DEC-220 limit. SC-21 gains the wrong-branch and dry-run cases. SC-23 gains the
  procedure-only diff check, the none-path rule to act on the completion line, and the DEC-230
  amendment.

## Lead assessment

- **The rulings were honoured.** D-01, D-03 and D-04 are unchanged and D-02 stays dropped. The five
  run-01 highs (PF-c412, PF-6877, PF-7a23, PF-2fd1, PF-145c) are still `open` for the operator's
  OQ-4 overrule. Every task is main-session-direct. Out-of-scope items (OQ-6, OQ-7, #2666) were left
  alone. The lead checked the panel and verify lines in plan.yaml.
- **The readers agreed on OQ-10 and OQ-11, so the lead settled nothing contested.** For OQ-10 the plan
  text was made honest, not widened: option (b) would add a task touching `binding.py` and a file that
  T-01 owns, which is a scope change for the operator. For OQ-11 the restore-outside-feature-dir step
  is kept, but the plan now calls it a procedure step that no gate enforces.
- **Run-01 change 5 was done.** The draft step ran `record-panel --digest runs/2026-11-28-01-plan-product/digest.md
  --cycle 1`, and goalcheck was recorded. apply's later `record-panel` of `panel-c2.md` (cycle 2)
  then replaced `panel.readers` with a list that has no goalcheck in it. **Orchestrator follow-up:**
  run `plan-merge.py record-panel --file <plan.yaml> --digest runs/2026-11-28-02-plan-product/digest.md
  --cycle 2` so goalcheck is back in `panel.readers` (INV-32).
- **A stale disposition in the record.** Run 01 applied five of its med and low findings (PF-6048,
  PF-fcf4, PF-7075, PF-74e3, PF-8b55) but never marked them resolved, so they still read `open`. They
  can be resolved at signature. Nothing in this run re-litigated them.
- **Prototype gate.** No end-user interaction is involved and ui-reviewer self-scoped out, so no
  prototype is required. The operator may override this.
- **No `scope: mission` finding, so no downgrade is recommended.** cycles_used is 0: there were no send-backs.

```yaml
VERDICT: ESCALATE
DIGEST:
  headline: 'FEAT-2643''s plan has been revised to the operator''s rulings and is
    pending signature. Abandon and reject are folded into T-02 (D-06) with procedure
    text in T-03, SC-19..SC-24 are added and SC-02/20/21/22/23 changed. The audit
    HTML deletion and the G-06/G-10 distill directive are in T-03, and no verify line
    starts with env. Before signing, the operator must rule on OQ-10: DEC-220''s receipt
    gate stops every rejected feature and every pre-signature abandon from landing.'
  open_questions:
  - id: OQ-10
    question: 'pm, scope and should-not-exist each found this on their own. DEC-220''s
      receipt gate (feature_record/binding.py receipt_allows_merge, read by INV-37,
      merge-gate.py and the post-merge sweep) refuses any record with no Build-entry
      receipt. A rejected feature never has one, because DEC-230 rejects at intake
      before open. A feature abandoned before signature has none either. So OQ-5''s
      promise that the record lands with the merge and the sweep removes the worktree
      holds only for a receipted abandon. The plan now states that limit in D-06,
      the BRIEF done-when, SC-20, SC-22 and SC-23. Rule one option. (a) Accept: the
      record stays committed on its unmerged branch, the operator disposes of that
      worktree by hand, and the plan does not change. (b) Add a new D-07 amending
      DEC-220 so a terminal record with no receipt passes receipt_allows_merge while
      provenance still refuses. That adds binding.py, merge-gate.py and the inv37/merge-gate
      tests to T-02, may move board.py _inv37_feature from T-01, widens SC-20/SC-22,
      adds one SC, and amends DEC-220/DEC-260 in T-03. pm''s full option text is in
      plan/BRIEF and notes/research-apply-c2-reader-wave-proposal.md. pm makes no
      recommendation. Lead note: (b) is a scope change, so the lead did not build
      it in.'
    blocking: true
  - id: OQ-4
    question: Unchanged from run 01. PF-c412, PF-6877, PF-7a23, PF-2fd1 and PF-145c
      remain disposition open, to be overruled at signature with the reason 'fix applied
      in T-01/T-02; operator re-read verified (OQ-4)'.
    blocking: true
  - id: OQ-11
    question: An abandoned branch's PR carries only the feature directory, but by
      procedure, not by a gate. T-03 restores every path outside the feature directory,
      then checks git diff --name-only DEFAULT...HEAD before the PR opens. pm added
      this unasked. Both readers recommend keeping it, because striking it lands half-built
      code on the default branch. Keep it, strike it, or ask for a gate?
    blocking: false
  - id: OQ-12
    question: 'reject --superseded-by none still leaves the station write and the
      commit to its caller (DEC-230, recorded as amended). The caller now acts only
      on reject''s printed completion line, never on a SKIP. Recommendation: keep
      this. should-not-exist notes the question is moot until OQ-10 is ruled.'
    blocking: false
  files_touched:
  - .harness/harness/features/FEAT-2643-ship-before-merge/BRIEF.md
  - .harness/harness/features/FEAT-2643-ship-before-merge/plan.yaml
  - .harness/harness/features/FEAT-2643-ship-before-merge/notes/research-ship-before-merge.md
  - .harness/harness/features/FEAT-2643-ship-before-merge/notes/research-apply-c2-proposal.md
  - .harness/harness/features/FEAT-2643-ship-before-merge/notes/research-apply-c2-decisions-affected.md
  - .harness/harness/features/FEAT-2643-ship-before-merge/notes/research-apply-c2-lanes.md
  - .harness/harness/features/FEAT-2643-ship-before-merge/notes/research-apply-c2-reader-wave-proposal.md
  - .harness/harness/features/FEAT-2643-ship-before-merge/notes/review-harness-code-reviewer-plan-c2.md
  - .harness/harness/features/FEAT-2643-ship-before-merge/notes/review-harness-ui-reviewer-plan-c2.md
  - .harness/harness/features/FEAT-2643-ship-before-merge/notes/research-FEAT-2643-ship-before-merge-goalcheck-plan.md
  - .harness/harness/features/FEAT-2643-ship-before-merge/observations/harness-pm.md
  - .harness/harness/features/FEAT-2643-ship-before-merge/runs/2026-11-28-02-plan-product/panel-c2.md
  - .harness/harness/features/FEAT-2643-ship-before-merge/runs/2026-11-28-02-plan-product/send-back-criteria.md
  - .harness/harness/features/FEAT-2643-ship-before-merge/runs/2026-11-28-02-plan-product/state.yaml
  expertise_update: []
  team: plan
  steps_run: 6
  cycles_used: 0
  members:
  - step: draft
    persona: harness-pm
    verdict: PASS
    headline: 'Revised to OQ-1..OQ-9. D-06 folds abandon and reject into T-02. SC-19..SC-24
      added, #2666 verify lines rewritten, run-01 panel recorded at cycle 1 with goalcheck,
      check exits 0 with no OVERLAP. Raised OQ-10.'
    files_touched:
    - .harness/harness/features/FEAT-2643-ship-before-merge/BRIEF.md
    - .harness/harness/features/FEAT-2643-ship-before-merge/plan.yaml
    - .harness/harness/features/FEAT-2643-ship-before-merge/notes/research-ship-before-merge.md
    - .harness/harness/features/FEAT-2643-ship-before-merge/notes/research-apply-c2-proposal.md
    - .harness/harness/features/FEAT-2643-ship-before-merge/notes/research-apply-c2-decisions-affected.md
    - .harness/harness/features/FEAT-2643-ship-before-merge/notes/research-apply-c2-lanes.md
  - step: scope
    persona: harness-code-reviewer
    verdict: FAIL
    headline: Two highs on the delta. D-06 could commit a terminal record on the wrong
      branch, and the none-path reject could be committed after a gh-sync SKIP.
    files_touched:
    - .harness/harness/features/FEAT-2643-ship-before-merge/notes/review-harness-code-reviewer-plan-c2.md
  - step: should-not-exist
    persona: fable-advisor
    verdict: PASS
    headline: Under DEC-220 as it stands, D-06's reject-landing promise is void for
      every reject. Keep the OQ-11 restore step but state it honestly. The refusal
      remedy needs a branch-cut path.
    files_touched: []
  - step: design
    persona: harness-ui-reviewer
    verdict: PASS
    headline: No UI surface; self-scoped out
    files_touched:
    - .harness/harness/features/FEAT-2643-ship-before-merge/notes/review-harness-ui-reviewer-plan-c2.md
  - step: apply
    persona: harness-pm
    verdict: PASS
    headline: '8 of 9 c2 findings resolved: branch binding to feature.json, a completion
      line for reject, honest DEC-220 limits, the DEC-230 amend row, and verify drivers
      using sys.exit. record-panel, set-panel and check exit 0.'
    files_touched:
    - .harness/harness/features/FEAT-2643-ship-before-merge/plan.yaml
    - .harness/harness/features/FEAT-2643-ship-before-merge/BRIEF.md
    - .harness/harness/features/FEAT-2643-ship-before-merge/notes/research-apply-c2-reader-wave-proposal.md
  - step: goalcheck
    persona: harness-pm
    verdict: ESCALATE
    headline: Operator partial (abandon/reject land only when receipted, pending OQ-10);
      code maintainer met; orchestrator met
    files_touched:
    - .harness/harness/features/FEAT-2643-ship-before-merge/notes/research-FEAT-2643-ship-before-merge-goalcheck-plan.md
  must_fix: []
  branch: feat/FEAT-2643-ship-before-merge
  escalations:
  - id: E-03
    raised_by: harness-pm, harness-code-reviewer, fable-advisor
    question: Should the DEC-220 receipt gate be amended so receipt-less abandoned
      and rejected records can land (OQ-10)?
    domain: operator decision (scope change)
    routed_to: "orchestrator \u2192 main session (signature)"
    resolution: open. The plan text is made honest under option (a). Option (b) is
      fully costed in the OQ-10 text.
    decided_by: operator
    recorded_as: OQ-10
  adequacy_notes:
  - The scope reader's FAIL was on the draft delta. All its findings were applied
    in the same run (the plan team has no re-read step), so the roll-up is ESCALATE
    for OQ-10, not FAIL. The applied c2 fixes (branch binding, completion line, honest
    DEC-220 limits) were not re-read.
  - 'Orchestrator follow-up: apply''s record-panel of panel-c2.md replaced panel.readers,
    and goalcheck dropped out. Run `plan-merge.py record-panel --file <plan.yaml>
    --digest runs/2026-11-28-02-plan-product/digest.md --cycle 2` so goalcheck lands
    in panel.readers (INV-32). Run-01''s record-panel at cycle 1 was done in the draft
    step (change 5).'
  - Run 01 applied PF-6048, PF-fcf4, PF-7075, PF-74e3 and PF-8b55 (med and low) but
    never marked them resolved, so they still read open. Resolve them at signature.
    They were not re-litigated.
  - 'PF-6f18 (should-not-exist high: do not sign until OQ-10 is ruled into the plan
    text) is still open. It belongs to the operator''s ruling.'
  - 'Placement: abandon and reject code is in T-02, not in a new task, because gh-sync.py,
    test-gh-sync-abandon.py and post-merge-sweep.py are T-02''s. pm and should-not-exist
    both confirm a new task would overlap. reject writes at gh-sync.py:2112 (_record_station(feat_dir,
    ''rejected'')).'
  - 'Prototype gate: there is no end-user interaction and ui-reviewer self-scoped
    out, so no prototype is required. The operator may override.'
  - 'No scope: mission proportionality finding, so no downgrade is recommended. cycles_used
    is 0 because there were no send-backs.'
  sc_status:
  - id: operator
    verdict: partial
    method: inspection
    evidence: SC-01/03/04/10/17/18/19/22 via T-01/T-02/T-03. SC-20 commits reject
      on the branch only; landing is pending OQ-10 (goalcheck note).
  - id: code maintainer
    verdict: met
    method: inspection
    evidence: SC-05..09, SC-11, SC-13..16, SC-24 via T-01, T-02 item 3 and T-03. D-01
      signed (OQ-1).
  - id: orchestrator
    verdict: met
    method: inspection
    evidence: SC-02, SC-12, SC-21 and SC-23 via T-02 items 1 and 5 and T-03 items
      1-2.
  needs_approval: true
  severity_max: high
  matrix_ok: none
  coverage_gaps: []
  findings:
  - kind: substance
    scope: none
    severity: high
    reader: code-reviewer
    summary: T-02 checks for a non-default branch, not the branch that owns the feature.
    why: 'A terminal record could be committed on another feature''s branch. Applied:
      _require_feature_branch also binds to feature.json branch (merge-gate.py:222-230
      precedent), and a wrong-branch test was added (resolved_by T-02).'
  - kind: substance
    scope: none
    severity: high
    reader: code-reviewer
    summary: T-03's none-path procedure can commit rejected after a mirror SKIP.
    why: 'A SKIP exits 0. Applied: reject prints a completion line, the caller acts
      only on that line, and the full rejection record is committed (resolved_by T-03).'
  - kind: substance
    scope: none
    severity: med
    reader: code-reviewer
    summary: Both rewritten canonical-reader audit gates lose their assertion under
      PYTHONOPTIMIZE.
    why: 'assert is stripped under -O. Applied: verify drivers use an explicit sys.exit
      (resolved_by T-02).'
  - kind: substance
    scope: none
    severity: med
    reader: code-reviewer
    summary: T-02 omits the detached-HEAD dry-run tests promised by SC-21.
    why: 'Applied: four dry-run cases added (resolved_by T-02).'
  - kind: form
    scope: none
    severity: low
    reader: code-reviewer
    summary: Record D-06's reject commit order as an amendment to DEC-230, not an
      unchanged clause.
    why: 'Fixed in place: DEC-230 amend row (resolved_by T-03).'
  - kind: substance
    scope: none
    severity: high
    reader: should-not-exist
    summary: D-06's reject-landing promise is categorically voided by the DEC-220
      receipt gate the plan leaves unchanged; sign nothing until OQ-10 is ruled into
      the plan text, because the no-change ruling makes SC-20's commit work deliver
      a stranded record
    why: Every reject happens before open and so has no receipt. The plan text is
      now honest, but the ruling is the operator's (OQ-10). Left open as PF-6f18.
  - kind: substance
    scope: none
    severity: med
    reader: should-not-exist
    summary: Keep the OQ-11 restore step (striking it lands half-built code on main),
      but D-06 states 'the pull request carries only the feature directory' as a guaranteed
      property when it is an untested manual doc step enforced nowhere
    why: 'Applied: D-06 now calls it a procedure step that no gate enforces, and T-03
      adds a diff check before the PR (resolved).'
  - kind: substance
    scope: none
    severity: low
    reader: should-not-exist
    summary: "The abandon/reject default-branch refusal remedy ('run the verb in the\
      \ feature's worktree on its feature branch') is a dead end for a feature already\
      \ landed on the default branch with no live worktree \u2014 the exact kaya shape\
      \ the BRIEF itself cites"
    why: 'Applied: the remedy now includes cutting a branch first (resolved_by T-02).'
  - kind: substance
    scope: none
    severity: low
    reader: should-not-exist
    summary: OQ-12 (who commits on reject's none path) is moot until OQ-10 rules and
      should not be settled, or built against, first
    why: 'Applied: the OQ-12 text now carries this view and nothing is built against
      it (resolved).'
  readers:
  - reader: scope
    status: ran
    persona: harness-code-reviewer
    reason: none
  - reader: should-not-exist
    status: ran
    persona: fable-advisor
    reason: none
  - reader: design
    status: ran
    persona: harness-ui-reviewer
    reason: none
  - reader: goalcheck
    status: ran
    persona: harness-pm
    reason: none
artifact: /Users/molchairuangutai/GitHub/harness/.claude/worktrees/harness/FEAT-2643-ship-before-merge/.harness/harness/features/FEAT-2643-ship-before-merge/runs/2026-11-28-02-plan-product/digest.md
```
