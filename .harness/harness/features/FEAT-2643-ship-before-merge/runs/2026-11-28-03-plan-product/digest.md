# FEAT-2643 plan run 2026-11-28-03-plan-product: team report

**BLUF.** The plan now follows the operator's run-02 rulings and is still `pending`. Goalcheck finds
that every perspective is met: operator, code maintainer and orchestrator. `rejected` is deleted
across a 36-file census, with every file owned by one task. Abandon gains `--superseded-by` and now
splits on the Build-entry receipt. DEC-220 is unchanged. The c3 reader wave found one critical and
four high issues on the new pre-signature discard path. apply fixed all of them, but no reader has
re-read those fixes. **The verdict is ESCALATE** because two items are blocking signature questions:
OQ-4 (the run-01 highs, unchanged) and OQ-16 (the unread c3 fixes). Neither one reopens a ruling.

## Steps

|Step|Persona|Verdict|Artifact|
|---|---|---|---|
|draft (revise)|harness-pm|PASS|notes/research-revise-c3-reject-census.md, BRIEF.md, plan.yaml|
|scope|harness-code-reviewer|FAIL (c3 delta)|notes/review-harness-code-reviewer-plan-c3.md|
|should-not-exist|fable-advisor|ran, 1 info|transcribed in panel-c3.md|
|design|harness-ui-reviewer|FAIL (scoped in on the CLI refusal surface)|notes/review-harness-ui-reviewer-plan-c3.md|
|apply|harness-pm|PASS|notes/research-apply-c3-reader-wave.md, BRIEF.md, plan.yaml|
|goalcheck|harness-pm|PASS (all three perspectives met)|notes/research-FEAT-2643-ship-before-merge-goalcheck-plan.md|

## Tasks (order T-01 → T-02 → T-04 → T-03, all main-session-direct)

- **T-01:** shipped is derived, plus the PR window. INV-44 is retired (check_state/{plan,table,ctx}.py,
  structure_audit.py, and the INV-44 tests).
- **T-02:** covers finalize, ship writing nothing, and the deletion of record-pr and `gh-sync.py reject`.
  abandon gains `--superseded-by` and `--discard-uncommitted` and splits on the receipt. Before
  signature, abandon does its GitHub writes and then runs `feature-worktree.py discard` on the
  worktree and branch it validated. After signature it commits on the branch, opens the
  feature-directory-only PR, merges, and the D-03 sweep removes the worktree.
- **T-04 (new):** deletes the `rejected` station row, the `reject` judgement kind, and the
  orchestrator's `rejected` status and `judgement` field. Files: factory_config, judgements,
  validate-digest, the digest schemas, schemas/feature.json, templates, the orchestrator agent, and
  10 test files.
- **T-03:** procedure text in harness.md, github-mirror.md, SKILL.md, ledger, glossary and SPEC.
  It deletes reject-path.md, strikes DEC-230's reject clause (DEC-188 strike record), and amends
  DEC-203, DEC-138 and DEC-252. It also adds the terminal no-reader census and deletes the audit HTML.

## SCs

- **Added:** SC-25 (pre-signature discard), SC-26 and SC-27 (unit and integration refusals for the
  removed vocabulary), SC-28 (census: no reader left, no migration needed), and SC-29 (pre-signature
  refusals: a second checkout with the same basename, no reason comment, untracked work with
  showUntrackedFiles=no, a failed comment after a successful close).
- **Changed:** SC-13, SC-14, SC-18, SC-19, SC-20 (now `abandon --superseded-by`, with a byte-identical
  reason), SC-21, SC-22 and SC-23.
- **Removed:** none by id. The reject SC texts were rewritten in place.

## Lead assessment

- **The rulings were honoured.** pm's census was checked against the lead's own grep made before
  dispatch, and every file the lead found is in it. No task owns `feature_record/binding.py`, so
  DEC-220 stands. D-01, D-03 and D-04 are unchanged, D-02 stays dropped, and OQ-12 is removed as moot.
  No verify line starts with `env` (the lead grepped for it). There is one OVERLAP, argued with
  evidence: `test-check-plan-routes.py`. T-04 edits only the `case_41a` literal, and T-04 runs after
  T-02.
