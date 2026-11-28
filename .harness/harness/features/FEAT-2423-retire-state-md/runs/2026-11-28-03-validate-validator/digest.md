# Validate c1 — FEAT-2423-retire-state-md @ 3f6011d02bc53e82877ce0c8b40b86d6e8ce0a8c

**PASS: must_fix is empty and severity_max is med.** The diff was f5853fd8..3f6011d0. All five readers passed. The test matrix is met, with unit and integration receipts in `qa/`. Every automated SC (SC-04/06/07/08) was shown red at base by QA's own base-swap runs and mutants. Every inspection SC is met. All 23 decision amend/strike rows landed. SC-11 is a ship condition delivered at distillation (Q-04), not by this build. The one med finding is advisory: a test-witness gap in T-02's new SC-06 routing case. It does not gate (`gates.review: advisory_unless_high`).

## Members

| step | persona | verdict | artifact |
|---|---|---|---|
| qa | harness-qa | PASS | notes/review-harness-qa-c1.md (+ runs/…/qa/manifest-{unit,integration}.json) |
| code | harness-code-reviewer | PASS | notes/review-harness-code-reviewer-c1.md |
| security | harness-security-reviewer | PASS (in scope, no findings) | notes/review-harness-security-reviewer-c1.md |
| ui | harness-ui-reviewer | PASS (self-scoped out, census given) | notes/review-harness-ui-reviewer-c1.md |
| goalcheck | harness-pm | PASS | notes/research-FEAT-2423-retire-state-md-goalcheck-validate-c1.md |

## Findings, ranked (none gate)

1. **F1: T-02 · substance · med · plausible/regression/harness.** Raised by code-reviewer (med) and qa F-01 (low, contrived/no_worse/harness); this is one defect.
   - **Defect:** `tests/integration/test-check-domain-post.py:942–945` (`run_budget_denials_route_to_live_records`) excludes only `missing required section` and `Authority pointer`. A Done-when Scope diagnostic (`handoff_done_when.py:371`) or a sibling-load failure (`check-domain.py:2335`) can sit beside the cap and the case stays green. QA's mutant M5 proved this.
   - **Severity:** I kept code-reviewer's med. The exposure it rated is plausible, so the practicality rule does not lower it, and I never raise QA's low. In my reading, vs_today is closer to no_worse: the witness is new and production behaviour at the pin is correct, since QA's M1–M4 each redden their own leg. Rescoring it that way still would not lower it, because the trigger is plausible.
   - **Remedy:** cheap and inside T-02's files. Add the absent Done-when needles, e.g. QA's `follow templates/HANDOFF.md` and the load-failure wording. Advisory.
2. **F2: T-02 · substance · low · plausible/regression/harness (code-reviewer).**
   - **Defect:** the retargeted clean-tracked sweep witness (`test-check-domain-worktree.py:419–421,443–515`) can count a schema-only feature.json diagnostic as the budget red.
   - **Mitigation:** the sweep selection is still observed, and F1's case binds the actual budget text. Advisory.
3. **F3: form · low · routine/no_worse/harness (code-reviewer, labelled SCOPE CHANGE).** I assessed and dismissed it as a scope change.
   - **What it found:** 24 diff paths sit outside the T-01..T-07 `files:` union.
   - **Why it is not scope:** all 24 are this feature's own BRIEF, plan, feature.json, notes, observation and plan-run records. All 80 implementation paths are declared. Nothing shipped is unbound, so this does not reach the operator as a scope change.

Not findings: the PM advisories (no `kind` given) and QA's harness-defect report go to `open_questions`, non-blocking:

- **A-1 (DEC-120 text).** I verified it at the worktree, `DECISIONS.md:2396–2400`. The text says in-flight features are listed from `features/*/feature.json`, but the station lives in plan.yaml (DEC-191).
- **A-2 (succession.md:50).** I verified it. "cited run digests" on the crash path, which has no citing handoff; the step-1 pointer resolves it.
- **Q-QA-01.** bash-write-guard parses a `>` inside a quoted heredoc body as a redirect target.

## Adequacy

- **QA receipts:** these are this host's interpreter and environment, not CI.
  - Each task landed its tests and code in one commit, so the test-first order cannot be read from history. QA's whole-tree base-swaps (pin tests on base code and the inverse) stand in for it, and they are the fail-first evidence of record.
- **Security:** it measured rather than predicted. A base-to-pin comparison of AST, manifest and blob showed the only lost shape match is the retired direct feature child, and no write grant was gained. Its clean result is falsification-backed.
- **Empty greps:** each SC-01/03/10 grep was checked against a known positive at base (40, 64/75, 6 and 22 hits). The quoted-literal `"STATE"` pattern has no exact base positive. The reviewer proved it can match with a split-literal probe, and c2 research predicted this.
- **SC-04/06/07/08 bound to QA:** pm graded them pending-qa-c1 (OQ-01). I bind them to QA's receipts and fail_first: met.
- **SC-11:** a ship condition. This validator-lead's own repository Expertise G-01 still names the file and must be dropped at this feature's distillation. So must code-reviewer G-05.

