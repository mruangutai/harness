# Fix c1 — FEAT-2643-ship-before-merge @ 9915590efab322fe236797b08137863224be4596

**FAIL. Six of the eight validate-c1 must-fix items are closed; the two high T-02 security items are
still open.** Both fixes block the literal case that c1 named, but each still trusts a resolved
path:

- **Item 2.** `_ship_review_note` rejects a symlinked leaf but follows a symlinked `notes/`
  ancestor.
- **Item 3.** `_discard_target` compares ids after `realpath`, so an aliased feature directory can
  stand in for the requested feature.

Suites are green: unit 76 and integration 94, runner receipts at the pin. `severity_max: high`.
head_sha = review_sha = 9915590e, because the fixes landed main-session-direct (DEC-174) before
this run.

## Per must-fix item

| # | Item | Verdict | Evidence |
|---|---|---|---|
| 1 | T-01 / SC-16 `_one_saying` | resolved | qa: integration green at 9915590e and red at 116a9c2f (c1 receipt); code: `test-check-state-feat59.py:129-130` |
| 2 | T-02 / SC-04 symlinked note | **open** | code and security; lead verified at source. `post-merge-sweep.py:194-205` checks `islink` on the leaf only, while `isdir` and `listdir` follow a linked `notes/`. `gh-sync.py:223-243,2277-2291` then hands the pathname to `gh`, which reopens it. The new test (`test-post-merge-sweep.py:1329`) proves leaf selection only |
| 3 | T-02 / SC-23, D-06 discard binding | **open** (partly closed) | Closed: the literal foreign-worktree mismatch now refuses before any write (qa fail-first `_sc29_foreign_worktree`). Open (security): `gh-sync.py:1902` takes the id from `realpath(feat_dir)`, so a requested feature whose directory resolves into another feature's worktree passes as that feature. The branch comes from the same resolved record. Lead verified the `realpath` at source |
| 4 | T-02 / SC-03 no-write | resolved | qa: red with 0b5aa6e4 gh-sync (pr null→99), green at the pin |
| 5 | T-02 / SC-25 cause | resolved | qa: mutant M1 now reddens the case, and the c1 test stays green under M1 as a control |
| 6 | T-01 / SC-07 INV-32 | resolved | qa: mutant M6a reddens `case_2095_pr_window_is_checked`; M6b reddens the shipped leg. code: no predicate collapsed |
| 7 | T-03 / GC-2 | resolved | pm and code: `SKILL.md:53-62` records the branch first |
| 8 | form items | resolved, with residuals | 8a, 8b, 8c and 8e resolved (code, and pm for the D-labels). 8d: DEC-138 is now scoped by "Beyond that fixed line", so the contradiction is gone. The letter of the request asked to remove a phrase that the text still keeps (code: open, wording only). See form item F-1 |

## Disagreement resolved

The **code reviewer marked item 3 resolved** and the **security reviewer marked it open**. I side
with security. The code reviewer tested the literal mismatch, and that case is closed. Security
probed alias substitution, which the code reviewer did not test. Line 1902 does call `realpath`
before it takes `parts[-1]`, so the requested identity is lost (P-06: the defect sits in the
union of the two scopes). Severity stays high, matching my c1 ruling on the same finding: the
trigger is contrived, but the finding is a regression, it is adversary-controlled, and `branch -D`
cannot be undone. The practicality rule cannot lower it.

**Item 2 triage.** Both readers rate the exposure plausible, regression, adversary. My own note:
`listdir` plus the name filter means a leak needs a regular `ship-review-*.md` in the link's
target, which in practice is another checkout's ship review. That narrows the trigger but does
not lower it, because the finding is adversary-controlled and a regression, and a GitHub post
cannot be undone. Severity stays high.

## Must-fix, in fix order (one edit to T-02's two files, then T-03 form)

1. **Item 2.** Publish only verified regular note bytes. Reject a linked `notes/` directory or
   feature directory (lexical, `lstat` on each component, or a check that `realpath` stays under
   the feature dir). Pass the verified bytes to `gh` without reopening the selected pathname. Add
   a test for a linked `notes/` directory that observes what is actually posted.
2. **Item 3.** Bind discard to the requested feature identity. Derive the id lexically, or refuse
   when `realpath(feat_dir)` differs from the lexical path. Bind the branch to that id as well,
   since create uses `feat/<id>`. Add an aliased-feature-directory case. In the same edit, the UI
   low advisory: suppress the dry-run "retry with --yes" footer once a refusal was printed
   (`gh-sync.py:1844-1854`).
