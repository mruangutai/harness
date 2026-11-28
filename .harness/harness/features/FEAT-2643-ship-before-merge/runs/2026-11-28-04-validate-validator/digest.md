# Validate c1 — FEAT-2643-ship-before-merge @ 116a9c2fc814d56a5319babf2b9496481d4e4ad7

**FAIL.** The integration suite is red at the pin. The merge 207392e5 kept main's new `_one_saying`
uses in `test-check-state-feat59.py` after T-01 deleted the helper, so SC-16 is unmet. Two
security regressions in T-02 are high and adversary-controlled: the sweep's ship-review note can
be a symlink to a local file, and pre-signature discard does not bind the target to the feature
being abandoned. Three automated SCs lack a discriminating witness (SC-03, SC-25, SC-07), and
the operator-accepted GC-2 amendment is absent at the pin. The decision record (DEC-262 and the six
amended entries) landed as disposed. `severity_max: high`. Fix owner: the main session (every task
is main-session-direct, DEC-174).

Reviewed range: `origin/main...116a9c2f` (code-reviewer: `99e623b7..116a9c2f`). Fail-first base:
0b5aa6e4 (qa trees A=0b5aa6e4 and B=99e623b7).

## Readers

| step | persona | verdict | artifact |
|---|---|---|---|
| qa | harness-qa | FAIL | notes/review-harness-qa-c1.md; receipts runs/2026-11-28-04-validate-validator/qa/manifest-{unit,integration}.json |
| code | harness-code-reviewer | FAIL (code_grade grade_2) | notes/review-harness-code-reviewer-c1.md |
| security | harness-security-reviewer | FAIL | notes/review-harness-security-reviewer-c1.md |
| ui | harness-ui-reviewer | PASS (scoped in on CLI refusal text; no findings) | notes/review-harness-ui-reviewer-c1.md |
| goalcheck | harness-pm | FAIL (operator partial; code maintainer and orchestrator met) | notes/research-FEAT-2643-ship-before-merge-goalcheck-validate-c1.md |

## Must-fix, in fix order

Fix 1 first, because every later re-verification needs a green integration suite. Fixes 2–3 change
`shipped.py`, so they come before the tests that witness it.

1. **T-01 / SC-16 — high, substance (qa).** `tests/integration/test-check-state-feat59.py:452`
   raises NameError `_one_saying`. Both merge parents are green and the merge is red. Either restore
   the helper or rewrite main's four uses in `case_inv40_signed_text`. Exposure: routine, regression, harness.
2. **T-02 / SC-04 — high, substance (security).** `post-merge-sweep.py:194-208` selects
   `notes/ship-review-*.md` by name, and `gh-sync.py:223-243 post_body_path` checks it with
   `os.path.isfile`, which follows symlinks. A landed symlink therefore posts the target's readable
   bytes to the parent issue. I verified this at source. Remedy: accept only a regular, non-symlink
   file, and add a test with a symlinked note. Exposure: plausible, regression, adversary. The
   adversary exception applies at this credential-bearing boundary, and the post cannot be undone.
3. **T-02 / SC-23, D-06 — high, substance (security).** `gh-sync.py _discard_target` takes the
   discard id from `basename(top)` and the branch from `feature.json`. Nothing ties either value to
   the feature being abandoned. I verified this at source, and the gates in
   `feature-worktree.py:_gate_discard` check only that the target is the caller's checkout on the
   recorded branch. Remedy: refuse before any GitHub write unless the worktree id equals the
   feature id, and add a mismatched-record case. I re-rate the trigger to contrived: a foreign
   unsigned record must sit in another feature's worktree and name its branch. The severity stays
   high because the finding is a regression and the deletion of a branch with `-D` is irreversible.
4. **T-02 / SC-03 — med, substance (qa).** The no-file-write assertion
   (`test-gh-sync-ship.py:59`) passes at base, because the fixture is already at done and the stub
   returns no merged PR. The SC requires fail-first. Use a stub that returns a merged PR so that
   base `_record_pr` writes. Exposure: routine, regression, harness.
