# Validate c2 — FEAT-2682-backlog-exposure @ 79ba3e93

**PASS.** All three run-02 must-fix items are closed at `79ba3e93fb39d75583e08fe4c70acc7cb53c12cd` (base main `eb7f253b`). Five readers PASS; must_fix is empty; severity_max is med (one form finding, advisory under `gates.review: advisory_unless_high`).

## Run-02 must-fix closure

1. **Colon in an unrated reason — closed.** `_backlog_title` (gh-sync.py:2163) refuses a leading-whitespace title with exit 2 before any gh call, per the advisor's option B. Cases K7/K8 cover it. QA reproduced the mutant (whitespace check removed → K7 and K8 red) and found both red at 446a5e2f; pm independently ran the same mutants. briefing.md:26 states the reason may not contain `:`.
2. **Colon-less known nature — closed.** Case P: `bug` exits 1 with no gh call, J still exits 2; the mutant that drops `or not rest` reddens P (qa, pm). pm now grades SC-04 met on its literal text.
3. **Code grade — closed.** code-reviewer measured `code-grade.py --base eb7f253b --head 79ba3e93` pass. T-01 verify exits 0, red-first 37/37 (qa).

Security ran 24 offline probes: no missing, malformed or discounted item reaches issue creation, and no gh call precedes batch validation. UI self-scoped out on a measured 31-path census.

## Advisory, not must-fix (ranked)

1. **(med, form; plausible/regression/user) — code-reviewer.** briefing.md:25–29 and harness-ship.md:60–64 never say a title that starts with a space is refused for rated items too. So `bug:plausible/regression/chance: a defect` filed at 446a5e2f and now exits 2. The refusal text (gh-sync.py:2168) does say "the title follows the exposure's ':' directly", but it leads with an unrated-reason guess that misleads on a rated item. This fails closed: nothing wrong reaches GitHub, and the operator retries without the space. **Recommendation:** add one sentence to both docs in this run (form, never re-read), with no re-gate. Kept out of must_fix because the reader itself rated it "clarify the docs without regating". This is the last signed rework round, and an un-fixed instance costs one retry.
2. **(low, form) — qa + pm OQ-1, deduplicated.** T-01's verify red-first regex covers only J/K1-6/L/M (37), so K7, K8 and P are witnessed by hand mutants alone. Two independent lenses reproduced those mutants. I resolve pm's OQ-1 here rather than send it to the operator: accept the mutant evidence for this ship. Extending the regex would edit signed plan text for no gating gain, so it is a backlog candidate.
3. **(low) — qa.** `refused_case` asserts the exit code, not the cause text. Today K7 and K8 hit the intended refusal, per probe and mutant. Rated contrived/no_worse/harness.
4. **(low, form) — qa.** The module docstring's case list omits K7, K8 and P.
5. **Unchanged, already ruled:** option-operand concealment (security), the repr echo, run-02 coverage gaps and the accepted `unrated=reason:more` residual. These are backlog candidates and are not re-raised.

## Adequacy

- The PASS rests on host runner receipts in `qa/manifest-{unit,integration}.json` (75 and 94 named tests), not on CI.
- This time QA kept its logs inside its note and wrote no `notes/qa-c2-*.log`.

Readers: `notes/review-harness-{qa,code-reviewer,security-reviewer,ui-reviewer}-c2.md`, `notes/research-FEAT-2682-backlog-exposure-goalcheck-validate-c2.md`.