## Fix order

None required. If F1 and F2 are taken, they touch disjoint T-02 test files and can be fixed in either order.

```yaml
VERDICT: PASS
DIGEST:
  headline: 'FEAT-2423 passes validation at 3f6011d0. The matrix is met, every automated
    SC is red at base and green at the pin, all inspection SCs and the 23 decision
    rows are met, and must_fix is empty. One med advisory remains: the SC-06 handoff-witness
    gap in T-02. SC-11 is pending to distillation by ruling Q-04.'
  team: validate
  steps_run: 5
  cycles_used: 0
  members:
  - step: qa
    persona: harness-qa
    verdict: PASS
    headline: test_matrix met at 3f6011d0 with unit (75) and integration (94) receipts;
      SC-04/06/07/08 red at base f5853fd8 via base-swap and mutants
    files_touched:
    - .harness/harness/features/FEAT-2423-retire-state-md/runs/2026-11-28-03-validate-validator/qa/manifest-unit.json
    - .harness/harness/features/FEAT-2423-retire-state-md/runs/2026-11-28-03-validate-validator/qa/manifest-integration.json
  - step: code
    persona: harness-code-reviewer
    verdict: PASS
    headline: Spec stage clean on all inspection SCs and GC-03; two T-02 test-witness
      gaps (med, low) and one administrative-path form note
    files_touched: []
  - step: security
    persona: harness-security-reviewer
    verdict: PASS
    headline: 'In scope, no findings: base-to-pin AST compare shows no write grant
      gained and no live artifact loses a rule'
    files_touched: []
  - step: ui
    persona: harness-ui-reviewer
    verdict: PASS
    headline: 'Self-scoped out with census: only rendered change is the operator-directed
      org.html deletion, no live link'
    files_touched: []
  - step: goalcheck
    persona: harness-pm
    verdict: PASS
    headline: All four perspectives pass; 23/23 decision amend/strike rows met; SC-11
      pending by ruling Q-04
    files_touched: []
  must_fix: []
  files_touched:
  - .harness/harness/features/FEAT-2423-retire-state-md/runs/2026-11-28-03-validate-validator/qa/manifest-unit.json
  - .harness/harness/features/FEAT-2423-retire-state-md/runs/2026-11-28-03-validate-validator/qa/manifest-integration.json
  branch: none
  open_questions:
  - id: OQ-A1
    question: pm advisory A-1, low (T-05, plausible/no_worse/harness; no kind given),
      verified at DECISIONS.md:2396-2400. The rewritten DEC-120 says the main session
      lists in-flight features from features/*/feature.json, but station lives in
      plan.yaml (DEC-191). Tighten the wording in a later touch? Not must_fix.
    blocking: false
  - id: OQ-A2
    question: pm advisory A-2, low (T-03, plausible/no_worse/harness; no kind given),
      verified at references/succession.md:50. The disk-only crash path says 'cited
      run digests', but no handoff exists there to cite one; the step-1 pointer to
      the latest accepted digest resolves it. Reword? Not must_fix.
    blocking: false
  - id: Q-QA-01
    question: 'Harness defect: QA reports bash-write-guard read a ''>'' inside a quoted
      python heredoc body as a redirect target and blocked the command. Should the
      guard skip heredoc bodies?'
    blocking: false
  - id: Q-QA-02
    question: Should F1 be taken as an optional cheap fix inside T-02's files before
      ship? That means adding the absent Done-when and load-failure needles to run_budget_denials_route_to_live_records
      so its 'no Done when problem' clause is fully witnessed.
    blocking: false
  escalations: []
  expertise_update: []
  adequacy_notes:
  - QA receipts are from this host's interpreter and environment, not CI.
  - Test-first order cannot be read from history, because each task committed its
    tests and code together. QA's whole-tree base-swaps and mutants M1-M6 are the
    fail-first evidence of record.
  - Security ran falsification (a base-to-pin AST, manifest and blob compare) rather
    than prediction, so its clean result adds assurance.
  - 'Every empty SC-01/03/10 grep was checked against a known positive at base: 40,
    64/75, 6 and 22 hits. The quoted-literal STATE pattern has no exact base positive;
    a split-literal probe showed it can match.'
  - pm graded SC-04/06/07/08 pending-qa-c1; the lead binds them to QA's receipts and
    fail_first as met.
  - F3 (24 diff paths outside the tasks' files union) was assessed and dismissed as
    a scope change. All 24 are this feature's own BRIEF, plan, feature.json, notes
    and plan-run records; all 80 implementation paths are declared.
  - 'SC-11 ship condition: validator-lead repository Expertise G-01 and code-reviewer
    G-05 still name the file at the pin and must be dropped at this feature''s distillation.'
  sc_status:
  - id: SC-01
    verdict: met
    method: inspection
    evidence: git ls-tree finds 0 features/*/STATE.md at 3f6011d0 (40 at base); templates/STATE.md
      cat-file exits 128 (pm, code-reviewer)
  - id: SC-02
    verdict: met
    method: inspection
    evidence: SKILL.md:38-53 step 1 reads plan.yaml, feature.json runs and the accepted
      digest, with D-01 verbatim; succession.md:48-51 (pm, code-reviewer)
  - id: SC-03
    verdict: met
    method: inspection
    evidence: all four greps exit 1 at pin; base positives 64/6/75; quoted-literal
      probe proven (pm, code-reviewer)
  - id: SC-04
    verdict: met
    method: automated
    evidence: test-check-state-table.py:126 green in manifest-integration.json; red
      at base, '5 of 30 checks failed' (qa)
  - id: SC-05
    verdict: met
    method: inspection
    evidence: RE_STATE_MD/_rule_state_md absent at pin; every SHAPE_PATTERNS, SHAPE_RULES
      and _SWEEP_PATTERNS entry names a live file (code-reviewer, pm)
  - id: SC-06
    verdict: met
    method: automated
    evidence: test-check-domain-post.py:932 green at pin; base red on (c); mutants
      M1-M4 each redden one leg; F1 advisory gap (qa)
  - id: SC-07
    verdict: met
    method: automated
    evidence: 15 named integration suites exit 0 in manifest-integration.json; base-swap
      and inverse swaps red (qa)
  - id: SC-08
    verdict: met
    method: automated
    evidence: 5 named unit suites exit 0 in manifest-unit.json; inverse swap reddens
      test-answers-provenance.py (qa)
  - id: SC-09
    verdict: met
    method: inspection
    evidence: 23/23 rows landed; DEC-45 struck naming DEC-188; no Amended-by; index
      diff empty; anchors exit 0 (pm, code-reviewer)
  - id: SC-10
    verdict: met
    method: inspection
    evidence: "-w STATE grep empty at pin (22 at base); SPEC \xA72/\xA710/\xA715 name\
      \ live records with D-01 verbatim (pm, code-reviewer)"
  - id: SC-11
    verdict: pending-by-ruling-Q-04
    method: inspection
    evidence: ship condition delivered at distillation; G-01 and G-05 still present
      at pin as expected (pm, code-reviewer)
  needs_approval: false
  severity_max: med
  matrix_ok: true
  coverage_gaps:
  - 'F1/F-01: SC-06''s handoff leg does not exclude all Done-when or load-failure
    diagnostics; mutant M5 stays green (advisory, T-02)'
  - 'F2: the clean-tracked sweep witness can accept a schema-only feature.json diagnostic
    as the budget red (advisory, T-02)'
  - Test-first order cannot be read from commit history; QA's base-swap reds stand
    in
  findings:
  - exposure:
      trigger: plausible
      vs_today: regression
      control: harness
    kind: substance
    scope: none
    severity: med
    reader: code-reviewer, qa
    summary: 'T-02: run_budget_denials_route_to_live_records (test-check-domain-post.py:942-945)
      excludes only ''missing required section'' and ''Authority pointer''. A Done-when
      Scope or load-failure diagnostic beside the cap still passes (qa mutant M5).'
    why: 'One defect, two readers. Code-reviewer rated it med, plausible/regression;
      qa rated it low, contrived/no_worse. Med is kept because plausible exposure
      blocks practicality lowering and the lead never raises. It is advisory: production
      behaviour is correct at the pin (M1-M4) and gates.review is advisory_unless_high.'
  - exposure:
      trigger: plausible
      vs_today: regression
      control: harness
    kind: substance
    scope: none
    severity: low
    reader: code-reviewer
    summary: 'T-02: the retargeted clean-tracked sweep witness (test-check-domain-worktree.py:419-421,443-515)
      can count a schema-only feature.json diagnostic as the budget red.'
    why: The sweep selection is still observed, and the SC-06 case binds the real
      budget text. Advisory.
  - exposure:
      trigger: routine
      vs_today: no_worse
      control: harness
    kind: form
    scope: none
    severity: low
    reader: code-reviewer
    summary: 24 diff paths sit outside the T-01..T-07 files union; the reader labelled
      this SCOPE CHANGE.
    why: Assessed and dismissed as a scope change. All 24 are this feature's own administrative
      records (BRIEF, plan, feature.json, notes, plan runs), and all 80 implementation
      paths are declared.
  readers:
  - reader: qa
    status: ran
    persona: harness-qa
    reason: none
  - reader: code
    status: ran
    persona: harness-code-reviewer
    reason: none
  - reader: security
    status: ran
    persona: harness-security-reviewer
    reason: none
  - reader: ui
    status: ran
    persona: harness-ui-reviewer
    reason: none
  - reader: goalcheck
    status: ran
    persona: harness-pm
    reason: none
artifact: /Users/molchairuangutai/GitHub/harness/.claude/worktrees/harness/FEAT-2423-retire-state-md/.harness/harness/features/FEAT-2423-retire-state-md/runs/2026-11-28-03-validate-validator/digest.md
```