5. **T-02 / SC-25 — med, substance (qa).** The in-worktree refusal case
   (`test-post-merge-sweep.py:1425`) never asserts its cause. In qa's mutant M1 the guard at
   `gh-sync.py:1861` is deleted and the suite still passes 94/94. Assert "lies inside the worktree".
6. **T-01 / SC-07 — med, substance (qa).** The INV-32 PR-window leg is folded into one
   `all(checks)` (`test-check-state-records.py:126-134`). The SC requires its own case. The
   landed-done leg was also weakened to `"FEAT-INV32" not in done`, which contradicts its own
   anti-vacuity docstring. Restore both.
7. **T-03 / GC-2 — med, substance (pm).** The operator accepted GC-2 as a T-03 in-build amendment
   (`notes/answers-2026-11-28-plan-escalate.md:34`), and it is not at the pin. The intake-abandon text
   in `.claude/skills/harness/SKILL.md` never records `feature.json` `branch`, so
   intake abandon `--yes` refuses with "feature.json records no branch". Exposure: plausible,
   regression, harness.
8. **T-03 and T-01 — form, same cycle (code and pm, deduplicated).**
   - The backlog example at `harness-ship.md:60` lacks the required `nature:title` item.
   - DEC-262's Chose labels D-02 and D-05 (and D-03) differ from plan.yaml's D-NN numbering. The
     code reviewer and pm ADV-1 both raised this.
   - `DECISIONS.md:3155`: DEC-138 still says the mirror "has no text of its own".
   - Step 3 of `harness-ship.md` cites plan-local "(D-04)".
   - `check_state/table.py:236`: the INV-28 catalogue still says ship records the PR (T-01, low).

## Advisory: assessed, not gating

- **Code H1, `shipped.py` treats a git error on a ref probe as an absent ref: high → med.** The
  code reviewer rated it high with exposure plausible, regression, chance. My triage lowers it.
  The trigger is contrived: `rev-parse --verify` must time out or error on `origin/<default>`
  while the local default branch alone reads `done`. The result is not worse than base, which
  skipped every locally `done` feature, and no adversary controls it. Recommend fixing it in the
  same edit as fix 2's neighbour `shipped.py` work.
- **Security med, a plan symlinked to a landed `done` plan inherits shipped
  (`shipped.py:174-184`, `realpath`).** Exposure: no_worse, adversary. Use the lexical path.
  Bundle it with the H1 fix.
- **Code med, CRLF plan.yaml reads `done` on disk but "" from the git blob.** This fails closed,
  because the feature counts as not shipped. It sits in the same file and needs one normalisation.
- **Code med, an expired `gh` token makes abandon `--yes` on the wrong branch exit 0 with SKIP
  before the branch check.** No mutation occurs, so it fails safe. Moving the check ahead of the
  auth probe would mirror SC-03's ordering.
- **Code med → low, discard's unscoped `git worktree prune`.** The trigger is contrived (an
  unrelated worktree directory is temporarily missing). The consequence is no worse than the
  existing `_remove_worktree` prune, and `git worktree repair` reverses it.
- **qa test gaps.** The SC-26/SC-27 orchestrator `status: rejected` legs are not shown accepted at
  base with their own fixture, although they do discriminate against enum mutant M2. The SC-01
  "feature.json when changed" clause is never exercised. SC-29(d) is not checked on one line, and
  SC-04 asserts the `--body-file` argv but not the posted comment.

## Adequacy

- **QA receipts.** The unit kind has 76 named tests and runner exit 0. The integration kind has 94
  and runner exit 1. These are host-interpreter receipts, not CI. `matrix_ok` is true: both
  required kinds are satisfied.
- **Fail-first.** Every automated SC has red-at-base evidence except the SC-03 no-write clause. The
  SC-25 in-worktree clause and the SC-07 INV-32 leg are green-at-pin but not discriminating.
- **Code reviewer.** Every inspection SC (06, 08, 09, 11, 12, 13, 14, 23, 24, 28) passed stage one
  except the SC-12 and SC-13 form items above.
