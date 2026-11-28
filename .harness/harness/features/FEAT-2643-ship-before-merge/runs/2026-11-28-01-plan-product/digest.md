# FEAT-2643 plan run 2026-11-28-01-plan-product: team report

**BLUF.** The plan is drafted, read, applied and goal-checked, and it is `pending` for signature.
It has 3 tasks, all main-session-direct; it amends DEC-252, DEC-200 and DEC-203 and adds a new
DEC-260. `plan-merge.py record-panel` and `check` both exited 0 (pm's report). Signature needs
four operator rulings first, so the verdict is ESCALATE, not PASS.

## Steps

|Step|Persona|Verdict|Artifact|
|---|---|---|---|
|draft|harness-pm|PASS|BRIEF.md, plan.yaml|
|scope|harness-code-reviewer|FAIL (on the draft)|notes/review-harness-code-reviewer-plan-c1.md|
|should-not-exist|fable-advisor|ran, 3 findings|transcribed in panel-c1.md|
|design|harness-ui-reviewer|PASS (out of scope, no UI)|notes/review-harness-ui-reviewer-plan-c1.md|
|apply|harness-pm|PASS|plan.yaml, BRIEF.md|
|goalcheck|harness-pm|PASS (operator pass, maintainer partial, orchestrator pass)|notes/research-FEAT-2643-ship-before-merge-goalcheck-plan.md|
|apply-fixup (lead send-back)|harness-pm|PASS|notes/research-ship-before-merge.md reconciled with the applied plan|

The reader fan-in is in `panel-c1.md`, together with the lead's resolutions.

## Lead assessment

- **Contradiction 1, settled by the lead: D-02.** should-not-exist said not to build pre-merge
  record-pr. scope said to harden it. I checked the source: `feature.json` `pr` has no reader in
  `bin/` apart from `_record_pr` (`gh-sync.py:871–889`). I chose to drop it, and pm deleted
  record-pr, `--pr` and the related helpers. The operator can override this at signature.
- **Contradiction 2, sent to the operator: D-01.** D-01 replaces the settled Q1 rule ("dir in the
  default tree") with "the default branch's plan.yaml reads done". scope objected to the departure;
  should-not-exist found it justified. Both readers accept the kaya hole, which scope verified at
  baseline. Overruling a settled decision is the operator's call, and I recommend D-01. The
  either-ref weakness is fixed under either rule: one authoritative snapshot, and if the refs
  disagree or one is unresolvable, the feature counts as not shipped.
- **Applied but not re-read.** pm applied scope's five high substance findings, but no step in this
  team re-reads them (O-10):
  - INV-26 reachability past the `board.py:441` exclusion, which I verified;
  - ship refusing before `load_config`;
  - sweep routing for abandoned and rejected features;
  - the `test-check-state-feat59.py` and `test-gh-sync-abandon.py` migrations;
  - the canonical-reader audit.
- **Prototype gate.** No end-user interaction is involved. ui-reviewer self-scoped out, so no
  prototype is required. The operator may override this.
- **No mission-scope proportionality finding.** No downgrade is recommended.
- **Orchestrator follow-up.** Run `plan-merge.py record-panel --digest <this file> --cycle 1` so
  that `goalcheck` lands in `panel.readers` (INV-32).

```yaml
VERDICT: ESCALATE
DIGEST:
  headline: 'FEAT-2643 has a 3-task plan, all main-session-direct, now pending signature.
    It amends DEC-252, DEC-200 and DEC-203 and adds DEC-260. record-panel and check
    exit 0. Before signing, the operator must rule on four things: D-01 replaces the
    settled Q1 rule, D-04 moves distill to before the merge, the lead dropped D-02,
    and high findings were applied but not re-read.'
  open_questions:
  - id: OQ-1
    question: 'D-01 replaces the settled Q1 rule. Q1 says shipped = done and the feature
      directory is in the default branch''s tree. D-01 says shipped = done and the
      default branch''s own plan.yaml reads done. The reason is kaya FEAT-01, which
      is on main at ready: under Q1, its branch writing done would count as shipped.
      scope verified this at baseline. Under either rule, one authoritative default-branch
      snapshot is read, and a disagreeing or unresolvable ref means not shipped. Lead
      recommends signing D-01. Restoring Q1 means re-planning T-01 item 1, SC-05,
      D-01 and the DEC-260 text.'
    blocking: true
  - id: OQ-2
    question: 'D-04 changes when distill runs. Feature-close distillation moves into
      the worktree after the operator says ''ship'' and before finalize. The one PR
      then carries the Expertise changes and merges through merge-gate.py merge-distill
      (DEC-253). The reason: the post-merge sweep removes the worktree, so a post-merge
      distill would need a second PR. pm and should-not-exist both support it. Approve?'
    blocking: true
  - id: OQ-3
    question: "The lead dropped D-02, settling a disagreement between the two readers.\
      \ feature.json `pr` has no reader in bin/ except `_record_pr` (gh-sync.py:871\u2013\
      889), so the PR number is no longer recorded. record-pr, --pr, _record_pr, _merged_pr_number\
      \ and _merged_pull_requests are deleted. DEC-200's PR-number paragraphs are\
      \ struck, and DEC-203's purpose 5 is retired. Override only if you want pre-merge\
      \ recording; that changes T-02 item 3, SC-11 and T-03."
    blocking: true
  - id: OQ-4
    question: "No step re-read the fixes for scope's five high substance findings.\
      \ Re-read applied T-01 and T-02 for:\n- INV-26 reachability past board.py:441\
      \ (also INV-33 and owed-handoff);\n- the ship refusal running before load_config;\n\
      - sweep routing for abandoned/rejected features;\n- the test-check-state-feat59.py\
      \ and test-gh-sync-abandon.py migrations;\n- the canonical-reader audit.\nLead\
      \ recommends signing after you re-read T-01's intent and T-02's items 1\u2013\
      2 yourself; commission a re-read only if those don't hold."
    blocking: true
  - id: OQ-5
    question: 'pm chose SC-18 / D-03: the post-merge sweep stops sending landed abandoned
      or rejected worktrees through gh-sync.py ship. They go straight to the receipt
      gate and to remove. At base, ship could move their cards to Done (pm read the
      code; nothing was run). Confirm, or keep those worktrees for disposal by hand.'
    blocking: false
  - id: OQ-6
    question: Is the possible duplicate ship-review comment acceptable? The sweep
      passes the newest notes/ship-review-*.md as --body-file. If ship reports FAILED,
      the worktree is kept and the next pull posts the comment again.
    blocking: false
  - id: OQ-7
    question: gh-sync.py recover-terminal still writes feature.json receipts on the
      default branch after the merge. pm left it out of scope as a recovery path,
      not ship. Confirm.
    blocking: false
  - id: OQ-8
    question: 'Harness defect (pm, draft): plan-merge.py apply exited 0 and printed
      APPLIED for a plan whose T-01 verify load_plan refuses. The first line, ''env
      -u ...'', was judged ''neither runnable nor manual''. The only sign was a VIOLATION
      line in the post-write check-state block. It should refuse before writing, and
      ''env -u'' is arguably a runnable form.'
    blocking: false
  - id: OQ-9
    question: 'Stale text left out of scope:

      - docs/invalid-states-audit.html still says cmd_ship calls _record_pr.

      - harness-orchestrator Expertise G-06 and G-10 (ship from the main checkout;
      the worktree refusal) will contradict the new flow after build. Flag both for
      the next distill.'
    blocking: false
  files_touched:
  - .harness/harness/features/FEAT-2643-ship-before-merge/BRIEF.md
  - .harness/harness/features/FEAT-2643-ship-before-merge/plan.yaml
  - .harness/harness/features/FEAT-2643-ship-before-merge/notes/research-ship-before-merge.md
  - .harness/harness/features/FEAT-2643-ship-before-merge/notes/research-plan-proposal.md
  - .harness/harness/features/FEAT-2643-ship-before-merge/notes/research-apply-c1-proposal.md
  - .harness/harness/features/FEAT-2643-ship-before-merge/notes/research-apply-c1-decisions-affected.md
  - .harness/harness/features/FEAT-2643-ship-before-merge/notes/research-FEAT-2643-ship-before-merge-goalcheck-plan.md
  - .harness/harness/features/FEAT-2643-ship-before-merge/notes/review-harness-code-reviewer-plan-c1.md
  - .harness/harness/features/FEAT-2643-ship-before-merge/notes/review-harness-ui-reviewer-plan-c1.md
  - .harness/harness/features/FEAT-2643-ship-before-merge/observations/harness-pm.md
  - .harness/harness/features/FEAT-2643-ship-before-merge/runs/2026-11-28-01-plan-product/panel-c1.md
  expertise_update: []
  team: plan
  steps_run: 7
  cycles_used: 0
  members:
  - step: draft
    persona: harness-pm
    verdict: PASS
    headline: BRIEF with 17 SCs and a 3-task main-session-direct plan; plan-merge
      check exit 0; proposes DEC-260
    files_touched:
    - .harness/harness/features/FEAT-2643-ship-before-merge/BRIEF.md
    - .harness/harness/features/FEAT-2643-ship-before-merge/plan.yaml
    - .harness/harness/features/FEAT-2643-ship-before-merge/notes/research-ship-before-merge.md
    - .harness/harness/features/FEAT-2643-ship-before-merge/notes/research-plan-proposal.md
  - step: scope
    persona: harness-code-reviewer
    verdict: FAIL
    headline: 'Do not sign the draft: D-01 departs from settled Q1, INV-26 skips the
      PR window, and PR-record commits can fail silently'
    files_touched:
    - .harness/harness/features/FEAT-2643-ship-before-merge/notes/review-harness-code-reviewer-plan-c1.md
  - step: should-not-exist
    persona: fable-advisor
    verdict: PASS
    headline: Do not build pre-merge record-pr (the pr field has no reader); trim
      two test over-builds; D-01 departure justified
    files_touched: []
  - step: design
    persona: harness-ui-reviewer
    verdict: PASS
    headline: No UI surface; self-scoped out
    files_touched:
    - .harness/harness/features/FEAT-2643-ship-before-merge/notes/review-harness-ui-reviewer-plan-c1.md
  - step: apply
    persona: harness-pm
    verdict: PASS
    headline: All 10 c1 findings applied; record-panel and check exit 0; D-02 dropped
      and record-pr deleted; D-01 snapshot rule fixed
    files_touched:
    - .harness/harness/features/FEAT-2643-ship-before-merge/plan.yaml
    - .harness/harness/features/FEAT-2643-ship-before-merge/notes/research-apply-c1-proposal.md
    - .harness/harness/features/FEAT-2643-ship-before-merge/notes/research-apply-c1-decisions-affected.md
  - step: goalcheck
    persona: harness-pm
    verdict: PASS
    headline: Operator pass, orchestrator pass; code maintainer partial pending the
      D-01 ruling
    files_touched:
    - .harness/harness/features/FEAT-2643-ship-before-merge/notes/research-FEAT-2643-ship-before-merge-goalcheck-plan.md
  - step: apply-fixup
    persona: harness-pm
    verdict: PASS
    headline: Research note reconciled with the applied plan (D-02 deletion, D-05
      PR-window exemptions); no plan change
    files_touched:
    - .harness/harness/features/FEAT-2643-ship-before-merge/notes/research-ship-before-merge.md
  must_fix: []
  branch: feat/FEAT-2643-ship-before-merge
  escalations:
  - id: E-01
    raised_by: harness-code-reviewer
    question: D-01 replaces the operator's settled Q1 shipped rule (directory in the
      default branch's tree) with 'the default branch's plan.yaml reads done'
    domain: operator decision
    routed_to: "orchestrator \u2192 main session (signature)"
    resolution: open; lead recommends D-01, and the either-ref weakness is fixed under
      either rule
    decided_by: operator
    recorded_as: OQ-1
  - id: E-02
    raised_by: harness-pm
    question: D-04 moves feature-close distill to before finalize (a scope change)
    domain: operator decision
    routed_to: "orchestrator \u2192 main session (signature)"
    resolution: open; pm recommends, and should-not-exist concurs
    decided_by: operator
    recorded_as: OQ-2
  adequacy_notes:
  - The scope reader's FAIL was on the draft. Its findings were applied in the same
    run (the plan team has no re-read step), so the roll-up is ESCALATE for operator
    rulings, not FAIL. OQ-4 names the text no one re-read.
  - "The lead settled the D-02 disagreement between readers after a source check (gh-sync.py:871\u2013\
    889 is the only `pr` reader). It is recorded as overridable in OQ-3."
  - 'Prototype gate: no end-user interaction, and ui-reviewer self-scoped out, so
    no prototype is required. The operator may override.'
  - 'No scope: mission proportionality finding, so no downgrade is recommended. cycles_used
    is 0: the one redispatch was a lead send-back of a stale research note, not a
    panel cycle.'
  - 'Orchestrator: run `plan-merge.py record-panel --file <plan.yaml> --digest runs/2026-11-28-01-plan-product/digest.md
    --cycle 1` so that goalcheck lands in panel.readers (INV-32).'
  - 'Reader outcomes:

    - scope: FAIL on the draft (5 high substance, 1 med substance, 1 med form).

    - should-not-exist: 3 findings.

    - design: self-scoped out.

    - goalcheck: operator pass, code maintainer partial, orchestrator pass.'
  sc_status:
  - id: operator
    verdict: pass
    method: inspection
    evidence: SC-01, SC-03, SC-04 and SC-18 via T-02; SC-10 via T-01; SC-17 via T-03
      (goalcheck note)
  - id: code maintainer
    verdict: partial
    method: inspection
    evidence: SC-05..09 and SC-14..16 via T-01; SC-11 via T-02; SC-13 via T-03. Turns
      on the D-01 ruling (OQ-1) and the D-02 drop (OQ-3)
  - id: orchestrator
    verdict: pass
    method: inspection
    evidence: "SC-02 via T-02 item 1 (finalize refusals a\u2013d); SC-12 via T-03\
      \ item 1 (ship sequence)"
  needs_approval: true
  severity_max: high
  matrix_ok: none
  coverage_gaps: []
  findings:
  - kind: substance
    scope: none
    severity: high
    reader: code-reviewer
    summary: T-01 / D-01 changes the operator's definition of shipped and can trust
      a stale ref.
    why: 'Kaya FEAT-01 is on the default tree at ready, so the two rules disagree.
      The either-ref read can trust a stale done blob. Applied: one-snapshot rule.
      The rule choice goes to the operator (OQ-1).'
  - kind: substance
    scope: none
    severity: high
    reader: code-reviewer
    summary: T-01 leaves the INV-26 PR-window check unreachable and does not preserve
      all applicable review checks.
    why: _inv26_feature_numbers rejects done at board.py:441 (lead verified), and
      INV-33 and owed-handoff are exempt too. Applied as D-05; not re-read (OQ-4).
  - kind: substance
    scope: none
    severity: high
    reader: code-reviewer
    summary: T-02 puts the unshipped refusal too late and leaves the sweep's wider
      terminal set unhandled.
    why: load_config can call gh or SKIP before cmd_ship. Abandoned and rejected candidates
      are routed through ship. Applied (refusal before preflight, SC-18); not re-read
      (OQ-4, OQ-5).
  - kind: substance
    scope: none
    severity: high
    reader: code-reviewer
    summary: T-02/T-03 do not ensure the PR number lands in the one PR.
    why: 'A commit failure warns and exits 0, and the ten-result scan is unbounded.
      Resolved by the lead''s D-02 drop: record-pr is deleted (OQ-3).'
  - kind: substance
    scope: none
    severity: high
    reader: code-reviewer
    summary: T-01 and T-02 leave existing, incompatible gate consumers outside the
      task files.
    why: "test-check-state-feat59.py:815\u2013836 and test-gh-sync-abandon.py:373\u2013\
      382 assume the old behaviour, and the canonical-reader audit needs coverage.\
      \ Applied; not re-read (OQ-4)."
  - kind: substance
    scope: none
    severity: med
    reader: code-reviewer
    summary: SC-17 is orphaned.
    why: 'No task traced the one-PR, one-remove ship procedure or its UAT. Applied:
      T-03 traces SC-17.'
  - kind: form
    scope: none
    severity: med
    reader: code-reviewer
    summary: T-03 omits DEC-200's live read-back clause and misclassifies the displaced
      open-time choice.
    why: "DECISIONS.md:6129\u20136137 is still live. Fixed in place: the decisions_affected\
      \ rows were re-derived after the D-02 drop."
  - kind: substance
    scope: none
    severity: med
    reader: should-not-exist
    summary: D-02/SC-11 pre-merge record-pr should not be built; deleting ship's _record_pr
      call satisfies every stated goal
    why: 'feature.json pr has no reader, and an extra commit after the PR opens re-triggers
      CI before a match-head merge. Applied: D-02 dropped.'
  - kind: proportionality
    scope: task
    severity: low
    reader: should-not-exist
    summary: T-01's SHIPPED_PREDICATE_BASE env toggle ships a permanently dead branch
      in test-shipped.py
    why: It imports a symbol that T-01 deletes. Trimmed at apply.
  - kind: proportionality
    scope: task
    severity: low
    reader: should-not-exist
    summary: SC-08's live-repo no-migration assertion is a one-time proof frozen as
      a permanent, ref-coupled integration test
    why: It ties the suite to a resolvable default ref in order to re-prove a tautology.
      Trimmed at apply.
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
artifact: /Users/molchairuangutai/GitHub/harness/.claude/worktrees/harness/FEAT-2643-ship-before-merge/.harness/harness/features/FEAT-2643-ship-before-merge/runs/2026-11-28-01-plan-product/digest.md
```
