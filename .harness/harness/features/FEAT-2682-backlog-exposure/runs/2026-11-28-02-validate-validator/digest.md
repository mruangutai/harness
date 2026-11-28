# Validate c1 — FEAT-2682-backlog-exposure @ 446a5e2f

**FAIL.** The refusal gate works and is test-first: QA's matrix is green, red-first is 37/37 against merge-base eb7f253b, and goal-check passes both perspectives. The build fails the production code-grade bar, though: `cmd_backlog` is grade 3 against a bar of 4. Two cheap T-01 defects in `_parse_backlog_items` also need fixing. All three are T-01 and main-session-direct (DEC-174, plan lanes).

## Must-fix, in fix order

1. **(med) An unrated reason containing a colon silently misfiles.** Reported by code-reviewer (high) and pm (low, A-01).
   - **Witness:** `bug:unrated=see: link:title` files the title `link:title` with reason `see`, under receipt key `bug:link:title`.
   - **Severity reconciled to med.** The trigger is plausible and the failure is a new silent path, so the defect is real. But the outcome is a visible GitHub issue that can be edited. No discounted or malformed rating gets through, since `unrated` is never discounted. That keeps it below high.
   - **Acceptance:** a committed case with a colon-bearing reason either refuses before any gh call (exit 2, `calls == []`, no receipt) or files the intended title. briefing.md and harness-ship.md must state the rule. Removing the fix must turn that case red.
   - If no unambiguous encoding fits the signed item form `unrated=<reason>`, see OQ-3.
2. **(med) A colon-less known nature exits 2 instead of 1.** Reported by code-reviewer.
   - **Problem:** SC-04 reads "a colon-less item still exits 1". The item `bug` exits 2 at the pin. The existing test covers only `typo-no-colon`, which has an unknown nature.
   - This is the literal reading of SC-04 against the narrowed reading behind pm's "met" (G-10). The letter fix is cheap and inside T-01's files.
   - **Acceptance:** a case with `bug` exits 1 with no gh call, J (`bug:a defect`) still exits 2, and the new case goes red when its check is removed.
3. **(high) Production code grade fails.** Reported by code-reviewer and independently re-measured by security-reviewer.
   - **Measurement:** `code-grade.py --base eb7f253b --head 446a5e2f` exits 1. `cmd_backlog` (gh-sync.py:2269) is grade 3 against bar 4: cyclomatic 6, cognitive 6, ABC 20.6.
   - **Acceptance:** at the new tip, code-grade over merge-base..tip exits 0 for gh-sync.py. T-01's verify still exits 0, with red-first 37/37 plus the cases added in items 1 and 2.
   - This goes last because items 1 and 2 edit the same parse path.

## Assessed and kept advisory, not must-fix

- **security (med, substance; plausible/no_worse/adversary): stripping value-taking options can hide an item from validation.**
  - It stays out of must-fix because the hidden item is used up as an option value and never filed. No malformed or discounted item reaches GitHub, and QA probe (d) confirms that no flag lets one through.
  - Whoever controls argv is the operator, who could simply leave the item out.
  - The option parsing predates this diff (no_worse).
  - Recommend a backlog item.
- **security (low): a refused item is echoed back as a repr.** Advisory.
- **code-reviewer (med, grade 2): `case_m` in the test file is grade 2.** The reviewer says it does not block on its own. Advisory.
- **qa (form) coverage gaps:**
  - `exposure_faults` is pinned only by K1, an off-enum trigger. Off-enum vs_today and control values have no case.
  - The Q-02 rule (refuse even with sync off) has only a probe: the pin exits 2 and the base exits 0.
  - K6 covers only a missing exposure.
  - Flag non-admission has only a probe.
  - Cheap to add during the fix. None is gating.
- **ui:** self-scoped out on a measured census: 15 paths changed, none a rendered UI.

## Adequacy

- QA's assurance rests on its runner receipts (`qa/manifest-unit.json`, `qa/manifest-integration.json`) on this host, not on CI.
- **The build receipt is contradicted twice:**
  - It claims code-grade found "no FAIL or grade-2 lines", but two readers measured exit 1.
  - It names typecheck as "tsc not installed", but QA reports a pass after `bun install --frozen-lockfile`.
- Security-reviewer reports that pin..HEAD touches plan.yaml as well as feature.json. That contradicts the dispatch, but no production path is affected.

## Open questions (non-blocking)