- **pm amended DEC-138 and DEC-252, which the operator did not name.** should-not-exist checked this
  and found both clauses become flatly false after the change. The operator's list is a floor, so
  these amends are warranted. OQ-14 lets the operator undo the DEC-138 one.
- **ui-reviewer scoped in.** It treated the CLI refusal and remedy text as a user surface. Its high
  duplicates scope's "incomplete GitHub disposition" high: one defect, two reporters, one remedy.
- **No prototype is required.** There is no end-user interaction beyond CLI refusals. The operator
  may override this.
- **No `scope: mission` finding,** so no downgrade is recommended. cycles_used is 0 (no send-backs).
- **Orchestrator follow-up (INV-32).** apply's `record-panel` of panel-c3.md replaced
  `panel.readers` again, so goalcheck is missing. Run `plan-merge.py record-panel --file <plan.yaml>
  --digest runs/2026-11-28-03-plan-product/digest.md --cycle 3`.
- **Stale open dispositions to settle at signature (GC-1):** PF-6f18 (its premise was dissolved by
  OQ-10), PF-7075 (moot under OQ-3), PF-6048 (SC-17 is now traced), and the other run-01 meds and lows
  that were applied but never marked (PF-fcf4, PF-74e3, PF-8b55). PF-8444 (the info finding on the
  recovery-required corner) also stays open. It is the ruled consequence of leaving DEC-220 alone.