- **Goal-check.** It found nothing for the orchestrator perspective. The code maintainer perspective
  is met. The operator perspective is partial on GC-2, and SC-17 (uat) waits for ship. GC-1 is
  closed for gating; five PF dispositions still read open (record hygiene).

## Open questions

- **OQ-UI-01 (non-blocking; operator, signed T-02 wording).** Abandon's refusal advises "Commit
  or move what must be kept". A commit on the feature branch clears the dirty check, and the
  following `--yes` then deletes that branch with `-D`, so following the advice loses the work.
  Recommend the wording "save it outside the worktree or on another branch". The change is
  inside `gh-sync.py`, which T-02 owns.
- **handoff-validate.md was not written.** Validate ends at a clean panel (build-phase step 7), and
  this panel is FAIL. Writing the note now would also satisfy finalize's SC-02(a) refusal on an
  unvalidated feature. It belongs to the clean re-validation.
- **GC-1 residual.** PF-6048, PF-fcf4, PF-7075, PF-74e3 and PF-8b55 still read open. The main
  session should mark them resolved when it records the panel.

```yaml
VERDICT: FAIL
DIGEST:
  headline: 'FEAT-2643 @116a9c2f is not ship-ready. The integration suite is red:
    a merge-introduced NameError in test-check-state-feat59.py leaves SC-16 unmet.
    Two high, adversary-controlled T-02 regressions: a symlinked ship-review note
    can post a local file, and pre-signature discard does not bind its target to the
    feature. SC-03, SC-25 and SC-07 have non-discriminating witnesses, and the GC-2
    amendment is unlanded. The decision record landed as disposed.'
  team: validate
  steps_run: 5
  cycles_used: 0
  members:
  - step: qa
    persona: harness-qa
    verdict: FAIL
    headline: 'Unit exit 0 (76 tests). Integration exit 1 (94): NameError _one_saying
      at test-check-state-feat59.py:452 from merge 207392e5. SC-03 no-write green
      at base; SC-25 survives mutant M1.'
    files_touched: []
  - step: code
    persona: harness-code-reviewer
    verdict: FAIL
    headline: shipped.py treats a ref-probe git error as an absent ref, so it can
      classify as shipped (lead triage lowers this to med). Plus CRLF, auth-masking,
      prune-scope and T-03 form items. code_grade grade_2.
    files_touched: []
  - step: security
    persona: harness-security-reviewer
    verdict: FAIL
    headline: The sweep can publish a local file through a symlinked ship-review note.
      Pre-signature abandon does not bind the discard target to the feature. A symlinked
      plan can inherit shipped status (med, no_worse).
    files_touched: []
  - step: ui
    persona: harness-ui-reviewer
    verdict: PASS
    headline: CLI refusals name cause before remedy for SC-02/21/29. No visual surface
      beyond a deleted audit HTML. One remedy-wording question (OQ-UI-01).
    files_touched: []
  - step: goalcheck
    persona: harness-pm
    verdict: FAIL
    headline: 'Operator partial: the GC-2 intake-branch amendment is not at the pin.
      Code maintainer and orchestrator met. All 7 decision dispositions met. SC-17
      pending until ship.'
    files_touched: []
  must_fix:
  - '1. T-01 / SC-16 (high, substance, qa): fix the NameError ''_one_saying'' at tests/integration/test-check-state-feat59.py:452,
    introduced by merge 207392e5 after T-01 deleted the helper. Restore the helper
    or rewrite main''s four uses in case_inv40_signed_text, then run run-unit-tests.py
    --kind integration green. Do this first: every later re-verification needs it.'
  - '2. T-02 / SC-04 (high, substance, security): post-merge-sweep.py _ship_review_note
    plus gh-sync.py post_body_path (os.path.isfile follows symlinks) can post a symlink
    target''s bytes to GitHub. Accept only a regular, non-symlink ship-review file,
    and add a symlinked-note refusal test.'
  - '3. T-02 / SC-23, D-06 (high, substance, security): gh-sync.py _discard_target
    takes the discard id from basename(toplevel) and the branch from feature.json,
    unbound to the feature being abandoned. Refuse before any GitHub write unless
    the worktree id equals the feature id, and add a mismatched-record case.'
  - '4. T-02 / SC-03 (med, substance, qa): the no-file-write assertion at test-gh-sync-ship.py:59
    passes at base 0b5aa6e4. Make it discriminating, for example with a stub returning
    a merged PR so base _record_pr writes feature.json.'
  - '5. T-02 / SC-25 (med, substance, qa): the in-worktree refusal case at test-post-merge-sweep.py:1425
    must assert its cause (''lies inside the worktree''). Mutant M1, which deletes
    the guard at gh-sync.py:1861, stays green.'
  - '6. T-01 / SC-07 (med, substance, qa): split the INV-32 PR-window leg out of all(checks)
    at test-check-state-records.py:126-134 into its own case, and restore the weakened
    landed-done leg to match its anti-vacuity docstring.'
  - '7. T-03 / GC-2 (med, substance, pm): land the operator-accepted amendment (answers-2026-11-28-plan-escalate.md:34).
    The intake-abandon text in .claude/skills/harness/SKILL.md must record feature.json
    branch before the station-only plan.yaml and abandon.'
  - '8. T-03 and T-01 (form, fix in the same run): add the required nature:title item
    to the backlog example at harness-ship.md:60. Align DEC-262''s Chose D-labels
    with plan.yaml D-NN (code-reviewer and pm ADV-1). Fix DECISIONS.md:3155, where
    DEC-138 says ''has no text of its own''. Fix the plan-local ''(D-04)'' cite in
    harness-ship.md step 3. Fix check_state/table.py:236, where the INV-28 text still
    says ship records the PR.'
  branch: none
  escalations: []
  adequacy_notes:
  - 'QA receipts: runs/2026-11-28-04-validate-validator/qa/manifest-unit.json (runner
    exit 0) and manifest-integration.json (runner exit 1). Both are host-interpreter
    receipts, not CI.'
  - 'Fail-first: every automated SC has red-at-base evidence (trees 0b5aa6e4 and 99e623b7)
    except the SC-03 no-write clause. SC-25''s in-worktree clause and SC-07''s INV-32
    leg are green at the pin but not discriminating. Those are must_fix 4-6.'
  - 'Lead triage lowered one finding. Code-reviewer rated shipped.py''s ref-probe-error-as-absent
    high, with exposure plausible/regression/chance. I re-rate it to med with exposure
    contrived/no_worse/chance: it needs a git error on origin/<default> while local
    default alone reads done, and base already skipped every locally-done feature.
    It is advisory, best bundled with T-01 shipped.py work alongside the CRLF and
    symlinked-plan advisories.'
  - 'Lead triage lowered a second finding. Code-reviewer''s unscoped ''git worktree
    prune'' in discard drops from med to low: the trigger is contrived, it is no worse
    than the existing _remove_worktree prune, and git worktree repair reverses it.'
  - Security finding 3 (discard binding) stays high. I re-rated its trigger from plausible
    to contrived, but it is a regression and branch -D is irreversible, so the practicality
    rule cannot lower it. I verified findings 2 and 3 at source in the worktree.
  - 'Digest erratum: the must-fix preamble in runs/2026-11-28-04-validate-validator/digest.md
    says ''Fixes 2-3 change shipped.py''. Correct: fixes 2-3 change the gh-sync.py
    and post-merge-sweep paths that fixes 4-5''s tests witness. The same file''s H1
    advisory pointer ''fix 2''s neighbour shipped.py work'' means T-01''s shipped.py
    work. check-domain refused an in-place rewrite. This digest object is the corrected
    record.'
  - Each finding's owning plan task is the T-NN prefix of its summary; the schema
    allows scope only as none for non-proportionality findings.
  - 'Fix owner: every task is main-session-direct under DEC-174, so the main session
    hosts each fix, not a dev persona.'
  - handoff-validate.md was deliberately NOT written. Validate ends at a clean panel
    (build-phase.md step 7), and writing it now would also satisfy finalize's SC-02(a)
    refusal on an unvalidated feature.
  - 'Decision dispositions: pm grades DEC-262, DEC-252, DEC-200, DEC-203, DEC-230,
    DEC-238 and DEC-138 all met at the pin. Inspection SCs 06/08/09/11/14/23/24/28
    passed code-reviewer stage one; SC-12 and SC-13 carry only the form items in must_fix
    8.'
  sc_status:
  - id: operator
    verdict: partial
    method: inspection
    evidence: 'pm goalcheck-validate-c1: GC-2 intake-branch amendment absent at the
      pin. SC-17 (uat) pending until ship.'
  - id: code maintainer
    verdict: met
    method: inspection
    evidence: 'pm goalcheck-validate-c1: SC-05/06/09/11/13/14/24. SC-16 is separately
      not_met per qa.'
  - id: orchestrator
    verdict: met
    method: inspection
    evidence: 'pm goalcheck-validate-c1: SC-02/12/21/23.'
  - id: SC-16
    verdict: not_met
    method: automated
    evidence: runs/2026-11-28-04-validate-validator/qa/manifest-integration.json runner_exit
      1; NameError _one_saying at test-check-state-feat59.py:452.
  - id: SC-15
    verdict: met
    method: automated
    evidence: runs/2026-11-28-04-validate-validator/qa/manifest-unit.json runner_exit
      0.
  - id: SC-03
    verdict: partial
    method: automated
    evidence: The no-write assertion passes at base, so fail-first is not shown (qa).
  - id: SC-25
    verdict: partial
    method: automated
    evidence: The in-worktree refusal survives mutant M1 (qa).
  - id: SC-07
    verdict: partial
    method: automated
    evidence: The INV-32 leg is folded into all(checks), and the landed-done leg is
      weakened (qa).
  - id: SC-17
    verdict: pending
    method: uat
    evidence: Exercised at the first real ship by design.
  - id: DEC-262
    verdict: met
    method: inspection
    evidence: '116a9c2f DECISIONS.md:8900 (pm). Advisory: D-label mismatch is in must_fix
      8.'
  - id: DEC-252
    verdict: met
    method: inspection
    evidence: 116a9c2f DECISIONS.md:8295, 8322, 8325 (pm).
  - id: DEC-200
    verdict: met
    method: inspection
    evidence: 116a9c2f DECISIONS.md:6096-6098 strike record naming DEC-262 (pm).
  - id: DEC-203
    verdict: met
    method: inspection
    evidence: 116a9c2f DECISIONS.md:6382, 6390, 6507, 6514-6526 (pm).
  - id: DEC-230
    verdict: met
    method: inspection
    evidence: 116a9c2f DECISIONS.md:7727-7732 strike record naming DEC-262 (pm).
  - id: DEC-238
    verdict: met
    method: inspection
    evidence: 116a9c2f DECISIONS.md:8122 (pm).
  - id: DEC-138
    verdict: met
    method: inspection
    evidence: 116a9c2f DECISIONS.md:3153 (pm). Residual :3155 wording is in must_fix
      8.
  needs_approval: none
  severity_max: high
  matrix_ok: true
  coverage_gaps:
  - 'SC-16: integration suite exits 1 at the pin (NameError _one_saying, test-check-state-feat59.py:452).'
  - 'SC-03: the no-file-write assertion is green at base, so no discrimination is
    shown.'
  - 'SC-25: the in-worktree refusal does not assert its cause; mutant M1 survives.'
  - 'SC-07: the INV-32 PR-window leg is folded into one all(checks), and the landed-done
    leg is weakened.'
  - 'SC-26/SC-27: the orchestrator status:rejected legs are not shown accepted at
    base with their own fixture, though they discriminate against enum mutant M2 (advisory).'
  - 'SC-01: the feature.json-when-changed clause is never exercised. SC-29(d): FAILED
    and comment #51 are not checked on one line. SC-04: only the --body-file argv
    is asserted, not the posted comment (advisory).'
  findings:
  - kind: substance
    scope: none
    severity: high
    reader: qa
    summary: 'T-01: the integration suite fails at the pin: NameError _one_saying
      at test-check-state-feat59.py:452 after merge 207392e5 (SC-16).'
    why: Both parents are green and the merge is red. SC-16 is unmet, and every fix-run
      re-verification needs a green suite.
    exposure:
      trigger: routine
      vs_today: regression
      control: harness
  - kind: substance
    scope: none
    severity: high
    reader: security-reviewer
    summary: 'T-02: the post-merge sweep can publish a local file through a symlinked
      ship-review note (SC-04).'
    why: _ship_review_note selects by name, and post_body_path's os.path.isfile follows
      symlinks, so a landed symlink posts its target to GitHub. A post cannot be undone.
      Adversary at a credential boundary, so the practicality rule does not discount
      it. Lead verified at source.
    exposure:
      trigger: plausible
      vs_today: regression
      control: adversary
  - kind: substance
    scope: none
    severity: high
    reader: security-reviewer
    summary: 'T-02: pre-signature abandon does not bind the discard target to the
      feature being abandoned (SC-23, D-06).'
    why: '_discard_target uses basename(toplevel) and feature.json branch, unbound
      to the feature id, so it can close A''s tickets and branch -D B''s worktree
      and branch. Lead re-rated the trigger from plausible to contrived. It stays
      high: it is a regression and the deletion is irreversible.'
    exposure:
      trigger: contrived
      vs_today: regression
      control: adversary
  - kind: substance
    scope: none
    severity: med
    reader: qa
    summary: 'T-02: SC-03''s no-file-write assertion passes at base (test-gh-sync-ship.py:59).'
    why: The fixture is already at done and the stub returns no merged PR, so base
      ship's writes are byte no-ops. The SC's fail-first clause is unmet.
    exposure:
      trigger: routine
      vs_today: regression
      control: harness
  - kind: substance
    scope: none
    severity: med
    reader: qa
    summary: 'T-02: SC-25''s in-worktree refusal test does not assert its cause (test-post-merge-sweep.py:1425).'
    why: With mutant M1 deleting the guard at gh-sync.py:1861 the suite stays 94/94,
      because the untracked-work preflight refuses instead.
    exposure:
      trigger: plausible
      vs_today: regression
      control: harness
  - kind: substance
    scope: none
    severity: med
    reader: qa
    summary: 'T-01: the SC-07 INV-32 PR-window leg is folded into one all(checks),
      and the landed-done leg is weakened (test-check-state-records.py:126-134).'
    why: The SC requires each of the three checks to have its own case. The weakened
      leg contradicts its own anti-vacuity docstring.
    exposure:
      trigger: plausible
      vs_today: regression
      control: harness
  - kind: substance
    scope: none
    severity: med
    reader: pm
    summary: 'T-03: the GC-2 amendment the operator accepted is absent: the SKILL.md
      intake-abandon text never records feature.json branch.'
    why: A wrong ticket at intake makes abandon --yes exit 1 with 'feature.json records
      no branch', and nothing is posted.
    exposure:
      trigger: plausible
      vs_today: regression
      control: harness
  - kind: form
    scope: none
    severity: med
    reader: code-reviewer, pm
    summary: 'T-03: ship procedure and decision-record form defects. harness-ship.md:60
      backlog example lacks an item; DEC-262 D-labels differ from plan D-NN; DEC-138
      :3155 says ''no text of its own''; harness-ship.md step 3 cites plan-local (D-04).'
    why: 'Following the backlog example literally exits ''needs at least one nature:title
      item''. The mislabelled D-NN misdirects anyone tracing a signed decision. Deduplicated:
      code-reviewer finding plus pm ADV-1.'
    exposure:
      trigger: routine
      vs_today: regression
      control: user
  - kind: form
    scope: none
    severity: low
    reader: code-reviewer
    summary: 'T-01: the retired INV-28 catalogue text at check_state/table.py:236
      still says ship records the PR.'
    why: check-state --list points maintainers to a write DEC-262 removed.
    exposure:
      trigger: plausible
      vs_today: no_worse
      control: harness
  - kind: substance
    scope: none
    severity: med
    reader: code-reviewer
    summary: 'T-01: shipped.py treats a git error on a default-ref probe as an absent
      ref, which can return shipped (SC-05, D-01). Advisory.'
    why: Lead triage lowered this from the reader's high, with exposure plausible/regression/chance.
      The trigger needs a git timeout or error on origin/<default> while local default
      alone reads done, which is contrived. Base skipped every locally-done feature,
      so this is no_worse, and no adversary controls it. Bundle the fix with T-01
      shipped.py work.
    exposure:
      trigger: contrived
      vs_today: no_worse
      control: chance
  - kind: substance
    scope: none
    severity: med
    reader: code-reviewer
    summary: 'T-01: a CRLF plan.yaml reads done on disk but '''' from the git blob
      (SC-05). Advisory.'
    why: 'Fails closed: a landed feature is ineligible for ship and sweep cleanup.
      One normalisation in the same file fixes it.'
    exposure:
      trigger: plausible
      vs_today: regression
      control: user
  - kind: substance
    scope: none
    severity: med
    reader: security-reviewer
    summary: 'T-01: a plan symlinked to a landed done plan inherits shipped via realpath
      (shipped.py:174-184). Advisory.'
    why: No_worse than base, which skipped any local done. Use the lexical path; bundle
      with the T-01 shipped.py fix.
    exposure:
      trigger: plausible
      vs_today: no_worse
      control: adversary
  - kind: substance
    scope: none
    severity: med
    reader: code-reviewer
    summary: 'T-02: an expired gh token makes abandon --yes on the wrong branch exit
      0 with SKIP before the branch check (SC-21). Advisory.'
    why: Fails safe because no mutation occurs. Moving the check before the auth probe
      would mirror SC-03's ordering.
    exposure:
      trigger: plausible
      vs_today: regression
      control: chance
  - kind: substance
    scope: none
    severity: low
    reader: code-reviewer
    summary: 'T-02: discard runs an unscoped git worktree prune (feature-worktree.py:397-408).
      Advisory.'
    why: Lead triage lowered this from the reader's med, with exposure plausible/regression/harness.
      It needs an unrelated worktree directory to be temporarily missing, which is
      contrived. It is no worse than the existing _remove_worktree prune, and git
      worktree repair reverses it.
    exposure:
      trigger: contrived
      vs_today: no_worse
      control: harness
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
  open_questions:
  - id: OQ-UI-01
    question: 'Signed T-02 remedy wording: abandon''s refusal advises ''Commit or
      move what must be kept'', but a commit on the feature branch is then deleted
      by branch -D on the next --yes, so following the advice loses work. May the
      main session reword it to ''save it outside the worktree or on another branch''
      in gh-sync.py (T-02''s file)? Lead recommends yes.'
    blocking: false
  - id: GC-1-residual
    question: PF-6048, PF-fcf4, PF-7075, PF-74e3 and PF-8b55 still read disposition
      open although each premise has dissolved at the pin. Should the main session
      mark them resolved when it records this panel?
    blocking: false
  - id: HANDOFF-VALIDATE
    question: The dispatch asked for notes/handoff-validate.md. The lead did not write
      it, because validate ends at a clean panel (build-phase step 7) and this panel
      is FAIL. Writing it would also unlock finalize's SC-02(a) refusal on an unvalidated
      feature. The note belongs to the clean re-validation after the fix run. Confirm.
    blocking: false
  files_touched: []
  expertise_update: []
artifact: /Users/molchairuangutai/GitHub/harness/.claude/worktrees/harness/FEAT-2643-ship-before-merge/.harness/harness/features/FEAT-2643-ship-before-merge/runs/2026-11-28-04-validate-validator/digest.md
```