3. **F-1 (form, low, T-03; code and pm OQ-2, deduplicated).** DEC-262 D-06's intake summary
   (`DECISIONS.md:8933-8935`) still describes plan-first, so it needs the branch record that
   `SKILL.md` now puts first. The DEC-138 phrase may be dropped while that file is open
   (optional; non-gating).

## Advisory (not gating)

- **Security med (no_worse, adversary).** `shipped.py:174-184` symlinked-plan inheritance is
  unchanged from c1.
- **The other c1 code advisories are untouched and none regressed:** the ref-probe error read as
  absent, the CRLF blob, the auth SKIP that runs before the branch check, and the unscoped prune.
- **UI low.** The dry-run footer is misleading after a mismatch refusal. It is bundled into
  must-fix 2 above.

## Adequacy

- **QA receipts.** `runs/2026-11-28-05-fix-validator/qa/manifest-{unit,integration}.json` record
  tested_commit 9915590e. These are host-interpreter receipts, not CI.
- **Fail-first.** Every changed test has red-before evidence. Item 3's test discriminates the
  literal case only, and the alias case has no witness.
- **Code-risk grading (DEC-209) passes.** `_loud_pair` moved from grade 2 to 3 and
  `fleet_unproven_command_cases` from 2 to 3. `code-grade.py` exits 0 against both the merge-base
  and 116a9c2f.
- **Goal-check (pm, added to this fix run as the lens that raised items 7 and 8).** The operator,
  code maintainer and orchestrator perspectives are all met, and every decision disposition is
  met. SC-17 (uat) stays pending until ship.
- **handoff-validate.md was NOT written.** The panel is not clean. It is also not mine to write:
  my write grant is this run dir.

## Open questions (non-blocking)

- **Q-1 (harness defect).** The registered run id `2026-11-28-05-fix-validator` does not match
  `validate-digest.py` `_FIX_RUN` (`fix-c<N>-validator`, build-phase step 6). QA's receipts held
  under the validate rule only because review_sha already equals the fixed tip. A true fix run
  with this id and `harness_mission: fix` would raise `_Untrusted`.
- **OQ-UI-01 (carried, unchanged).** Abandon's advice "Commit or move what must be kept" is
  signed T-02 wording.
- **pm OQ-1.** PF-6048, PF-fcf4, PF-7075, PF-74e3 and PF-8b55 still read open.
- **pm OQ-3.** The GC-2 amendment has no amendment judgement in feature.json.

