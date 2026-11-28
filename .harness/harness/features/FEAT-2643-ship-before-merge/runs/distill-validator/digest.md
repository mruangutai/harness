# FEAT-2643 distill run distill-validator: team report

**BLUF. BLOCKED, and only on the record.** Every validator-squad member's Expertise ops are
applied and have receipts. The ui-reviewer's ops are applied too (batch `62d58288…`), but both of
its structured returns were refused six times each. The spawn and the single permitted re-prompt
both collapsed its drop+add pairs into `replace` ops that no receipt holds. Under the
team-runner rule (re-prompt once, then `BLOCKED (contract violation)`), its verdict is BLOCKED,
and worst-wins carries that to the run. Its four applied ops appear in this digest's
`expertise_update`, copied from the receipt, so the record is complete. No suite was run and no
diff was reviewed.

## Members

|Step|Persona|Verdict|Result|
|---|---|---|---|
|distill-qa|harness-qa|PASS|4 craft replaces. Lead candidates 1–3 folded into P-10; own observations sharpened G-06 and displaced G-12 and G-01. Rejected the missing `__main__` guard in the sweep script as a single-script fact|
|distill-code|harness-code-reviewer|PASS|All 3 candidates retained: P-17 (alias closure), G-16 (non-regular and unreadable shapes plus later-record reach), O-12 (probe the real trigger). Dropped P-12, G-08 and O-07 to make room|
|distill-security|harness-security-reviewer|PASS|Candidates 1–2 retained: P-09 (full file-publication closure) and G-11 (identity taken before resolution). Candidate 3 rejected as already covered by O-01 and O-02|
|distill-ui|harness-ui-reviewer|BLOCKED (contract violation)|Ops applied: drop G-03 and G-15, add G-16 (trace remedy copy through the retry) and G-17 (footer after a delegated refusal). The return was refused twice (2 spawns × 6 yields)|
|distill-goalcheck|harness-pm|PASS|Applied nothing. The candidate is covered by craft P-07 and P-03. The product squad had already run pm's distill (`distill-product`)|

## Per-section counts (before → after)

|File|Patterns|Gotchas|Outcomes|Open|Batch|
|---|---|---|---|---|---|
|qa craft|15→15|15→15|10→10|0→0|535190c4…|
|code-reviewer craft|15→15|15→15|10→10|0→0|06765a63…|
|security-reviewer craft|15→15|15→15|10→10|0→0|1aace417…|
|ui-reviewer craft|unchanged|net 0 (2 drops, 2 adds per receipt)|unchanged|unchanged|62d58288…|
|pm|unchanged|unchanged|unchanged|unchanged|none|
|validator-lead craft|15→15|15→15|10→10|0→0|0945fa91…|
|validator-lead repository (harness)|2→2|4→5|0→0|0→0|061846aa…|

The member counts are as each member reported them. The ui-reviewer never returned counts. Its
row is derived from the receipt ops and is `[INFERENCE]`: the file was not re-read.

## Lead assessment

- **Recurring theme 1: literal reading of fix acceptance wording.** The lesson landed in three
  places. QA's P-10 maps each clause to a committed witness. Code's G-16 covers reaching later
  records. My craft G-13 says to phrase each clause as its witness and to omit any clause you
  would not gate on. This feature's last rework round was spent on two letter gaps in my own c2
  must-fix text.
- **Recurring theme 2: symlink and alias binding.** The lesson landed in two lenses. Security
  holds the remedy-shape rule (P-09) and the provenance rule (G-11). Code holds the closure-probe
  rule (P-17). These are not duplicates: the first is what to prescribe and the second is how to
  verify it.
- **Recurring theme 3: hook timeouts on structured returns.** Distilled nowhere, deliberately. It
  is a harness defect (DEC-145), already raised as Q-HOOK-TIMEOUT in fix-c2 and fix-c3. This run
  hit a different return failure: ops misreported, not a timeout.
- **Lead's own ops.**
  - Craft G-13: the old entry was distill-after-merge, and the new one is the acceptance-witness
    rule. Distill now runs in the live worktree and dispatch-guard already requires the absolute
    tree root. The first attempt was refused at 51 words (exit 14), trimmed and re-applied.
  - Repository G-05: the `case_19` load flake recurred in fix-c2 and fix-c3. Take a solo rerun as
    the receipt of record, never a waiver.
- **Considered and not applied:** the fix-run slug (`fix-c<N>-validator`) and the receipt
  HEAD-vs-pin questions. My persona text already carries DEC-255's rule, and both remain open
  harness questions.

## Open questions

