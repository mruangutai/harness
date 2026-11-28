# Fix c2 — FEAT-2643-ship-before-merge @ f2d3a09ce094e4df5a9e2d9423e615abf060a749

**FAIL. Item 2 is closed. The fix for item 1 regressed the sweep, and the rework budget
(round 2 of 2) is now spent.** The discard identity binding is closed, and the security reviewer
that raised it confirmed the closure itself. The SC-04 fix closes the linked-notes leak, but the
new `_read_regular` introduces two ship-time regressions:

- **Wrong check order.** `post-merge-sweep.py:213-220` calls `os.fdopen` before it runs the
  `S_ISREG` check. A directory named `ship-review-*.md` therefore raises `IsADirectoryError`
  (the code reviewer's host probe confirmed this, and it leaves the fd open). Nothing catches the
  error in the loop at `:353-359` (FEAT-64: no per-record catch), so the sweep aborts. A FIFO
  blocks inside `os.open`.
- **Open errors read as absent.** Every other `OSError` from the open is treated as "no note". The
  sweep can then post an older note, or ship and remove the worktree with no review comment. At
  c1, gh-sync refused an unreadable body.

I verified the order and the catch at source myself. Suites are green: unit 76 and integration 94
at c400c15b, which differs from f2d3a09c only in feature.json. The runner receipts are in `qa/`.
head_sha = review_sha = f2d3a09c (DEC-174 main-session-direct).

## Per must-fix item

| # | Item | Verdict | Evidence |
|---|---|---|---|
| 1 | T-02 / SC-04 note bytes | **regressed** (the leak is closed, but a new abort and a fail-open path appear) | The c1 leak is closed: `case_sc04_linked_notes_dir_never_posted` is red against the 9915590e sweep (qa), and mutants b and c are red. Regressed: see the summary above (code and security; lead verified at source) |
| 2 | T-02 / SC-23, D-06 discard identity | resolved | `case_sc29_aliased_feature_dir_refused` is red at 9915590e (qa), and mutants 2a and 2c are red. The security reviewer that raised it confirms the closure itself (O-08). The code reviewer also marks it resolved |
| 2-UI | dry-run footer after a refusal | resolved for local refusals | ui. One residual remains: the footer still follows a refusal from the child discard process (code and security, low, no_worse). Advisory |
| 3 | T-03 DEC-262 D-06 intake summary | **open** (form, low) | The fix diff did not touch `DECISIONS.md:8933-8935`. Three readers report this independently |

## Triage

- **Directory or FIFO candidate aborts or blocks the sweep.** Code rates it high (plausible,
  regression, user) and security rates it high (plausible, regression, adversary). Deduplicated
  into one finding. I would call the trigger closer to contrived, because it needs a directory
  that carries a `.md` name. It is still a regression and anyone who can land files controls it,
  so the practicality rule cannot lower it. **Stays high.** The remedy is cheap and sits inside
  T-02's files.
- **Open failure read as absent.** Code rates it high (plausible, regression, chance). The
  practicality rule does not apply, because the finding is a regression. **Stays high.** It
  shares the fix site with the finding above.
- **The SC-04 tests never reach gh's comment.** Code rates it med and no_worse; I verified at
  `test-post-merge-sweep.py:1210-1224,1361-1381`. The c1 acceptance asked for "observes what is
  posted". The shim does observe the body that gh-sync receives, but the fixture records no
  parent, so the `gh-sync.py:2306-2309` comment block never runs. **Stays med, not gating.** It is
  folded into must-fix 1 as acceptance for the new tests.
- **Security meds, advisory.** First, higher-ancestor and hardlink provenance (contrived,
  regression, adversary). Second, SC-23's repository segment is derived from the resolved path,
  with no wrong-target deletion established. Neither gates.
- **Lows, advisory.** Two from ui: branch-refusal remedy copy, and a silent omission of a linked
  notes dir. One from code and security, deduplicated: the footer after a child refusal.

## Must-fix, in fix order (one edit to T-02, then one T-03 form edit)

1. **T-02 / SC-04, `_read_regular`.**
   - Open with `O_NOFOLLOW|O_NONBLOCK`.
   - Run `fstat` on the raw fd before `fdopen`.
   - Skip non-regular entries and `ELOOP`, and close the fd on every exit.
   - Any other `OSError` (EACCES, EIO) keeps the worktree with a printed refusal. It never
     falls back to an older note or to no note.

   Tests:
   - A directory named `ship-review-*.md` is skipped, and the sweep continues to later records.
   - An unreadable newest note keeps the worktree.
   - At least one SC-04 case records a parent and asserts the comment body at the gh stub.
2. **T-03 (form).** Update DEC-262 D-06's intake summary (`DECISIONS.md:8933-8935`) to record the
   feature.json branch first, matching `SKILL.md:57-62`.

## Adequacy

- **Receipts.** `runs/2026-11-28-06-fix-c2-validator/qa/manifest-{unit,integration}.json` record
  tested_commit c400c15b, with runner exit 0. These are host-interpreter receipts, not CI.
- **Legs no committed test witnesses** (qa mutants):
  - 1a, the linked-feature-dir refusal, cannot be reached because the sweep skips upstream.
  - 1d, the temp copy versus the path.
  - 2b, `islink(feat_dir)`, which is covered in effect by the realpath-name leg.
  - 2d, branch != feat/<id>.
  - 2e, footer suppression.

  QA probes witness 2d and 2e. Add committed tests in the same T-02 edit (qa Q-1).
- **test-check-plan-routes.py `case_19`.** It hits its 60s cap under host load average ~70 and
  passes alone (167/167). This is load flake, not FEAT-2643.
- **Code grade.** DEC-209 code-risk grading passes.
- **handoff-validate.md was NOT written.** The panel is not clean, and the file is outside my
  write grant.

## Open questions

- **OQ-BUDGET (blocking).** Rework round 2 of 2 is spent and must-fix remains. The operator must
  decide whether to extend the rework ruling by one round for the bounded T-02 `_read_regular`
  edit plus the T-03 form edit.
- **Q-FIXRUN-HEAD (harness defect).** QA was told to test review_sha, but check-digest required
  tested_commit == the worktree HEAD (c400c15b, the pin-record commit). The guidance and the
  check disagree.
- **Q-HOOK-TIMEOUT (harness defect).** The code reviewer's first return hit
  `harness-hooks.ts timed out after 30000ms`. No refusal on the review pin was observed.
- **Carried, non-blocking.** OQ-UI-01, OQ-PF and OQ-GC2-ledger.

```yaml
VERDICT: FAIL
artifact: /Users/molchairuangutai/GitHub/harness/.claude/worktrees/harness/FEAT-2643-ship-before-merge/.harness/harness/features/FEAT-2643-ship-before-merge/runs/2026-11-28-06-fix-c2-validator/digest.md
DIGEST:
  headline: 'FEAT-2643 fix-c2 at f2d3a09c (head_sha = review_sha): item 2, the discard
    identity binding, is resolved, but the SC-04 fix regressed the sweep. _read_regular
    calls fdopen before fstat, so a ship-review-*.md directory aborts the sweep, and
    it treats open errors as absent, so the sweep can ship with no review or an older
    one. The T-03 D-06 form item is still open. The rework budget (round 2 of 2) is
    spent.'
  open_questions:
  - id: OQ-BUDGET
    question: Rework round 2 of 2 is spent and must-fix remains. Must-fix 1 is a bounded
      T-02 edit to _read_regular in post-merge-sweep.py:213-220 plus its tests, and
      must-fix 2 is a T-03 form edit to DECISIONS.md D-06. Should the operator extend
      the rework ruling by one round?
    blocking: true
  - id: Q-FIXRUN-HEAD
    question: 'Harness defect: the dispatch and the QA guidance point fix-run receipts
      at review_sha, but check-digest required tested_commit to equal the worktree
      HEAD (c400c15b, the pin-record commit). Which side should change?'
    blocking: false
  - id: Q-HOOK-TIMEOUT
    question: 'Harness defect: the code reviewer''s first structured return hit ''harness-hooks.ts
      timed out after 30000ms''. No refusal on the review pin was observed.'
    blocking: false
  - id: OQ-UI-01
    question: 'Carried, unchanged: abandon''s signed T-02 advice ''Commit or move
      what must be kept'' loses work if followed, because --yes deletes the branch
      with -D.'
    blocking: false
  - id: OQ-PF
    question: 'Carried: PF-6048, PF-fcf4, PF-7075, PF-74e3 and PF-8b55 still read
      disposition open. Record rulings before ship?'
    blocking: false
  - id: OQ-GC2-ledger
    question: 'Carried: the GC-2 amendment has no amendment judgement in feature.json.
      Should it be ledgered?'
    blocking: false
  files_touched: []
  expertise_update: []
  team: fix
  steps_run: 5
  cycles_used: 0
  members:
  - step: fix
    persona: main-session
    verdict: PASS
    headline: 'DEC-174 main-session-direct: fixes were committed at f2d3a09c before
      this run; no dev was dispatched.'
    files_touched: []
  - step: qa
    persona: harness-qa
    verdict: PASS
    headline: Unit 76/76 and integration 94/94 green at c400c15b, with runner receipts.
      Items 1 and 2 are red against 9915590e. Legs 1a, 1d, 2b, 2d and 2e have no committed-test
      witness (QA probes witness 2d and 2e). matrix_ok true.
    files_touched:
    - .harness/harness/features/FEAT-2643-ship-before-merge/runs/2026-11-28-06-fix-c2-validator/qa/manifest-unit.json
    - .harness/harness/features/FEAT-2643-ship-before-merge/runs/2026-11-28-06-fix-c2-validator/qa/manifest-integration.json
  - step: code
    persona: harness-code-reviewer
    verdict: FAIL
    headline: 'SC-04 regressed: fdopen runs before S_ISREG, and open errors are read
      as absent. The tests never reach gh''s comment. Discard identity is resolved,
      D-06 wording is unchanged, and DEC-209 passes.'
    files_touched: []
  - step: security
    persona: harness-security-reviewer
    verdict: FAIL
    headline: 'SC-04 regressed: a directory candidate aborts the sweep and a FIFO
      candidate can block it. The cross-ID discard finding is resolved by the raiser.
      Two med advisories.'
    files_touched: []
  - step: ui
    persona: harness-ui-reviewer
    verdict: PASS
    headline: The c1 dry-run footer is resolved for local refusals. Two low copy advisories.
    files_touched: []
  must_fix:
  - '1. T-02 / SC-04 (high, substance; code and security, deduplicated; lead verified
    at source). In post-merge-sweep.py:213-220 _read_regular: open with O_NOFOLLOW|O_NONBLOCK,
    run fstat on the raw fd before fdopen, skip non-regular entries and ELOOP, and
    close the fd on every exit. Any other OSError (EACCES, EIO) keeps the worktree
    with a printed refusal and never falls back to an older note or to no note. Tests:
    a ship-review-*.md directory is skipped and the sweep continues to later records;
    an unreadable newest note keeps the worktree; at least one SC-04 case records
    a parent and asserts the comment body at the gh stub (code med; test-post-merge-sweep.py:1210-1224
    records no parent). Add committed tests for legs 2d (branch != feat/<id>) and
    2e (footer suppression) in the same edit.'
  - '2. T-03 (form, low; code, security and qa, deduplicated): update DEC-262 D-06''s
    intake summary (DECISIONS.md:8933-8935) to record the feature.json branch first,
    matching SKILL.md:57-62. The fix diff did not touch it.'
  branch: none
  escalations: []
  adequacy_notes:
  - 'Per must-fix item: 1 (SC-04) regressed. The linked-notes leak is closed (red
    at 9915590e, mutants b and c red), but new abort and fail-open paths appear. 2
    (SC-23, D-06) resolved, and the security reviewer that raised it confirmed the
    closure itself (O-08). The 2-UI footer is resolved for local refusals; the footer
    after a child-process refusal remains low and advisory. 3 (T-03 form) is open.'
  - 'Triage. The directory-abort finding stays high: the trigger is near-contrived,
    but it is a regression, so the practicality rule cannot lower it. The open-error
    fail-open stays high for the same reason (it is a regression). The test-witness
    gap stays med (no_worse) and is folded into must-fix 1 as acceptance.'
  - Receipts runs/2026-11-28-06-fix-c2-validator/qa/manifest-{unit,integration}.json
    record tested_commit c400c15b with runner exit 0. These are host-interpreter receipts,
    not CI.
  - test-check-plan-routes.py case_19 hits its 60s cap under host load average ~70
    and passes alone (167/167). This is load flake, not a FEAT-2643 defect.
  - 'handoff-validate.md was NOT written: the panel is not clean, and the file is
    outside the lead''s write grant.'
  sc_status:
  - id: SC-04
    verdict: partial
    method: inspection
    evidence: 'The linked notes/ leak is closed (qa: red at 9915590e). post-merge-sweep.py:213-220
      calls fdopen before fstat (directory candidate aborts the sweep) and reads open
      errors as absent.'
  - id: SC-23
    verdict: met
    method: automated
    evidence: case_sc29_aliased_feature_dir_refused is red at 9915590e and green at
      c400c15b (qa); the raiser confirms the closure.
  - id: SC-15
    verdict: met
    method: automated
    evidence: 'runs/2026-11-28-06-fix-c2-validator/qa/manifest-unit.json: 76 green'
  - id: SC-17
    verdict: pending
    method: uat
    evidence: Exercised at the first real ship.
  needs_approval: true
  severity_max: high
  matrix_ok: true
  coverage_gaps:
  - 'SC-04: no test for a ship-review-*.md directory, for an unreadable note, or for
    the parent comment body at the gh stub'
  - 'D-06: no committed test for branch != feat/<id> or for footer suppression (QA
    probes only)'
  - Leg 1a (linked feature dir) cannot be reached from the sweep entry; leg 1d (temp
    copy versus path) is unwitnessed
  findings:
  - exposure:
      trigger: plausible
      vs_today: regression
      control: adversary
    kind: substance
    scope: none
    severity: high
    reader: harness-code-reviewer, harness-security-reviewer
    summary: 'T-02 / SC-04: a directory candidate named ship-review-*.md makes fdopen
      raise IsADirectoryError, which escapes the sweep loop and aborts the sweep;
      a FIFO can block it.'
    why: post-merge-sweep.py:213-220 calls fdopen before the S_ISREG check, and :353-359
      has no catch (FEAT-64). Lead verified at source. The c1 isfile check excluded
      directories.
  - exposure:
      trigger: plausible
      vs_today: regression
      control: chance
    kind: substance
    scope: none
    severity: high
    reader: harness-code-reviewer
    summary: 'T-02 / SC-04: an open failure on a regular note is read as absent, so
      the sweep posts an older note or ships and removes the worktree with no review
      comment.'
    why: post-merge-sweep.py:215-217 returns None on any OSError. At c1, gh-sync refused
      unreadable bodies.
  - exposure:
      trigger: routine
      vs_today: no_worse
      control: harness
    kind: substance
    scope: none
    severity: med
    reader: harness-code-reviewer
    summary: 'T-02 / SC-04: the tests observe gh-sync''s argv shim, not gh''s comment,
      and the fixture records no parent.'
    why: test-post-merge-sweep.py:1210-1224 and 1361-1381; deleting gh-sync.py:2306-2309
      stays green. Folded into must-fix 1 as acceptance.
  - exposure:
      trigger: contrived
      vs_today: regression
      control: adversary
    kind: substance
    scope: none
    severity: med
    reader: harness-security-reviewer
    summary: 'T-02 / SC-04: the scratch copy binds bytes but not provenance. Higher
      ancestors, parent replacement and hardlinks are not covered.'
    why: post-merge-sweep.py:196-219. Disclosure needs local checkout access; no live
      disclosure was executed. Advisory.
  - exposure:
      trigger: contrived
      vs_today: regression
      control: adversary
    kind: substance
    scope: none
    severity: med
    reader: harness-security-reviewer
    summary: 'T-02 / SC-23: the repository segment of the discard target comes from
      the resolved path.'
    why: gh-sync.py:1911-1928. feature-worktree.py blocks a same-named foreign checkout,
      and no wrong-target deletion was established. Advisory.
  - exposure:
      trigger: plausible
      vs_today: no_worse
      control: user
    kind: substance
    scope: none
    severity: low
    reader: harness-code-reviewer, harness-security-reviewer
    summary: 'T-02 / D-06: the dry-run --yes footer still follows a refusal from the
      child discard process.'
    why: gh-sync.py:1848-1855 ignores the child's refusal status. Abandon re-checks
      before any mutation. Advisory.
  - exposure:
      trigger: plausible
      vs_today: regression
      control: user
    kind: substance
    scope: none
    severity: low
    reader: harness-ui-reviewer
    summary: 'T-02 / D-06: the generic remedy in the branch-mismatch refusal can lead
      to the same refusal.'
    why: gh-sync.py:1871,1926-1927. Advisory copy.
  - exposure:
      trigger: plausible
      vs_today: regression
      control: user
    kind: substance
    scope: none
    severity: low
    reader: harness-ui-reviewer
    summary: 'T-02 / SC-04: the sweep silently omits the parent comment when notes/
      is linked.'
    why: post-merge-sweep.py:201-203 returns None without a note. Advisory copy.
  - exposure:
      trigger: routine
      vs_today: no_worse
      control: harness
    kind: form
    scope: none
    severity: low
    reader: harness-code-reviewer, harness-security-reviewer, harness-qa
    summary: 'T-03: DEC-262 D-06''s intake summary still omits the feature.json branch-first
      step.'
    why: DECISIONS.md:8933-8935 is unchanged in the fix diff; SKILL.md:57-62 records
      the branch first.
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
```