```yaml
VERDICT: PASS
artifact: /Users/molchairuangutai/GitHub/harness/.claude/worktrees/harness/FEAT-2682-backlog-exposure/.harness/harness/features/FEAT-2682-backlog-exposure/runs/2026-11-28-03-validate-validator/digest.md
DIGEST:
  headline: 'FEAT-2682 @79ba3e93: all three run-02 must-fix items are closed (code-grade
    passes, case P exits 1, K7/K8 refuse a cut title, each fix shown red under its
    mutant), all five readers PASS, and must_fix is empty. One med form advisory remains:
    the docs don''t say a spaced title is refused.'
  team: validate
  steps_run: 5
  cycles_used: 0
  members:
  - step: qa
    persona: harness-qa
    verdict: PASS
    headline: Unit and integration receipts green at the pin. T-01 verify exits 0
      with red-first 37/37. K7/K8/P go red under their mutants and were red at 446a5e2f.
    files_touched:
    - .harness/harness/features/FEAT-2682-backlog-exposure/runs/2026-11-28-03-validate-validator/qa/manifest-unit.json
    - .harness/harness/features/FEAT-2682-backlog-exposure/runs/2026-11-28-03-validate-validator/qa/manifest-integration.json
  - step: code
    persona: harness-code-reviewer
    verdict: PASS
    headline: 'Run-02 blockers 1-3 closed and code-grade passes. One med form note:
      the docs should state the leading-space title refusal.'
    files_touched: []
  - step: security
    persona: harness-security-reviewer
    verdict: PASS
    headline: No new security surface. 24 probes found no bypass and no gh call before
      batch validation.
    files_touched: []
  - step: ui
    persona: harness-ui-reviewer
    verdict: PASS
    headline: 'Self-scoped out by a measured census: 31 changed paths, none rendered
      UI.'
    files_touched: []
  - step: goalcheck
    persona: harness-pm
    verdict: PASS
    headline: Both perspectives pass. SC-01..06 are met, SC-04 now on its literal
      text. DEC-138/260/174 hold.
    files_touched:
    - .harness/harness/features/FEAT-2682-backlog-exposure/observations/harness-pm.md
  must_fix: []
  branch: none
  files_touched:
  - .harness/harness/features/FEAT-2682-backlog-exposure/runs/2026-11-28-03-validate-validator/qa/manifest-unit.json
  - .harness/harness/features/FEAT-2682-backlog-exposure/runs/2026-11-28-03-validate-validator/qa/manifest-integration.json
  - .harness/harness/features/FEAT-2682-backlog-exposure/observations/harness-pm.md
  - .harness/harness/features/FEAT-2682-backlog-exposure/runs/2026-11-28-03-validate-validator/state.yaml
  open_questions: []
  escalations: []
  expertise_update: []
  adequacy_notes:
  - 'Recommended, form, no re-gate: add one sentence to briefing.md and harness-ship.md
    saying a title must follow the exposure''s '':'' directly, because a leading space
    is refused for rated items too. Without it, `bug:plausible/regression/chance:
    a defect` filed at 446a5e2f and now exits 2. This fails closed and the operator
    can retry.'
  - pm OQ-1 is resolved by the lead and not sent to the operator. K7, K8 and P are
    witnessed only by hand mutants, which qa and pm each reproduced independently.
    Extending T-01's verify regex would edit signed plan text, so it is a backlog
    candidate.
  - QA's assurance is host runner receipts (unit 75 and integration 94 named tests),
    not CI.
  - 'Ruled advisories are unchanged and not re-raised: option-operand concealment,
    the repr echo, the run-02 coverage gaps and the accepted unrated=reason:more residual.'
  - No run-02 must-fix item is carried forward unmeasured. Each closure was re-measured
    at 79ba3e93 by the lens that raised it (code-reviewer) and by qa or pm.
  sc_status:
  - id: SC-01
    verdict: met
    method: automated
    evidence: J and K1-K6 refuse (exit 2, no gh call, no receipt), plus new K7/K8.
      Red-first 37/37 (qa, pm).
  - id: SC-02
    verdict: met
    method: automated
    evidence: L1-L3 refuse and name DEC-260, and N1 files the adversary item. Security's
      24 probes found no admitting path.
  - id: SC-03
    verdict: met
    method: automated
    evidence: M1-M3 pass at the pin. The no-colon reason rule narrows accepted input
      without changing the body line (pm).
  - id: SC-04
    verdict: met
    method: automated
    evidence: 'Case P: `bug` exits 1 with no gh call, and J still exits 2. The mutant
      that drops `or not rest` reddens P (qa, pm). This was partial in run 02.'
  - id: SC-05
    verdict: met
    method: inspection
    evidence: gh-sync.py at 79ba3e93 imports panel_findings (line 117) and uses EXPOSURE_UNRATED,
      exposure_faults and is_discounted. The value-literal grep counts 0.
  - id: SC-06
    verdict: met
    method: inspection
    evidence: briefing.md lines 25-29 state the exposure per row, 'struck by DEC-260'
      and nature:<exposure>:title. The harness.md shipped row states the form.
  - id: DEC-138
    verdict: met
    method: inspection
    evidence: keep; premise holds (pm, DECISIONS.md:3213)
  - id: DEC-260
    verdict: met
    method: inspection
    evidence: keep; no value literal added by _backlog_title (pm, DECISIONS.md:8840)
  - id: DEC-174
    verdict: met
    method: inspection
    evidence: keep; the fix commit [harness:t-01] is main-session-direct (pm, DECISIONS.md:4550)
  needs_approval: false
  severity_max: med
  matrix_ok: true
  coverage_gaps:
  - T-01 verify red-first regex omits K7/K8/P; witnessed only by qa's and pm's mutants
  - refused_case asserts exit code, not cause text
  - test module docstring case list omits K7/K8/P
  - 'Run-02 gaps unchanged (ruled backlog): flag non-admission, off-enum vs_today/control,
    K6 shape, Q-02 sync-off'
  findings:
  - exposure:
      trigger: plausible
      vs_today: regression
      control: user
    kind: form
    scope: none
    severity: med
    reader: code-reviewer
    summary: 'T-01: briefing.md and harness-ship.md never say a title starting with
      a space is refused for rated items too. A naturally spaced rated item that filed
      at 446a5e2f now exits 2, and the refusal text leads with an unrated-reason guess.'
    why: 'Kept advisory at the reader''s med; this is form, so it is a doc-only fix
      in this run with no re-gate. The failure is closed: no gh call, no receipt,
      and the refusal text says the title follows the '':'' directly. The reader recommends
      clarifying without regating.'
  - exposure:
      trigger: plausible
      vs_today: no_worse
      control: harness
    kind: form
    scope: none
    severity: low
    reader: qa, pm
    summary: 'T-01: the verify red-first regex covers J/K1-6/L/M only, so K7, K8 and
      P are witnessed by hand mutants alone'
    why: Deduplicated from qa's coverage gap and pm's OQ-1. Two independent lenses
      reproduced the mutants, and changing the regex edits signed plan text. Backlog
      candidate.
  - exposure:
      trigger: contrived
      vs_today: no_worse
      control: harness
    kind: substance
    scope: none
    severity: low
    reader: qa
    summary: 'T-01: refused_case asserts the exit code but not the cause text'
    why: K7 and K8 hit the intended refusal today per probe and mutant. Contrived/no_worse/harness,
      so it is advisory.
  - exposure:
      trigger: routine
      vs_today: no_worse
      control: harness
    kind: form
    scope: none
    severity: low
    reader: qa
    summary: 'T-01: the test-gh-backlog-issue-types.py module docstring case list
      does not name K7, K8 or P'
    why: Documentation only. Advisory.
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
```