- **OQ-1 (harness defect, qa Q-01):** bash `cp` let qa write `notes/qa-c1-*.log`, which is outside its grant, and bash-write-guard then refused `mv`/`rm`. Main decides whether to keep or delete the logs. The guard gap is for the harness owner.
- **OQ-2 (qa Q-02):** the build receipt's typecheck and code-grade claims are false. Should the pin procedure install node_modules by default?
- **OQ-3:** if must-fix 1 cannot be made unambiguous within `nature:unrated=<reason>:title` without changing the signed SC wording, the operator chooses the grammar. Options are to document "no colon in the reason" or to use a different delimiter.

Readers: `notes/review-harness-{qa,code-reviewer,security-reviewer,ui-reviewer}-c1.md`, `notes/research-FEAT-2682-backlog-exposure-goalcheck-validate-c1.md`.

```yaml
VERDICT: FAIL
DIGEST:
  headline: 'FEAT-2682 @446a5e2f: refusal gate correct and red-first 37/37, goal-check
    passes both perspectives, but cmd_backlog fails the production code-grade bar
    (high) and two cheap T-01 parse defects remain (colon in unrated reason misfiles;
    colon-less `bug` exits 2 vs SC-04''s 1)'
  team: validate
  steps_run: 5
  cycles_used: 0
  members:
  - step: qa
    persona: harness-qa
    verdict: PASS
    headline: unit+integration receipts green at pin; red-first 37/37 for SC-01..04;
      4 advisory coverage gaps
    files_touched:
    - .harness/harness/features/FEAT-2682-backlog-exposure/runs/2026-11-28-02-validate-validator/qa/manifest-unit.json
    - .harness/harness/features/FEAT-2682-backlog-exposure/runs/2026-11-28-02-validate-validator/qa/manifest-integration.json
    - .harness/harness/features/FEAT-2682-backlog-exposure/notes/qa-c1-runner-unit.log
    - .harness/harness/features/FEAT-2682-backlog-exposure/notes/qa-c1-runner-integration.log
    - .harness/harness/features/FEAT-2682-backlog-exposure/notes/qa-c1-t01-verify.log
    - .harness/harness/features/FEAT-2682-backlog-exposure/notes/qa-c1-probes.log
    - .harness/harness/features/FEAT-2682-backlog-exposure/observations/harness-qa.md
  - step: code
    persona: harness-code-reviewer
    verdict: FAIL
    headline: cmd_backlog code-grade 3 < bar 4; unrated reason with colon misfiles
      silently; colon-less known nature exits 2
    files_touched: []
  - step: security
    persona: harness-security-reviewer
    verdict: FAIL
    headline: option-operand concealment of an item (med) and repr echo (low); gh
      argv not shell-interpolated
    files_touched: []
  - step: ui
    persona: harness-ui-reviewer
    verdict: PASS
    headline: 'self-scoped out by measured census: 15 changed paths, none rendered
      UI'
    files_touched: []
  - step: goalcheck
    persona: harness-pm
    verdict: PASS
    headline: operator and code maintainer perspectives pass; SC-01..06 met; DEC-138/260/174
      keep and D-01 hold
    files_touched: []
  must_fix:
  - 'T-01 (fix first): an unrated reason containing '':'' silently misfiles (`bug:unrated=see:
    link:title` files title `link:title`, reason `see`, key `bug:link:title`). Acceptance:
    a committed case with a colon-bearing reason either refuses before any gh call
    (exit 2, no gh call, no receipt) or files the intended title; briefing.md and
    harness-ship.md state the rule; that case goes red when the fix is removed. If
    no unambiguous encoding fits the signed item form, take OQ-3 to the operator.'
  - 'T-01: a colon-less known nature (`bug`) exits 2 at the pin; SC-04''s letter is
    ''a colon-less item still exits 1''. Acceptance: a case `bug` exits 1 with no
    gh call, CASE J (`bug:a defect`) still exits 2, and the new case goes red when
    its check is removed.'
  - 'T-01 (fix last): cmd_backlog (gh-sync.py:2269) is code-grade 3 against bar 4
    (cyclomatic 6, cognitive 6, ABC 20.6); `code-grade.py --base eb7f253b --head 446a5e2f`
    exits 1. Acceptance: code-grade over merge-base..new tip exits 0 for gh-sync.py,
    and T-01 verify still exits 0 with red-first 37/37 plus the new cases.'
  files_touched:
  - .harness/harness/features/FEAT-2682-backlog-exposure/runs/2026-11-28-02-validate-validator/qa/manifest-unit.json
  - .harness/harness/features/FEAT-2682-backlog-exposure/runs/2026-11-28-02-validate-validator/qa/manifest-integration.json
  - .harness/harness/features/FEAT-2682-backlog-exposure/notes/qa-c1-runner-unit.log
  - .harness/harness/features/FEAT-2682-backlog-exposure/notes/qa-c1-runner-integration.log
  - .harness/harness/features/FEAT-2682-backlog-exposure/notes/qa-c1-t01-verify.log
  - .harness/harness/features/FEAT-2682-backlog-exposure/notes/qa-c1-probes.log
  - .harness/harness/features/FEAT-2682-backlog-exposure/observations/harness-qa.md
  branch: none
  open_questions:
  - id: OQ-1
    question: 'Harness defect (qa Q-01): a bash `cp` with literal targets let harness-qa
      write notes/qa-c1-*.log, outside its notes/qa-*.md grant, and bash-write-guard
      then refused mv/rm on those files. cp is not domain-checked the way mv and rm
      are. Main: keep the four logs as evidence or delete them. Harness owner: close
      the cp gap.'
    blocking: false
  - id: OQ-2
    question: The build receipt is contradicted twice. It says code-grade found no
      FAIL or grade-2 lines, but two readers measured exit 1. It calls the typecheck
      failure an environment limit, but QA's managed pin passes it after `bun install
      --frozen-lockfile`. Should the receipt be corrected forward, and should the
      pin procedure install node_modules by default?
    blocking: false
  - id: OQ-3
    question: 'Only if must-fix 1 cannot be made unambiguous within the signed item
      form `nature:unrated=<reason>:title`: should the operator rule ''no colon in
      the reason'', documented and refused where detectable, or a different delimiter,
      which would change SC wording?'
    blocking: false
  escalations: []
  expertise_update: []
  adequacy_notes:
  - QA assurance is host runner receipts (unit 75 and integration 94 named tests),
    not CI.
  - Mutant (a), with the is_discounted refusal removed, turns exactly L1-L3 red. Mutant
    (b), with exposure_faults always empty, turns only K1 red, so the off-enum vs_today
    and control values are unwitnessed in this verb. That is advisory, because the
    predicate is panel_findings' and shared.
  - pm graded SC-04 met under a narrowed reading (typo-no-colon). The literal colon-less
    `bug` exits 2, so it is recorded as partial and routed as must-fix 2 (G-10).
  - Security-reviewer reports that pin..HEAD touches plan.yaml as well as feature.json,
    which contradicts the dispatch. No production path is affected.
  - The fix lane is main-session-direct under DEC-174 and the plan lanes, because
    gh-sync.py is a gate script. All three must-fix items are inside T-01's files,
    plus the recorded harness-ship.md amendment.
  - Every finding binds to T-01.
  sc_status:
  - id: SC-01
    verdict: met
    method: automated
    evidence: CASE J and K1-K6 at test-gh-backlog-issue-types.py:433-440, red at eb7f253b
      (21/21), green at the pin (qa)
  - id: SC-02
    verdict: met
    method: automated
    evidence: L1-L3 red at base (12/12), killed by the is_discounted-removal mutant;
      N1 files the adversary item; probe (d) found no admitting flag (qa)
  - id: SC-03
    verdict: met
    method: automated
    evidence: M1-M3 red at base, typed and labels-only paths. A colon-bearing unrated
      reason is mis-stated, tracked as must-fix 1
  - id: SC-04
    verdict: partial
    method: automated
    evidence: M4, N2 and the moved cases are green and test-issue-types is unchanged
      at 60/60, but the colon-less known nature `bug` exits 2, not 1 (code-reviewer,
      fake gh at the pin)
  - id: SC-05
    verdict: met
    method: inspection
    evidence: git show 446a5e2f:gh-sync.py has `import panel_findings` and calls exposure_faults,
      is_discounted and EXPOSURE_UNRATED, with no value literals (pm, code-reviewer)
  - id: SC-06
    verdict: met
    method: inspection
    evidence: At 446a5e2f, the briefing.md proposed-backlog paragraph has an exposure
      per row and 'struck by DEC-260', never passed; the harness.md shipped row states
      nature:<exposure>:title (pm)
  - id: DEC-138
    verdict: met
    method: inspection
    evidence: 'keep: labels, no milestone and the briefing-only route are unchanged
      (pm, DECISIONS.md:3213)'
  - id: DEC-260
    verdict: met
    method: inspection
    evidence: 'keep: the predicate and values are imported, never copied (pm, DECISIONS.md:8840)'
  - id: DEC-174
    verdict: met
    method: inspection
    evidence: 'keep: T-01 was executed main-session-direct (pm, DECISIONS.md:4550)'
  - id: D-01
    verdict: met
    method: inspection
    evidence: receipt key nature:title, witnessed by M4 and N2 (pm)
  needs_approval: false
  severity_max: high
  matrix_ok: true
  coverage_gaps:
  - SC-02's 'no argument or flag admits a discounted item' has only probe (d) and
    no committed test
  - exposure_faults is pinned by K1 (off-enum trigger) alone; no case has an off-enum
    vs_today or control value
  - K6, mixed batch, uses only a missing-exposure item after a valid one
  - The Q-02 ruling (refuse with github.sync off) has no committed test; the probe
    shows exit 2 at the pin and exit 0 SKIP at base
  findings:
  - exposure:
      trigger: routine
      vs_today: regression
      control: harness
    kind: substance
    scope: none
    severity: high
    reader: code-reviewer, security-reviewer
    summary: 'T-01: cmd_backlog fails the production code-grade bar: grade 3 < 4 at
      gh-sync.py:2269 (cyclomatic 6, cognitive 6, ABC 20.6)'
    why: Two readers independently measured `code-grade.py --base eb7f253b --head
      446a5e2f` exiting 1. The bar is a mechanical gate, and the build receipt's 'no
      FAIL' claim does not hold at the pin.
  - exposure:
      trigger: plausible
      vs_today: regression
      control: user
    kind: substance
    scope: none
    severity: med
    reader: code-reviewer, pm
    summary: 'T-01: an unrated reason containing '':'' is silently re-split into a
      wrong reason, title and receipt key'
    why: 'Lead reconciliation: code-reviewer said high, pm said low; this records
      med. The trigger is plausible and the failure is a new silent path, so it is
      real and must be fixed. The outcome is a visible, editable issue, and it cannot
      smuggle a discounted or malformed rating, so it is not high.'
  - exposure:
      trigger: plausible
      vs_today: regression
      control: user
    kind: substance
    scope: none
    severity: med
    reader: code-reviewer
    summary: 'T-01: colon-less known nature `bug` exits 2 at the pin, but SC-04 says
      a colon-less item still exits 1'
    why: This is a mismatch with the letter of SC-04. The existing test covers only
      an unknown nature. The fix is cheap and inside T-01's files (G-10).
  - exposure:
      trigger: plausible
      vs_today: no_worse
      control: adversary
    kind: substance
    scope: none
    severity: med
    reader: security-reviewer
    summary: 'T-01: value-taking options are stripped before validation, so an item
      placed as an option operand escapes the whole-batch refusal'
    why: The lead keeps this advisory, outside must-fix, at the reader's med severity.
      The hidden item is consumed as an option value and never filed, so no malformed
      or discounted item reaches GitHub (QA probe d). The argv controller is the operator,
      and the option parsing predates this diff. Recommend backlog.
  - exposure:
      trigger: plausible
      vs_today: regression
      control: user
    kind: substance
    scope: none
    severity: low
    reader: security-reviewer
    summary: 'T-01: a refused item is echoed to stdout as a repr, including a free-form
      reason'
    why: Advisory only. No credentials are read and nothing is sent to GitHub, and
      terminal control characters are escaped.
  - exposure:
      trigger: routine
      vs_today: regression
      control: harness
    kind: substance
    scope: none
    severity: med
    reader: code-reviewer
    summary: 'T-01: case_m in test-gh-backlog-issue-types.py:371 is grade 2 (cyclomatic
      5, cognitive 4, ABC 27.2)'
    why: 'Advisory: the reviewer states that grade 2 does not block on its own. It
      can be split during the fix if cheap.'
  - exposure:
      trigger: plausible
      vs_today: no_worse
      control: harness
    kind: form
    scope: none
    severity: low
    reader: qa
    summary: 'T-01: four coverage gaps: flag non-admission, off-enum vs_today/control,
      the mixed-batch variant, and Q-02 untested'
    why: Each holds today by probe only. Not gating.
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
artifact: /Users/molchairuangutai/GitHub/harness/.claude/worktrees/harness/FEAT-2682-backlog-exposure/.harness/harness/features/FEAT-2682-backlog-exposure/runs/2026-11-28-02-validate-validator/digest.md
```