- **OQ-UI-RETURN (blocking for the record only).** Should the orchestrator accept the
  ui-reviewer's distill as recorded? The evidence is receipt
  `notes/expertise-receipt-37e5f5db….json` plus this digest's `expertise_update`. The
  alternative is one more contract-only return spawn. Possible harness signal: on the first
  spawn the hook reported both "items 2–3 are not one applied op" and "2 applied ops
  unreported". On the second spawn it reported only the replace mismatch. The member never
  emitted drop items, even when the dispatch spelled them out.

```yaml
VERDICT: BLOCKED
DIGEST:
  headline: "Validator-squad distillation applied by all members. The run is BLOCKED\
    \ only because ui-reviewer's return was a contract violation: its 4 ops are applied\
    \ (batch 62d58288) and transcribed here from the receipt. qa, code and security\
    \ each landed the acceptance-literal or alias-binding lessons, with counts unchanged.\
    \ pm applied nothing. The lead replaced craft G-13 and added repository G-05 (Gotchas\
    \ 4\u21925)."
  open_questions:
  - id: OQ-UI-RETURN
    question: 'Should the orchestrator accept the ui-reviewer''s distill as recorded?
      The evidence is receipt notes/expertise-receipt-37e5f5db5dcec5def68cc5a7c8b5cae7a45d9755ab9c09dde53b67fcea1c86c0.json
      (batch 62d58288: drop G-03 and G-15, add G-16 and G-17), plus this digest''s
      expertise_update. The alternative is one more contract-only return spawn. Both
      ui spawns were refused six times each, because the member reported the drop+add
      pairs as replace ops that no receipt holds, even after the re-prompt spelled
      out the four ops. Possible harness signal: the first refusal also flagged the
      2 adds as unreported, and the second did not.'
    blocking: true
  files_touched:
  - .harness/expertise/harness-validator-lead.md
  - .harness/harness/expertise/harness-validator-lead.md
  - .harness/expertise/harness-qa.md
  - .harness/expertise/harness-code-reviewer.md
  - .harness/expertise/harness-security-reviewer.md
  - .harness/expertise/harness-ui-reviewer.md
  - .harness/harness/features/FEAT-2643-ship-before-merge/runs/distill-validator/state.yaml
  expertise_update:
  - persona: harness-validator-lead
    op: replace
    target: G-13
    section: Gotchas
    entry: "WHEN writing must-fix acceptance clauses DO phrase each as the witness\
      \ that proves it \u2014 fixture shape, mutant, observed effect \u2014 and omit\
      \ any clause you would not gate on: every clause is read literally next cycle,\
      \ and an aspirational one spends a rework round."
    why: 'The final fix cycle FAILed on two med letter gaps in my own prior must-fix
      text (''close the fd on every exit'', ''the sweep continues to later records'')
      while the behaviour held at source, spending the last rework round. Displaces
      G-13 (distill after merge: name the durable checkout): distill now runs in the
      live feature worktree and the dispatch guard already requires the absolute HARNESS-FEATURE-TREE-ROOT
      line.'
  - persona: harness-validator-lead
    op: add
    target: G-05
    section: Gotchas
    entry: "WHEN an integration receipt here is red only on test-check-plan-routes.py\
      \ case_19 DO check host load and concurrent runs before ruling \u2014 its 60s\
      \ subprocess cap reddens under heavy load and passes alone; take a solo rerun\
      \ as the receipt of record, never a waiver."
    why: 'Recurred in two consecutive fix cycles: case_19 hit its 60s cap at load
      ~70 and ~82-89 (once with a mutant driver running alongside) and passed alone;
      each time the ruling turned on recognising it as load flake rather than a feature
      regression.'
  - persona: harness-qa
    op: replace
    target: P-10
    section: Patterns
    entry: "WHEN a must-fix or criterion carries acceptance clauses DO map each clause\
      \ to a committed test at the pin whose fixture reaches that clause's final effect,\
      \ and report probe-only or upstream-only legs as unwitnessed before PASS \u2014\
      \ probes never persist, and asserting a stub's input skips the effect's code."
    why: 'Displaces P-10 (one command shape, narrow). Fix cycles: QA PASSed while
      two must-fix clauses had no committed witness, several legs were witnessed only
      by QA probes, and an ''observes what is posted'' clause was credited from the
      stub input with the posting branch never run.'
  - persona: harness-qa
    op: replace
    target: G-06
    section: Gotchas
    entry: "WHEN the tree under test changes after evidence was taken \u2014 a wholesale\
      \ rewrite or a merge from main \u2014 DO retake receipts and discrimination\
      \ proofs at the new pin; both-parents-green does not make the merge green, and\
      \ unchanged test names do not carry a proof across a rewrite."
    why: 'Sharpens G-06 to the merge case observed: both parents green, merge red,
      and pre-merge task receipts reported integration green.'
  - persona: harness-qa
    op: replace
    target: G-12
    section: Gotchas
    entry: "WHEN a test asserts a refusal DO assert its cause text, not just the exit\
      \ code and absent mutation \u2014 an earlier, unrelated refusal (a preflight\
      \ the fixture itself trips) satisfies both and masks a deleted guard."
    why: 'Displaces G-12, which P-08''s summary-statistic rule already covers. Observed:
      a copied fixture tripped an untracked-work preflight, masking a deleted self-location
      guard.'
  - persona: harness-qa
    op: replace
    target: G-01
    section: Gotchas
    entry: "WHEN recording a gating runner receipt DO run it alone, never alongside\
      \ mutant drivers or probe fleets \u2014 timeout-capped subprocess cases redden\
      \ under host load, and the receipt records a false red that cannot be hand-edited\
      \ away."
    why: 'Displaces G-01 (a generic subprocess path trap). Observed: a 60s-capped
      integration case reddened the receipt at load ~85 while a 4-way mutant driver
      ran concurrently.'
  - persona: harness-code-reviewer
    op: drop
    target: P-12
    section: Patterns
    why: The full-suite prescription is weaker than targeted branch tracing and conflicts
      with the current narrow-check rule; existing test-evidence entries retain the
      coverage principle.
  - persona: harness-code-reviewer
    op: drop
    target: G-08
    section: Gotchas
    why: The lock-specific test recipe is less broadly useful than checking how file
      readers classify rejected candidates.
  - persona: harness-code-reviewer
    op: drop
    target: O-07
    section: Outcomes
    why: The vocabulary-lock remedy has narrower application to reviewer decisions
      than calibrating the reachability of failure scenarios.
  - persona: harness-code-reviewer
    op: add
    target: P-17
    section: Patterns
    entry: WHEN closing a path-identity finding DO check aliases of the input and
      its ancestors, not just the original mismatch. Verify the guard binds the requested
      identity before resolution and rejects a different resolved target before any
      write.
    why: The first closure review confirmed the literal mismatch but missed identity
      being taken after resolution; the same cycle found a leaf-only guard missed
      aliased ancestors.
  - persona: harness-code-reviewer
    op: add
    target: G-16
    section: Gotchas
    entry: WHEN a fix tightens file selection DO test matching names backed by nonregular
      objects and by unreadable regular files. Check that ineligible entries are skipped,
      read failures do not masquerade as absence, and either outcome leaves later
      independent records reachable.
    why: The narrowed reader crashed on a directory and silently treated unreadable
      eligible notes as absent; later-record coverage was missing.
  - persona: harness-code-reviewer
    op: add
    target: O-12
    section: Outcomes
    entry: WHEN rating a fail-open in a filesystem metadata check DO probe the claimed
      trigger on the relevant host under ordinary permissions before calling it plausible.
      Injected errors prove the code path, not that the proposed real-world trigger
      reaches it.
    why: The real permission probe reached an existing refusal, while injected stat
      failure alone bypassed it; the distinction changed severity.
  - persona: harness-security-reviewer
    op: replace
    target: P-09
    section: Patterns
    entry: WHEN prescribing a fix for automatic file publication DO cover every untrusted
      ancestor, open without following links or blocking, check regularity on the
      raw descriptor before wrapping, and publish those bytes without reopening the
      source path. Skip non-regular candidates; refuse unreadable candidates without
      publishing or dropping the record.
    why: Leaf-only advice let a linked ancestor and pathname reopen survive; the next
      remedy mishandled non-regular and unreadable candidates. This displaces a baseline-comparison
      rule that overlaps P-08.
  - persona: harness-security-reviewer
    op: replace
    target: G-11
    section: Gotchas
    entry: 'WHEN path-based authorization checks identity DO derive the full expected
      identity from the request before resolving aliases, then bind the resolved target
      to it. Check both sides'' provenance: comparing identities derived from the
      same resolved path can authorize the alias instead of the request.'
    why: Literal mismatch refusal missed alias substitution. This displaces the weaker
      precondition-labeling reminder, whose core structured mitigation requirement
      remains independently covered.
  - persona: harness-ui-reviewer
    op: drop
    target: G-03
    section: Gotchas
    why: Generic self-consistency advice is less actionable than checking the full
      operator transcript across refusal paths.
  - persona: harness-ui-reviewer
    op: drop
    target: G-15
    section: Gotchas
    why: G-02 already calls for explicit non-applicability on text-only surfaces;
      this duplicate yields to a distinct refusal-copy check.
  - persona: harness-ui-reviewer
    op: add
    target: G-16
    section: Gotchas
    entry: WHEN a plan prescribes refusal copy for a destructive operation DO trace
      each suggested remedy through the retry before sign-off. Check that it clears
      the stated blocker and that the retry preserves what the remedy told the operator
      to keep.
    why: Initial validation found that following signed advice cleared a guard but
      left saved work on the branch that the retry removed. Fix-cycle review also
      found a generic remedy that did not clear one of its stated blockers.
  - persona: harness-ui-reviewer
    op: add
    target: G-17
    section: Gotchas
    entry: WHEN reviewing next-step text after a CLI refusal DO check the complete
      transcript for both local and delegated refusals. A parent command can still
      print a generic confirmation or retry footer after a subprocess has refused.
    why: The local footer fix closed the original path, but the code and security
      reviewers found that a refusal from the discard subprocess still fell through
      to the footer.
  team: distill
  steps_run: 5
  cycles_used: 1
  members:
  - step: distill-qa
    persona: harness-qa
    verdict: PASS
    headline: '4 craft replaces: P-10 folds lead candidates 1-3, and own observations
      drive G-06, G-12 and G-01. Counts 15/15/10/0 unchanged. Batch 535190c4.'
    files_touched:
    - .harness/expertise/harness-qa.md
  - step: distill-code
    persona: harness-code-reviewer
    verdict: PASS
    headline: All 3 candidates retained as P-17, G-16 and O-12, displacing P-12, G-08
      and O-07. Counts 15/15/10/0 unchanged. Batch 06765a63.
    files_touched:
    - .harness/expertise/harness-code-reviewer.md
  - step: distill-security
    persona: harness-security-reviewer
    verdict: PASS
    headline: P-09 (full file-publication closure) and G-11 (identity before resolution)
      replaced. Candidate 3 rejected as covered by O-01 and O-02. Counts unchanged.
      Batch 1aace417.
    files_touched:
    - .harness/expertise/harness-security-reviewer.md
  - step: distill-ui
    persona: harness-ui-reviewer
    verdict: BLOCKED
    headline: 'BLOCKED (contract violation). Ops applied in batch 62d58288: drop G-03
      and G-15, add G-16 (trace remedy copy through the retry) and G-17 (footer after
      a delegated refusal). Both returns were refused six times each for misreporting
      them as replace ops.'
    files_touched:
    - .harness/expertise/harness-ui-reviewer.md
  - step: distill-goalcheck
    persona: harness-pm
    verdict: PASS
    headline: No ops. The candidate is already covered by craft P-07 and P-03, and
      the product squad had already run pm's distill.
    files_touched: []
  must_fix: []
  branch: feat/FEAT-2643-ship-before-merge
  escalations: []
  adequacy_notes:
  - "Per-section counts, before \u2192 after. qa craft: 15\u219215, 15\u219215, 10\u2192\
    10, 0\u21920. code-reviewer craft: 15\u219215, 15\u219215, 10\u219210, 0\u2192\
    0. security-reviewer craft: 15\u219215, 15\u219215, 10\u219210, 0\u21920. ui-reviewer\
    \ craft: Gotchas net 0 (2 drops, 2 adds per the receipt; [INFERENCE], no counts\
    \ were returned). pm: unchanged. validator-lead craft (batch 0945fa91): 15\u2192\
    15, 15\u219215, 10\u219210, 0\u21920. validator-lead repository harness (batch\
    \ 061846aa): Patterns 2\u21922, Gotchas 4\u21925, Outcomes 0\u21920, Open 0\u2192\
    0."
  - 'Recurring themes. Acceptance wording read literally landed in qa P-10, code G-16
    and lead G-13. Symlink and alias binding landed in security P-09 and G-11 (what
    to prescribe) and code P-17 (how to verify closure). Hook timeouts on structured
    returns were deliberately distilled nowhere: they are a harness defect (DEC-145),
    already raised as Q-HOOK-TIMEOUT.'
  - Lead craft G-13's first apply was refused at 51 words (exit 14), so nothing was
    written; the trimmed entry then applied. G-13 displaced the distill-after-merge
    rule, because distill now runs in the live worktree and dispatch-guard requires
    the absolute tree root.
  - The first batched dispatch was refused by dispatch-guard for passing name:. It
    was re-dispatched without names, and no member had started.
  - cycles_used counts the one ui-reviewer contract re-prompt. No suite was run and
    no diff was reviewed. The digest is runs/distill-validator/digest.md.
  sc_status: []
  needs_approval: false
  severity_max: none
  matrix_ok: n/a
  coverage_gaps: []
  findings: []
  readers: []
artifact: /Users/molchairuangutai/GitHub/harness/.claude/worktrees/harness/FEAT-2643-ship-before-merge/.harness/harness/features/FEAT-2643-ship-before-merge/runs/distill-validator/digest.md
```
