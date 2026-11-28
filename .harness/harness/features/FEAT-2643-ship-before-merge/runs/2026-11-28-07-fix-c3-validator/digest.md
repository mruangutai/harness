# Fix c3 — FEAT-2643-ship-before-merge @ bf54a8583fd98e894f6fecc88b99f9443f85e819

**FAIL, on two medium letter-of-acceptance gaps in my own c2 must-fix, and rework round 3 of 3
is now spent.** The c2 regressions are closed:

- A directory, FIFO or symlink named `ship-review-*.md` is now skipped.
- An unreadable newest note keeps the worktree, and the sweep posts no older note.
- The security reviewer that raised the high confirmed both closures by execution (O-08).
- QA shows both new SC-04 cases red at f2d3a09c and green at the tip.
- D-06 (T-03 form) is resolved.

Two clauses of the c2 must-fix text are still unmet:

1. **"Close the fd on every exit."** At `post-merge-sweep.py:228`,
   `os.fdopen(os.dup(fd), "rb")` leaks the dup when `fdopen` raises before it takes ownership.
   I verified this at source.
2. **"The sweep continues to later records."** No fixture in `test-post-merge-sweep.py:1328-1359`
   has a later record.

The code reviewer gates on both, and worst-wins is enforced, so this run is FAIL. Both are cheap
edits inside T-02's files. head_sha = review_sha = bf54a858, with receipts at HEAD 99e2d801
(that commit changes only feature.json).

## Per must-fix item

| # | Item | Verdict | Evidence |
|---|---|---|---|
| 1 | T-02 / SC-04 `_read_regular` and `_ship` | **partial**: the regressions are closed, but two acceptance clauses are unmet | Directory, FIFO, symlink and unreadable candidates were executed by security (the raiser) and qa. `case_sc04_directory_note_skipped` and `case_sc04_unreadable_note_keeps_worktree` are red at f2d3a09c. `case_sc04_parent_comment_body` is red under mutants f1/f2. The fd-close and later-record clauses are unmet (code, med) |
| 1-tests | SC-29 legs 2d and 2e | resolved | Witness additions: mutants g-2d and g-2e are each red (qa) |
| 2 | T-03 DEC-262 D-06 intake | resolved | `DECISIONS.md:8933-8936` records the branch first; `DECISIONS-INDEX.md:245` matches regeneration (code) |

## Triage

- **`notes/` isdir prefilter treats a stat failure as absence** (`:202-204`). Code first rated
  it high (plausible, no_worse, chance). I handed down a falsifiable claim; code probed it and
  re-rated it itself to **med, contrived**. With `chmod 000`, `isdir` still returns true and
  `listdir` reaches the refusal; only an isolated EIO on `notes/` triggers the gap. It is
  unchanged since c1 and outside the c2 must-fix. **Advisory.**
- **fd leak when `fdopen` construction fails.** Code rates it med (plausible, regression,
  chance). I would call the trigger contrived (`FileIO` init failing on a valid regular fd), and
  the consequence is one fd in a short-lived process. Because it is a regression, the
  practicality rule cannot lower it. **Med, must_fix**: it is the letter of my own c2 clause,
  and the fix is one line (`closefd=False` on the original fd, or own the dup inside the
  `try`).
- **Later-record witness missing.** Code rates it med (routine, no_worse, harness). At source
  the loop cannot abort: the skip returns None, and `_ship` catches OSError and returns to the
  FEAT-64 loop (code, `:340-344,376-382`). The behaviour holds, but the c2 acceptance clause
  goes unwitnessed. **Med, must_fix (letter).**
- **Lows, advisory.**
  - The gh stub's `$(cat)` strips trailing newlines, so the BODY match is not byte-exact (code).
  - The unreadable-note SKIP gives no retry step (ui).
- **Coverage, qa, low.** The FIFO leg (O_NONBLOCK) and the fd-close leg have probe evidence only
  and no committed test.

## Must-fix, in fix order (one T-02 edit)

1. In `post-merge-sweep.py:228-231`, keep exactly one owned descriptor across wrapper-construction
   failure. Either use `os.fdopen(fd, "rb", closefd=False)` with the `finally` close, or own the
   dup inside the `try`.
2. In `test-post-merge-sweep.py:1328-1359`, add a later actionable record to the directory-skip
   and unreadable-note fixtures, and assert that the same sweep handles it.

## Adequacy

- **Receipts.** `runs/2026-11-28-07-fix-c3-validator/qa/manifest-{unit,integration}.json` record
  unit 76/76 and integration 94/94 at 99e2d801, with runner exit 0. These are host-interpreter
  receipts, not CI. Integration run 1 was red only on the ruled `case_19` load flake (host load
  82-89); run 2 is the receipt of record.
- **Code grade.** DEC-209 grading passes: 198 functions, 99e623b7..bf54a858.
- **Code reviewer's structured return.** The first spawn's return was refused six times by
  `harness-hooks.ts timed out after 30000ms` (a recurrence of Q-HOOK-TIMEOUT). The one contract
  re-prompt landed. Neither verdict is inferred.