```yaml
VERDICT: FAIL
DIGEST:
  headline: 'FEAT-2643 fix-c1 at 9915590e (head_sha = review_sha): 6 of 8 must-fix
    items closed and unit (76) and integration (94) green, but both high T-02 security
    items are still open. The sweep follows a symlinked notes/ ancestor, and discard
    compares feature ids after realpath, so an aliased feature directory can stand
    in for the requested feature.'
  open_questions:
  - id: Q-1
    question: 'Harness defect: the registered run id 2026-11-28-05-fix-validator does
      not match validate-digest.py _FIX_RUN (fix-c<N>-validator, build-phase step
      6). QA''s receipts held only because review_sha already equals the fixed tip,
      so the validate rule applied. A true fix run with this id and harness_mission:
      fix would raise _Untrusted. Register fix runs with the fix-c<N>-validator slug.'
    blocking: false
  - id: OQ-UI-01
    question: Carried and unchanged. Abandon's signed T-02 advice 'Commit or move
      what must be kept' loses work if followed, because --yes deletes the feature
      branch with -D. Should it read 'save it outside the worktree or on another branch'?
    blocking: false
  - id: OQ-PF
    question: 'pm OQ-1: PF-6048, PF-fcf4, PF-7075, PF-74e3 and PF-8b55 still read
      disposition open at 9915590e. Their premises have dissolved; this is a label
      only. Should rulings be recorded before ship?'
    blocking: false
  - id: OQ-GC2-ledger
    question: 'pm OQ-3: the GC-2 amendment has no amendment judgement in feature.json,
      and T-03''s intent is unamended. Should it be ledgered?'
    blocking: false
  files_touched: []
  expertise_update: []
  team: fix
  steps_run: 5
  cycles_used: 0
  members:
  - step: qa
    persona: harness-qa
    verdict: PASS
    headline: Unit 76/76 and integration 94/94 green at 9915590e with runner receipts.
      Items 1 and 4-6 resolved, each with fail-first red (pre-fix code or named mutant).
      matrix_ok true.
    files_touched:
    - .harness/harness/features/FEAT-2643-ship-before-merge/runs/2026-11-28-05-fix-validator/qa/manifest-unit.json
    - .harness/harness/features/FEAT-2643-ship-before-merge/runs/2026-11-28-05-fix-validator/qa/manifest-integration.json
  - step: code
    persona: harness-code-reviewer
    verdict: FAIL
    headline: 'Item 2 open: the leaf-only symlink check does not bind the bytes gh
      posts. Items 1 and 3-8 resolved. DEC-138 wording residual is form. DEC-209 grade
      passes.'
    files_touched: []
  - step: security
    persona: harness-security-reviewer
    verdict: FAIL
    headline: 'Items 2 and 3 open: a linked notes/ ancestor redirects publication,
      and discard accepts a realpath-substituted feature identity. The c1 symlinked-plan
      med is unchanged.'
    files_touched: []
  - step: ui
    persona: harness-ui-reviewer
    verdict: PASS
    headline: 'The new abandon refusal gives cause before remedy. One low advisory:
      the dry-run footer says to retry --yes after a refusal. OQ-UI-01 unchanged.'
    files_touched: []
  - step: goalcheck
    persona: harness-pm
    verdict: PASS
    headline: GC-2 landed, and DEC-262 D-labels match plan D-01..D-06. Operator, code
      maintainer and orchestrator are met; all dispositions met. SC-17 uat pending.
    files_touched: []
  must_fix:
  - '1. T-02 / SC-04 (high, substance; code and security, verified at source by lead):
    post-merge-sweep.py:194-205 _ship_review_note checks islink on the leaf only,
    while isdir and listdir follow a symlinked notes/ (or feature) directory. gh-sync.py:223-243,2277-2291
    then hands the pathname to gh, which reopens it. Reject linked ancestors and pass
    verified regular bytes to the posting step without reopening the path. Add a linked-notes-directory
    test that observes what is posted.'
  - '2. T-02 / SC-23, D-06 (high, substance; security; lead overrules code-reviewer''s
    ''resolved''): gh-sync.py:1902 _discard_target takes the id from realpath(feat_dir),
    and the branch comes from the same resolved record, so an aliased feature directory
    discards the alias target. Derive the id lexically or refuse when realpath differs
    from the lexical path, bind the branch to feat/<id>, and add an aliased-directory
    case. In the same edit, apply the UI low advisory: suppress the dry-run ''retry
    with --yes'' footer after a printed refusal (gh-sync.py:1844-1854).'
  - '3. T-03 (form, low; code and pm OQ-2, deduplicated): update DEC-262 D-06''s intake
    summary (DECISIONS.md:8933-8935) to record feature.json branch first, matching
    SKILL.md:53-62. Optional while the file is open: drop the qualified ''has no text
    of its own'' phrase from DEC-138 (DECISIONS.md:3155).'
  branch: none
  escalations: []
  adequacy_notes:
  - 'Per must-fix item: 1 resolved, 2 open, 3 open (only the literal mismatch is closed),
    4 resolved, 5 resolved, 6 resolved, 7 resolved, 8 resolved. Under 8, the DEC-138
    contradiction is gone and only a wording residual remains, carried as form must-fix
    3.'
  - 'Contradiction resolved: code-reviewer called item 3 resolved after testing only
    the literal mismatch. Security probed realpath alias substitution, and I confirmed
    realpath at gh-sync.py:1902 before parts[-1]. Severity stays high, matching the
    c1 ruling: contrived, regression, adversary-controlled, and branch -D cannot be
    undone.'
  - 'Item 2 triage: listdir plus the ship-review-*.md name filter means a leak needs
    such a regular file in the link target. That narrows the trigger, but the finding
    is an adversary-controlled regression and a GitHub post cannot be undone, so the
    practicality rule cannot lower it below high.'
  - QA receipts runs/2026-11-28-05-fix-validator/qa/manifest-{unit,integration}.json
    record tested_commit 9915590e. They are host-interpreter receipts, not CI. Item
    3's new test discriminates only the literal case; the alias case has no witness
    yet.
  - The pm goal-check was added to this fix run, beyond teams/fix.yaml, as the lens
    that raised items 7 and 8. Outputs are namespaced *-fix-c1.md so the validate-c1
    notes are not overwritten.
  - handoff-validate.md was NOT written. The panel is not clean, and the note is outside
    the lead's write grant. It belongs at the clean re-validation seam.
  - 'c1 advisories are untouched and none regressed: shipped.py ref-probe error read
    as absent, the CRLF blob, the auth SKIP before the branch check, the unscoped
    prune, and the symlinked-plan realpath (security med, no_worse).'
  sc_status:
  - id: SC-16
    verdict: met
    method: automated
    evidence: runs/2026-11-28-05-fix-validator/qa/manifest-integration.json green
      at 9915590e; red at 116a9c2f (c1 receipt)
  - id: SC-15
    verdict: met
    method: automated
    evidence: runs/2026-11-28-05-fix-validator/qa/manifest-unit.json, 76 tests green
  - id: SC-03
    verdict: met
    method: automated
    evidence: _sc03_shipped_writes_nothing red with 0b5aa6e4 gh-sync, green at pin
      (qa)
  - id: SC-25
    verdict: met
    method: automated
    evidence: mutant M1 reddens the cause assertion (qa)
  - id: SC-07
    verdict: met
    method: automated
    evidence: mutants M6a and M6b redden the split cases (qa)
  - id: SC-04
    verdict: partial
    method: inspection
    evidence: leaf symlink refused; linked notes/ ancestor still followed (post-merge-sweep.py:194-205)
  - id: SC-23
    verdict: partial
    method: inspection
    evidence: literal mismatch refused; realpath alias substitution unrefused (gh-sync.py:1902)
  - id: operator
    verdict: met
    method: inspection
    evidence: 'pm goalcheck-fix-c1: GC-2 landed at SKILL.md:57-62'
  - id: code maintainer
    verdict: met
    method: inspection
    evidence: pm goalcheck-fix-c1
  - id: orchestrator
    verdict: met
    method: inspection
    evidence: pm goalcheck-fix-c1
  - id: DEC-262
    verdict: met
    method: inspection
    evidence: 9915590e DECISIONS.md:8902-8934 D-01..D-06 match plan.yaml (pm)
  - id: DEC-138
    verdict: met
    method: inspection
    evidence: 9915590e DECISIONS.md:3155 'Beyond that fixed line' (pm); wording residual
      is form must-fix 3
  - id: SC-17
    verdict: pending
    method: uat
    evidence: exercised at first real ship
  needs_approval: false
  severity_max: high
  matrix_ok: true
  coverage_gaps:
  - 'SC-23 alias case: no test of a feature directory that resolves via symlink into
    another feature''s worktree'
  - 'SC-04: no test that observes the bytes posted through a linked notes/ directory'
  findings:
  - exposure:
      trigger: plausible
      vs_today: regression
      control: adversary
    kind: substance
    scope: none
    severity: high
    reader: harness-code-reviewer, harness-security-reviewer
    summary: 'T-02 / SC-04: a symlinked notes/ ancestor still selects the auto-posted
      ship-review body, and gh reopens the pathname.'
    why: post-merge-sweep.py:194-205 calls islink on the leaf only; gh-sync.py:2277-2291
      forwards the path to credentialed gh. A GitHub post cannot be undone.
  - exposure:
      trigger: contrived
      vs_today: regression
      control: adversary
    kind: substance
    scope: none
    severity: high
    reader: harness-security-reviewer
    summary: 'T-02 / SC-23 / D-06: discard derives the feature id after realpath,
      so an aliased feature directory authorizes the alias target''s worktree and
      branch deletion.'
    why: gh-sync.py:1902 realpaths before taking parts[-1], and the branch comes from
      the same resolved record. branch -D cannot be undone. Code-reviewer's 'resolved'
      tested only the literal case.
  - exposure:
      trigger: plausible
      vs_today: no_worse
      control: harness
    kind: form
    scope: none
    severity: low
    reader: harness-code-reviewer, harness-pm
    summary: 'T-03: DEC-262 D-06''s intake summary omits the feature.json branch record
      that SKILL.md now puts first; DEC-138 keeps a qualified ''has no text of its
      own''.'
    why: A reader who follows only the decision summary can omit the branch that abandon
      --yes requires.
  - exposure:
      trigger: contrived
      vs_today: regression
      control: user
    kind: substance
    scope: none
    severity: low
    reader: harness-ui-reviewer
    summary: 'T-02: the dry-run footer tells the operator to retry with --yes right
      after printing a foreign-checkout refusal.'
    why: gh-sync.py:1844-1854. A literal retry refuses before any write, so the guidance
      misleads but nothing is destroyed. Bundled into must-fix 2.
  - exposure:
      trigger: plausible
      vs_today: no_worse
      control: adversary
    kind: substance
    scope: none
    severity: med
    reader: harness-security-reviewer
    summary: 'T-01 / SC-05: the c1 symlinked-plan advisory is unchanged (shipped.py:174-184
      realpath lookup).'
    why: Advisory carried from c1. The shipped.py blob is identical at both pins.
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
artifact: /Users/molchairuangutai/GitHub/harness/.claude/worktrees/harness/FEAT-2643-ship-before-merge/.harness/harness/features/FEAT-2643-ship-before-merge/runs/2026-11-28-05-fix-validator/digest.md
```