```yaml
VERDICT: ESCALATE
DIGEST:
  headline: "FEAT-2643's plan now follows the run-02 rulings and is still pending.\
    \ rejected is deleted across a 36-file census. abandon gains --superseded-by and\
    \ splits on the Build-entry receipt, with DEC-220 unchanged. SC-25..SC-29 were\
    \ added and SC-13/14/18..23 changed; none were removed. Tasks run T-01\u2192T-02\u2192\
    T-04(new)\u2192T-03. Goalcheck finds every perspective met. Signature questions:\
    \ OQ-4, and OQ-16 because the c3 critical/high fixes are unread."
  open_questions:
  - id: OQ-4
    question: Unchanged. PF-c412, PF-6877, PF-7a23, PF-2fd1 and PF-145c are still
      disposition open. They are to be overruled at signature with the reason 'fix
      applied in T-01/T-02; operator re-read verified (OQ-4)'.
    blocking: true
  - id: OQ-16
    question: 'The c3 reader wave found 1 critical and 4 high issues on the new pre-signature
      discard path. Critical: discard could delete a checkout and branch other than
      the ones abandon validated. High: discard ran on an incomplete or empty GitHub
      disposition (scope and design each reported this). High: a wrong ticket at intake
      could be discarded with nothing written to GitHub. High: untracked work was
      missed under showUntrackedFiles=no. apply fixed all of them in T-02 and T-03
      and added SC-29. No reader has re-read those fixes, because the plan team has
      no re-read step. Recommendation: before signing, do a targeted re-read of T-02
      items for discard binding, disposition evidence and the untracked preflight,
      plus SC-29 and T-03''s intake text, either by the operator (as with OQ-4) or
      by one scope-reader pass.'
    blocking: true
  - id: OQ-13
    question: 'Changed at apply. Before signature, abandon now refuses whenever no
      reason comment would be posted. A feature with no recorded parent therefore
      needs --close-sources, with the source in source_issues. A feature with no ticket
      at all uses a direct feature-worktree.py discard --expect-worktree --expect-branch.
      DEC-203''s opt-in stands. Recommendation: accept the refusal.'
    blocking: false
  - id: OQ-14
    question: 'abandon --superseded-by keeps reject''s fixed prefix (''Superseded
      by #N: '' / ''No successor was named: '') ahead of the reason file''s unchanged
      bytes. That is mirror-assembled text, so D-06 amends DEC-138 and DEC-203''s
      no-prefix rule to name this one exception. The alternative is a label only,
      with the operator writing the link. Recommendation: amend.'
    blocking: false
  - id: OQ-15
    question: 'Changed at apply. A ticket found wrong at first-run intake returns
      awaiting_user with one recommendation: abandon --superseded-by N|none --close-sources.
      On the operator''s yes, the main session first writes a station-only plan.yaml
      (source_issues holds the ticket). Unlike the deleted reject, this closes the
      wrong ticket not_planned and labels it abandoned. The orchestrator digest''s
      judgement field is deleted outright: no stored digest carries it. Recommendation:
      accept.'
    blocking: false
  - id: GC-2
    question: 'Goalcheck gap. An intake abandon of a wrong ticket requires feature.json''s
      branch, which the template seeds as ''none''. T-03 item 2 writes a station-only
      plan.yaml but names no step that records the branch first. The refusal is loud
      (D-06(d)), so the failure is safe but the procedure is incomplete. Recommendation:
      the operator rules at signature whether T-03''s intake text must record the
      branch, or whether the direct-discard route covers it.'
    blocking: false
  files_touched:
  - .harness/harness/features/FEAT-2643-ship-before-merge/BRIEF.md
  - .harness/harness/features/FEAT-2643-ship-before-merge/plan.yaml
  - .harness/harness/features/FEAT-2643-ship-before-merge/notes/research-revise-c3-reject-census.md
  - .harness/harness/features/FEAT-2643-ship-before-merge/notes/research-apply-c3-proposal.md
  - .harness/harness/features/FEAT-2643-ship-before-merge/notes/research-apply-c3-decisions-affected.md
  - .harness/harness/features/FEAT-2643-ship-before-merge/notes/research-apply-c3-lanes.md
  - .harness/harness/features/FEAT-2643-ship-before-merge/notes/research-apply-c3-reader-wave.md
  - .harness/harness/features/FEAT-2643-ship-before-merge/notes/research-apply-c3rw-proposal.md
  - .harness/harness/features/FEAT-2643-ship-before-merge/notes/research-apply-c3rw-t03.md
  - .harness/harness/features/FEAT-2643-ship-before-merge/notes/research-apply-c3rw-decisions-affected.md
  - .harness/harness/features/FEAT-2643-ship-before-merge/notes/research-apply-c3rw-receipts.md
  - .harness/harness/features/FEAT-2643-ship-before-merge/notes/review-harness-code-reviewer-plan-c3.md
  - .harness/harness/features/FEAT-2643-ship-before-merge/notes/review-harness-ui-reviewer-plan-c3.md
  - .harness/harness/features/FEAT-2643-ship-before-merge/notes/research-FEAT-2643-ship-before-merge-goalcheck-plan.md
  - .harness/harness/features/FEAT-2643-ship-before-merge/observations/harness-pm.md
  - .harness/harness/features/FEAT-2643-ship-before-merge/runs/2026-11-28-03-plan-product/panel-c3.md
  - .harness/harness/features/FEAT-2643-ship-before-merge/runs/2026-11-28-03-plan-product/send-back-criteria.md
  - .harness/harness/features/FEAT-2643-ship-before-merge/runs/2026-11-28-03-plan-product/state.yaml
  expertise_update: []
  team: plan
  steps_run: 6
  cycles_used: 0
  members:
  - step: draft
    persona: harness-pm
    verdict: PASS
    headline: Revised to OQ-10/11/12. The census found 36 rejected readers, each owned
      by one task. New T-04 deletes the station, the judgement kind and the orchestrator
      status. Before signature, abandon discards through feature-worktree.py discard.
      SC-25..SC-28 added. One argued OVERLAP; check exits 0.
    files_touched:
    - .harness/harness/features/FEAT-2643-ship-before-merge/BRIEF.md
    - .harness/harness/features/FEAT-2643-ship-before-merge/plan.yaml
    - .harness/harness/features/FEAT-2643-ship-before-merge/notes/research-revise-c3-reject-census.md
    - .harness/harness/features/FEAT-2643-ship-before-merge/notes/research-apply-c3-proposal.md
    - .harness/harness/features/FEAT-2643-ship-before-merge/notes/research-apply-c3-decisions-affected.md
    - .harness/harness/features/FEAT-2643-ship-before-merge/notes/research-apply-c3-lanes.md
  - step: scope
    persona: harness-code-reviewer
    verdict: FAIL
    headline: Before signature, abandon could discard the wrong checkout, or erase
      the only record after a GitHub disposition that failed or was empty.
    files_touched:
    - .harness/harness/features/FEAT-2643-ship-before-merge/notes/review-harness-code-reviewer-plan-c3.md
  - step: should-not-exist
    persona: fable-advisor
    verdict: PASS
    headline: 'Every candidate named for removal is warranted: the discard verb, --discard-uncommitted,
      the DEC-138/252 amends, the judgement-field deletion and the successor prefix.
      One info: the recovery-required corner.'
    files_touched: []
  - step: design
    persona: harness-ui-reviewer
    verdict: FAIL
    headline: Scoped in on the CLI. Discard does not prove the GitHub record landed,
      and every preflight refusal recommends the destructive override.
    files_touched:
    - .harness/harness/features/FEAT-2643-ship-before-merge/notes/review-harness-ui-reviewer-plan-c3.md
  - step: apply
    persona: harness-pm
    verdict: PASS
    headline: All 9 c3 remedies applied. Discard is bound to the validated worktree
      and branch, deletes only after every comment and close landed, and refuses an
      empty disposition, untracked work and an ineligible target, each with its own
      remedy. SC-29 added. record-panel, set-panel and check exit 0.
    files_touched:
    - .harness/harness/features/FEAT-2643-ship-before-merge/plan.yaml
    - .harness/harness/features/FEAT-2643-ship-before-merge/BRIEF.md
    - .harness/harness/features/FEAT-2643-ship-before-merge/notes/research-apply-c3-reader-wave.md
    - .harness/harness/features/FEAT-2643-ship-before-merge/notes/research-apply-c3rw-proposal.md
    - .harness/harness/features/FEAT-2643-ship-before-merge/notes/research-apply-c3rw-t03.md
    - .harness/harness/features/FEAT-2643-ship-before-merge/notes/research-apply-c3rw-decisions-affected.md
    - .harness/harness/features/FEAT-2643-ship-before-merge/notes/research-apply-c3rw-receipts.md
  - step: goalcheck
    persona: harness-pm
    verdict: PASS
    headline: Operator, code maintainer and orchestrator are all met. OQ-10 dissolved
      run 02's operator partial. GC-1 lists stale dispositions; GC-2 is a gap where
      intake records no branch.
    files_touched:
    - .harness/harness/features/FEAT-2643-ship-before-merge/notes/research-FEAT-2643-ship-before-merge-goalcheck-plan.md
  must_fix: []
  branch: feat/FEAT-2643-ship-before-merge
  escalations: []
  adequacy_notes:
  - Readers' FAILs were on the c3 draft delta. All 9 c3 findings were applied in the
    same run. The plan team has no re-read step, so the critical and high fixes are
    unread; this is raised as OQ-16, not resolved here.
  - scope's 'incomplete GitHub disposition' high and design's 'record not established'
    high are one defect with two reporters. One remedy resolves both.
  - pm amended DEC-138 and DEC-252 beyond the DEC-230 strike and DEC-203 amend the
    operator named. should-not-exist checked this and found both clauses become false;
    the operator's list is a floor.
  - 'Orchestrator follow-up (INV-32): apply''s record-panel of panel-c3.md replaced
    panel.readers, and goalcheck dropped out. Run `plan-merge.py record-panel --file
    <plan.yaml> --digest runs/2026-11-28-03-plan-product/digest.md --cycle 3`.'
  - 'GC-1, stale open dispositions to settle at signature: PF-6f18 (premise dissolved
    by OQ-10), PF-7075 (moot under OQ-3), PF-6048 (SC-17 now traced). The other run-01
    meds and lows (PF-fcf4, PF-74e3, PF-8b55) were applied but never marked. PF-8444
    (info, recovery-required corner) stays open as the ruled consequence of leaving
    DEC-220 unchanged.'
  - 'Prototype gate: there is no end-user interaction beyond CLI refusal text, so
    no prototype is required. The operator may override.'
  - 'No scope: mission proportionality finding, so no downgrade is recommended. cycles_used
    is 0 because there were no send-backs.'
  - The no-migration proof is T-04's one-time census over the default-branch refs,
    a verify line that does not start with env. The lead grepped plan.yaml and found
    no verify line starting with env.
  - 'Reader outcomes: scope FAIL (1 critical, 3 high, 2 med substance, 1 low form,
    all applied). should-not-exist 1 info. design FAIL (1 high, 1 med, applied). goalcheck
    PASS.'
  sc_status:
  - id: operator
    verdict: met
    method: inspection
    evidence: SC-01/03/04/10/17 (T-01..T-03); abandon on both paths SC-18/19/20/22/25/29
      (T-02); DEC-220 untouched (goalcheck note)
  - id: code maintainer
    verdict: met
    method: inspection
    evidence: SC-05..09, SC-11, SC-13/23 (T-03), rejected removal SC-14/26/27/28 (T-01,
      T-02, T-04), SC-24 (T-03)
  - id: orchestrator
    verdict: met
    method: inspection
    evidence: SC-12 (T-03), SC-02 (T-02), SC-21 (T-02), SC-23 intake awaiting_user
      text (T-03) with SC-26/27 (T-04)
  needs_approval: true
  severity_max: critical
  matrix_ok: none
  coverage_gaps: []
  findings:
  - kind: substance
    scope: none
    severity: critical
    reader: code-reviewer
    summary: T-02 discard can delete a different checkout and branch from the one
      abandon validated.
    why: 'Applied: discard is bound to the validated worktree path and the feature.json
      branch before any GitHub write, with a test for a second checkout sharing the
      basename (resolved_by T-02). Not re-read (OQ-16).'
  - kind: substance
    scope: none
    severity: high
    reader: code-reviewer
    summary: T-02 treats an incomplete GitHub disposition as sufficient to discard.
    why: 'Applied: discard requires every close and reason comment to have landed,
      and refuses an empty disposition. Tests cover a failed comment after a successful
      close (resolved_by T-02).'
  - kind: substance
    scope: none
    severity: high
    reader: code-reviewer
    summary: T-02/T-03 wrong-ticket intake can delete the worktree without recording
      anything on GitHub.
    why: 'Applied: an empty disposition refuses, and intake writes a station-only
      plan with source_issues plus --close-sources (resolved). See OQ-15 and GC-2.'
  - kind: substance
    scope: none
    severity: high
    reader: code-reviewer
    summary: T-02 discard preflight can miss untracked work and mutate GitHub before
      refusing removal.
    why: 'Applied: untracked files are enumerated explicitly, with a test under showUntrackedFiles=no
      (resolved_by T-02).'
  - kind: substance
    scope: none
    severity: med
    reader: code-reviewer
    summary: T-02 successor comment can rewrite the reason bytes.
    why: 'Applied: binary copy, CRLF kept, and the SC-20 witness is byte-exact (resolved_by
      T-02).'
  - kind: substance
    scope: none
    severity: med
    reader: code-reviewer
    summary: T-03 misses a glossary reader and misstates the surviving DEC-238/203
      clauses.
    why: 'Applied: the glossary count, DEC-238 scoped to after signature, and DEC-203''s
      seven purposes and signed-only finalization (resolved_by T-03).'
  - kind: form
    scope: none
    severity: low
    reader: code-reviewer
    summary: The serialized task order and census pointer do not match the draft's
      dependencies and verify block.
    why: 'Fixed in place: tasks serialized T-01, T-02, T-04, T-03 and the pointer
      corrected.'
  - kind: substance
    scope: none
    severity: high
    reader: ui-reviewer
    summary: The pre-signature delete condition does not establish that the required
      reason/successor record landed.
    why: Same defect as scope's incomplete-disposition high. Applied with the same
      remedy (resolved_by T-02).
  - kind: substance
    scope: none
    severity: med
    reader: ui-reviewer
    summary: Every discard preflight failure recommends --discard-uncommitted, including
      target eligibility failures.
    why: 'Applied: exit 3 and exit 4 have distinct causes and remedies, and an eligibility
      refusal makes no GitHub write (resolved_by T-02).'
  - kind: substance
    scope: none
    severity: info
    reader: should-not-exist
    summary: Abandon's pre/post split keyed on receipt presence (build_entry is not
      None) sends a recovery-required record down the commit-on-branch path whose
      merge DEC-220 refuses, preserving the stranded-worktree disease in that one
      corner
    why: 'Left open as PF-8444: it is the ruled consequence of leaving DEC-220 unchanged
      (OQ-10). No task change.'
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
artifact: /Users/molchairuangutai/GitHub/harness/.claude/worktrees/harness/FEAT-2643-ship-before-merge/.harness/harness/features/FEAT-2643-ship-before-merge/runs/2026-11-28-03-plan-product/digest.md
```