- **handoff-validate.md was NOT written.** The panel is not clean, and the file is outside my
  write grant.

## Open questions

- **OQ-BUDGET-C3 (blocking).** Rework round 3 of 3 is spent, and two med must-fix items remain.
  Both are letter gaps in a single T-02 edit; the regressions are closed. The operator must
  choose one of two options:
  - extend by one round;
  - accept both items as advisory and record that as a ruling.
- **Carried, non-blocking.** Q-HOOK-TIMEOUT has recurred. Q-FIXRUN-HEAD, OQ-UI-01, OQ-PF and
  OQ-GC2-ledger are also carried (with the advisor).

```yaml
VERDICT: FAIL
artifact: /Users/molchairuangutai/GitHub/harness/.claude/worktrees/harness/FEAT-2643-ship-before-merge/.harness/harness/features/FEAT-2643-ship-before-merge/runs/2026-11-28-07-fix-c3-validator/digest.md
DIGEST:
  headline: 'FEAT-2643 fix-c3 at bf54a858 (head_sha = review_sha). The c2 SC-04 regressions
    are closed: the raiser executed directory, FIFO, symlink and unreadable-note candidates,
    the new cases are red at f2d3a09c, and the D-06 form item is resolved. The run
    still FAILs on two med letter gaps in the c2 must-fix: an fd dup leaks when fdopen
    fails, and no test shows the sweep reaching a later record. Rework round 3 of
    3 is spent.'
  open_questions:
  - id: OQ-BUDGET-C3
    question: Rework round 3 of 3 is spent, and two med must-fix items remain. Both
      are letter-of-acceptance gaps that one small T-02 edit would close. First, post-merge-sweep.py:228
      should use closefd=False, or own the dup inside the try. Second, test-post-merge-sweep.py:1328-1359
      should get a later actionable record. The c2 regressions themselves are closed
      and confirmed by execution. Should the operator extend by one round, or accept
      both items as advisory by ruling?
    blocking: true
  - id: Q-HOOK-TIMEOUT
    question: Harness defect, recurring. The code reviewer's first structured return
      was refused six times by 'harness-hooks.ts timed out after 30000ms', and its
      error fallback was also rejected. One contract re-prompt landed.
    blocking: false
  - id: Q-FIXRUN-HEAD
    question: 'Carried: fix-run receipts name the worktree HEAD (99e2d801, which changes
      only feature.json), not review_sha. Which side should change?'
    blocking: false
  - id: OQ-UI-01
    question: 'Carried: abandon''s signed T-02 advice ''Commit or move what must be
      kept'' loses work if followed, because --yes deletes the branch with -D.'
    blocking: false
  - id: OQ-PF
    question: 'Carried: PF-6048, PF-fcf4, PF-7075, PF-74e3 and PF-8b55 still read
      disposition open. Should rulings be recorded before ship?'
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
    headline: 'DEC-174 main-session-direct: the fixes were committed at bf54a858 before
      this run, and no dev was dispatched.'
    files_touched: []
  - step: qa
    persona: harness-qa
    verdict: PASS
    headline: Unit 76/76 and integration 94/94 are green at 99e2d801, with receipts.
      The SC-04 directory and unreadable cases are red at f2d3a09c, and every committed
      leg's mutant reddens the test credited to it. The FIFO and fd-close legs have
      probe evidence only.
    files_touched:
    - .harness/harness/features/FEAT-2643-ship-before-merge/runs/2026-11-28-07-fix-c3-validator/qa/manifest-unit.json
    - .harness/harness/features/FEAT-2643-ship-before-merge/runs/2026-11-28-07-fix-c3-validator/qa/manifest-integration.json
  - step: code
    persona: harness-code-reviewer
    verdict: FAIL
    headline: D-06 is resolved and DEC-209 passes. SC-04 still needs fd closure and
      a later-record witness (med). The notes/ prefilter is contrived and advisory.
      The first structured return was refused by a hook timeout; the re-prompt landed.
    files_touched: []
  - step: security
    persona: harness-security-reviewer
    verdict: PASS
    headline: 'SC-04 is resolved: the raiser executed directory, FIFO, symlink and
      unreadable candidates. No new security finding.'
    files_touched: []
  - step: ui
    persona: harness-ui-reviewer
    verdict: PASS
    headline: 'The SC-04 refusal and the D-06 wording are resolved. One low copy advisory:
      the unreadable-note SKIP gives no retry step.'
    files_touched: []
  must_fix:
  - '1. T-02 / SC-04 (med, substance; code; lead verified at source): post-merge-sweep.py:228-231
    keeps exactly one owned descriptor even when wrapper construction fails. Use os.fdopen(fd,
    ''rb'', closefd=False) with the finally close, or own the dup inside the try.
    This is the c2 clause ''close the fd on every exit''.'
  - '2. T-02 / SC-04 (med, substance; code): test-post-merge-sweep.py:1328-1359 adds
    a later actionable record to the directory-skip and unreadable-note fixtures,
    and asserts that the same sweep handles it. This is the c2 clause ''the sweep
    continues to later records''; at source the loop cannot abort.'
  branch: none
  escalations: []
  adequacy_notes:
  - 'Per must-fix item. Item 1 (SC-04) is partial: the regressions are closed (raiser
    executed the candidates; qa found the cases red at f2d3a09c), but the fd-close
    and later-record clauses are unmet. The SC-29 2d and 2e witnesses are resolved
    (mutants red). Item 2 (D-06, form) is resolved.'
  - 'Triage. The code reviewer first rated the notes/ isdir prefilter high. It re-rated
    it itself to med, contrived, after probing the lead''s claim: with chmod 000,
    isdir stays true and listdir reaches the refusal. The prefilter is unchanged since
    c1, so it is advisory. On the fd leak, the lead calls the trigger contrived, but
    the finding is a regression, so it stays med.'
  - The receipts runs/2026-11-28-07-fix-c3-validator/qa/manifest-{unit,integration}.json
    name tested_commit 99e2d801 with runner exit 0. These are host-interpreter receipts,
    not CI. Integration run 1 was red only on the ruled case_19 load flake (load 82-89).
  - 'handoff-validate.md was NOT written: the run is FAIL, and the file is outside
    the lead''s write grant.'
  sc_status:
  - id: SC-04
    verdict: partial
    method: automated
    evidence: 'The regressions are closed: the directory and unreadable-note cases
      are red at f2d3a09c and green at bf54a858 (qa), and the raiser executed the
      candidates. The fd-close-on-every-exit clause is unmet (post-merge-sweep.py:228),
      and the later-record witness is absent.'
  - id: SC-29
    verdict: met
    method: automated
    evidence: case_sc29_branch_must_be_the_features_own and case_sc29_dry_run_refusal_has_no_yes_footer
      are each red under mutants g-2d and g-2e (qa).
  - id: SC-13
    verdict: met
    method: inspection
    evidence: DECISIONS.md:8933-8936 records the D-06 branch first, matching SKILL.md:57-62.
      DECISIONS-INDEX.md:245 matches regeneration (code).
  - id: SC-15
    verdict: met
    method: automated
    evidence: 'runs/2026-11-28-07-fix-c3-validator/qa/manifest-unit.json: 76 green.'
  - id: SC-17
    verdict: pending
    method: uat
    evidence: Exercised at the first real ship.
  needs_approval: true
  severity_max: med
  matrix_ok: true
  coverage_gaps:
  - 'SC-04: no committed test sweeps a later record after a skipped directory or a
    refused unreadable note'
  - 'SC-04: the FIFO (O_NONBLOCK) leg and the fd-close leg have probe evidence only
    (qa, low)'
  - 'Carried: leg 1a (linked feature dir) cannot be reached from the sweep entry;
    leg 1d (temp copy versus path) and leg 2b are unwitnessed'
  - The gh stub BODY log strips trailing newlines, so it is not a byte-exact witness
    (code, low)
  findings:
  - exposure:
      trigger: plausible
      vs_today: regression
      control: chance
    kind: substance
    scope: none
    severity: med
    reader: harness-code-reviewer
    summary: 'T-02 / SC-04: the dup''d note descriptor leaks when os.fdopen fails
      before it takes ownership.'
    why: post-merge-sweep.py:228-231; the finally closes only the original fd. Lead
      verified at source. The lead would call the trigger contrived, but it is a regression,
      so it stays med.
  - exposure:
      trigger: routine
      vs_today: no_worse
      control: harness
    kind: substance
    scope: none
    severity: med
    reader: harness-code-reviewer
    summary: 'T-02 / SC-04: the skip and refusal fixtures do not prove a later record
      is processed.'
    why: test-post-merge-sweep.py:1328-1359 has no later record. This is the c2 acceptance
      clause, and at source the loop cannot abort.
  - exposure:
      trigger: contrived
      vs_today: no_worse
      control: chance
    kind: substance
    scope: none
    severity: med
    reader: harness-code-reviewer
    summary: 'T-02 / SC-04 advisory: the unchanged notes/ isdir prefilter treats a
      stat failure as absence.'
    why: post-merge-sweep.py:202-204. Only an isolated EIO on notes/ triggers it;
      with chmod 000, listdir reaches the refusal. The reviewer re-rated it from high
      to med after probing. Advisory.
  - exposure:
      trigger: routine
      vs_today: regression
      control: harness
    kind: substance
    scope: none
    severity: low
    reader: harness-code-reviewer
    summary: The parent-comment witness cannot detect a stripped final newline.
    why: test-post-merge-sweep.py:241-242 logs the body with $(cat), which strips
      trailing newlines. Advisory.
  - exposure:
      trigger: plausible
      vs_today: no_worse
      control: chance
    kind: substance
    scope: none
    severity: low
    reader: harness-ui-reviewer
    summary: 'T-02 / SC-04: the unreadable-note SKIP gives the reason but no recovery
      step.'
    why: post-merge-sweep.py:240-241. Advisory copy.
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
