# FEAT-2688 distill-validator — PASS

**BLUF.** All five members who ran at validate distilled into their own Expertise, and so did the lead: 14 ops in total, all applied. Every
touched section was already at its cap, so each lesson went in by replacement or displacement, and every per-section count is
unchanged. The feature's dominant lesson was the **rebase between validate cycles**, and it landed separately in four lenses:
qa P-13, code P-18, ui G-04 and lead P-11/G-09. The second lesson, a **criterion read against its intent recipe**, landed as
code O-13 and pm P-22. This run reviewed no diff and ran no suite.

Inputs read: observations logs (qa 4 bullets, pm 4 bullets; code, security and ui kept no log, so they distilled from their review notes), and
the c1 and c2 validate digests. pm's log had already been distilled in `runs/distill-product/` (P-21, P-22 and G-19). pm was told this,
and it applied only goal-check lessons.

## Per-section counts (before → after, from each expertise_apply result)

| File | Patterns | Gotchas | Outcomes | Open |
|---|---|---|---|---|
| craft harness-qa | 15→15 | 15→15 | 10→10 | 0→0 |
| craft harness-code-reviewer | 15→15 | 15→15 | 10→10 | 0→0 |
| craft harness-security-reviewer | 15→15 | 15→15 | 10→10 | 0→0 |
| craft harness-ui-reviewer | 15→15 | 15→15 | 10→10 | 0→0 |
| craft harness-pm | 15→15 | 15→15 | 10→10 | 0→0 |
| repo harness/harness-pm | 15→15 | 15→15 | 2→2 | 0→0 |
| craft harness-validator-lead | 15→15 | 15→15 | 10→10 | 0→0 |

No other repository-tier file changed.

## Members

- **qa (PASS).** Replaced P-13 (confirm a dispatch range's base is an ancestor of the pin, then resolve the matrix over merge-base..pin) and O-02 (settle vs_today against the feature base first). It rejected C1, C2 and C4, and two of its own observations, each with a stated reason. Receipt `notes/expertise-receipt-060eea82….json`.
- **code-reviewer (PASS).** Added P-18 (check prior-pin ancestry and use the merge-base range) and O-13 (when a remedy would change signed scope, cite both clauses and ask which governs, never must_fix). It dropped P-05 and O-08 to make room. It rejected C2 and C4 with reasons. Receipt `notes/expertise-receipt-a249dc04….json`, which I checked: the ops match the digest.
- **security-reviewer (PASS).** Replaced P-17 (rate a spoof by its reachable consequence and who controls the trigger) and O-06 (a guard that survives an isolated mutation is a substantive gap). It rejected C3 with a reason. Receipt `notes/expertise-receipt-cb406863….json`.
- **ui-reviewer (PASS).** Replaced G-04 (check ancestry before attributing UI changes across a rebase). It rejected C1 and C3 as already covered. Receipt `notes/expertise-receipt-a0b8a73b….json`.
- **pm goal-check (PASS).** Replaced craft P-22, which now applies at grading as well as authoring and reports literal status and recipe status separately. It also replaced repository O-02: run mutants in an out-of-tree git archive, because bash-write-guard refuses in-tree mutation. It gave explicit dispositions this time, which closes the product lead's omission note. Receipt `notes/expertise-receipt-de595c30….json`.

## Lead's own distillation

Receipt `notes/expertise-receipt-b9675db2….json`. Ops:

- Replaced P-11. The ancestry of a prior pin after a rebase is now named as a relation to fold into a member's step. I had relayed the pre-rebase ranges unchecked.
- Replaced G-09. A carried *passing witness* must be re-measured after a rebase, not only a carried finding. This is SC-07's test, which went vacuous because of a main commit.
- Replaced G-13. Every class a must_fix summary names needs its own witness, or the summary must be narrowed. In c1, M1 named echo/printf but witnessed only the path lookup, and that gap came back as R1.

The first attempt was refused with exit 14 because G-09 was 52 words. The condensed version was applied.

## Assessment

- The rebase lesson in four files is not duplication. Each entry is phrased for its own lens: matrix predicates, the fix base, the UI census, and lead routing. Security rejected it with a reason (O-07 already requires a fresh pinned scope), which is a sound call.
- The steps were dispatched in one batch with `mutates_repo: false`. Each member writes only its own per-persona file, through the locked `expertise_apply`, and none edits source. I record that as a cheap, reversible scheduling decision.
- Open question for the orchestrator, carried and not new: Q-RANGE from c2 (derive validate ranges from the merge base at dispatch). It is now mitigated per persona by Expertise, but not by the dispatcher.

```yaml
VERDICT: PASS
artifact: /Users/molchairuangutai/GitHub/harness/.claude/worktrees/harness/FEAT-2688-auto-rename-session/.harness/harness/features/FEAT-2688-auto-rename-session/runs/distill-validator/digest.md
DIGEST:
  headline: 'The validation squad distilled FEAT-2688: 5 members plus the lead applied
    14 ops. The main lesson, a rebase between validate cycles, went in separately
    for qa, code, ui and the lead. Code and pm each recorded the lesson about a criterion
    conflicting with its signed intent recipe. Every section was at its cap, so all
    per-section counts are unchanged.'
  open_questions:
  - id: Q-RANGE
    question: 'Carried from c2 and not new: should the orchestrator derive validate
      diff ranges from the merge base at dispatch time? Four personas now guard against
      it through Expertise, but the dispatcher still does not.'
    blocking: false
  files_touched:
  - /Users/molchairuangutai/GitHub/harness/.claude/worktrees/harness/FEAT-2688-auto-rename-session/.harness/expertise/harness-qa.md
  - /Users/molchairuangutai/GitHub/harness/.claude/worktrees/harness/FEAT-2688-auto-rename-session/.harness/expertise/harness-code-reviewer.md
  - /Users/molchairuangutai/GitHub/harness/.claude/worktrees/harness/FEAT-2688-auto-rename-session/.harness/expertise/harness-security-reviewer.md
  - /Users/molchairuangutai/GitHub/harness/.claude/worktrees/harness/FEAT-2688-auto-rename-session/.harness/expertise/harness-ui-reviewer.md
  - /Users/molchairuangutai/GitHub/harness/.claude/worktrees/harness/FEAT-2688-auto-rename-session/.harness/expertise/harness-pm.md
  - /Users/molchairuangutai/GitHub/harness/.claude/worktrees/harness/FEAT-2688-auto-rename-session/.harness/harness/expertise/harness-pm.md
  - /Users/molchairuangutai/GitHub/harness/.claude/worktrees/harness/FEAT-2688-auto-rename-session/.harness/expertise/harness-validator-lead.md
  - /Users/molchairuangutai/GitHub/harness/.claude/worktrees/harness/FEAT-2688-auto-rename-session/.harness/harness/features/FEAT-2688-auto-rename-session/runs/distill-validator/state.yaml
  - /Users/molchairuangutai/GitHub/harness/.claude/worktrees/harness/FEAT-2688-auto-rename-session/.harness/harness/features/FEAT-2688-auto-rename-session/runs/distill-validator/digest.md
  expertise_update:
  - persona: harness-qa
    op: replace
    target: P-13
    section: Patterns
    entry: "WHEN a dispatch names a diff range DO confirm its base is an ancestor\
      \ of the pin and resolve matrix predicates over the full feature diff (merge-base..pin)\
      \ \u2014 a rebase between cycles drags main's files into a stale range, and\
      \ a fix-only delta can flip production-changed predicates false."
    why: Fix-cycle dispatch named both ranges from a pre-rebase pin that was no longer
      an ancestor; each carried ~158 main files. Broadens P-13's wrong-diff-object
      rule to the range's own validity without displacing a survivor (section full).
  - persona: harness-qa
    op: replace
    target: O-02
    section: Outcomes
    entry: "WHEN rating a finding's exposure DO settle vs_today against the feature's\
      \ base, not the prior cycle, first \u2014 a regression keeps normal severity\
      \ however contrived its trigger, since the discount needs contrived AND no_worse;\
      \ for a test-witness gap, rate the trigger as the routine edit hiding behind\
      \ it."
    why: I rated a residual contrived/low while recording it as a regression vs base
      (no_worse only vs the prior cycle); the lead kept med because the practicality
      discount requires no_worse. O-02's test-witness clause is kept.
  - persona: harness-code-reviewer
    op: drop
    target: P-05
    section: Patterns
    why: The removal-specific proof is less valuable at the cap; repository P-05 retains
      the exact full-revision sweep needed here.
  - persona: harness-code-reviewer
    op: add
    target: P-18
    section: Patterns
    entry: WHEN a fix-cycle dispatch names a prior pin DO check its ancestry before
      treating it as the fix base. After a rebase, derive the feature range from the
      current merge base and verify the rebased prior snapshot before using it to
      isolate the fix.
    why: The pre-rebase dispatch swept unrelated default-branch history into both
      ranges; the lead digest records both a current merge base and a verified rebased
      prior snapshot.
  - persona: harness-code-reviewer
    op: drop
    target: O-08
    section: Outcomes
    why: The exact-criterion check and consequence-based rating remain covered by
      the review protocol and O-06; the scope-routing decision is less redundant.
  - persona: harness-code-reviewer
    op: add
    target: O-13
    section: Outcomes
    entry: WHEN a change fails a requirement but follows a signed implementation constraint
      DO cite both clauses, rate the consequence independently, and ask which governs
      if the remedy would change signed scope. Keep that remedy out of routine must-fix
      work pending the ruling.
    why: Two validated defects followed signed trigger recipes; labeling the latter
      an ordinary must-fix left the lead to rediscover the scope conflict and re-route
      it.
  - persona: harness-security-reviewer
    op: replace
    target: P-17
    section: Patterns
    entry: WHEN an actor can spoof a status display or receipt-shaped message DO name
      who controls the trigger, what state changes, and whether any downstream verifier
      accepts it as proof of identity or approval. Rate the reachable consequence,
      not the authority the message claims.
    why: The explicit operator-only trigger and lack of authority effects made the
      spoof rating usable across review lenses. At cap, this recurrent boundary check
      displaces the narrower irreversibility reminder.
  - persona: harness-security-reviewer
    op: replace
    target: O-06
    section: Outcomes
    entry: WHEN a test claims independent guard coverage DO seek evidence it fails
      when each predicate is removed in isolation on each covered path. A surviving
      mutation is a substantive coverage gap when closure requires changing a behavioral
      test, not a demonstrated bypass; a record-only correction is form.
    why: Individual guard deletions survived a fixture that triggered both predicates;
      the required behavioral tests, not prose, closed the gap. This displaces the
      less actionable prior-review-history scope check.
  - persona: harness-ui-reviewer
    op: replace
    target: G-04
    section: Gotchas
    entry: "WHEN a pinned review range may cross a rebase DO verify its start is an\
      \ ancestor of the pin. If not, census from the target branch\u2019s merge base\
      \ with the pin, use the rebased predecessor for incremental review, and report\
      \ which apparent UI changes were inherited."
    why: The c2 ancestry correction removed two inherited HTML deletions from UI scope.
      This reusable scoping check displaces the narrower contract-self-description
      severity heuristic.
  - persona: harness-pm
    op: replace
    target: P-22
    section: Patterns
    entry: WHEN intent prescribes a mechanism for a criterion DO, authoring and grading,
      test each recipe condition against the criterion's words and your research both
      ways (unstated conditions; verbs like runs that substring matching approximates)
      with an input satisfying one only. Grade the words, report recipe status separately;
      escalate each divergence.
    why: 'Validate c2: I measured echoed create text renaming yet graded the ''neither
      trigger'' criterion met under the plan''s substring recipe; the reviewer''s
      literal ''runs'' reading failed it. P-22 fired only at authoring; the goal-check
      needs the same both-ways probe and separate statuses.'
  - persona: harness-pm
    op: replace
    target: O-02
    section: Outcomes
    entry: 'WHEN proving a gate''s behaviour across refs or running mutants DO work
      in git archives outside the tree (candidate overlaying only HEAD''s bin and
      tests), node_modules symlinked, HARNESS_PROJECT_DIR set to each: bash-write-guard
      refuses in-tree mutation, and archives vary only the code.'
    why: 'Validate c1: my in-tree mutation run was refused by bash-write-guard and
      produced no evidence; c2 ran 7 mutants in a /tmp git archive with node_modules
      symlinked and all ran. Widens the existing archive outcome to cover mutation.'
  - persona: harness-validator-lead
    op: replace
    target: P-11
    section: Patterns
    entry: "WHEN a dispatch hands down an equivalence, count or SHA relation you cannot\
      \ check without a shell \u2014 a prior pin's ancestry after a rebase included\
      \ \u2014 DO fold the measuring command into a member's step: a lead with no\
      \ shell either routes the measurement or publishes an assumption."
    why: I relayed pre-rebase diff ranges to a whole panel unchecked; the prior pin
      was no longer an ancestor, every reader paid to re-scope. Sharpens P-11 with
      its commonest instance, same length.
  - persona: harness-validator-lead
    op: replace
    target: G-09
    section: Gotchas
    entry: "WHEN a finding or a passing witness carries across cycles DO re-measure\
      \ it at the current pin, above all after a rebase \u2014 upstream commits can\
      \ fix the code under a finding or stop a named test reading the changed file;\
      \ carried records are pinned to their cycle."
    why: A rebase between cycles pulled a main commit that stopped a criterion's named
      test reading the feature file, so a carried passing witness went vacuous; G-09
      covered only carried findings.
  - persona: harness-validator-lead
    op: replace
    target: G-13
    section: Gotchas
    entry: "WHEN writing must-fix acceptance clauses DO give every class the finding's\
      \ summary names its own witness \u2014 fixture shape, mutant, observed effect\
      \ \u2014 or narrow the summary, and omit clauses you would not gate on: each\
      \ is read literally next cycle, and an unwitnessed named class returns as an\
      \ escalation."
    why: A must-fix summary named three input classes but its acceptance witnessed
      one; the fix met the acceptance and the unwitnessed classes came back next cycle
      as a blocking escalation.
  team: validate
  steps_run: 5
  cycles_used: 0
  members:
  - step: distill-qa
    persona: harness-qa
    verdict: PASS
    headline: "Replaced craft P-13 (ancestry check, then the matrix over merge-base..pin)\
      \ and O-02 (settle vs_today first). Gave reasons for rejecting C1, C2 and C4.\
      \ Counts P15\u219215 G15\u219215 O10\u219210 Open0\u21920"
    files_touched:
    - /Users/molchairuangutai/GitHub/harness/.claude/worktrees/harness/FEAT-2688-auto-rename-session/.harness/expertise/harness-qa.md
  - step: distill-code
    persona: harness-code-reviewer
    verdict: PASS
    headline: "Added craft P-18 (prior-pin ancestry) and O-13 (escalate remedies that\
      \ change signed scope), and dropped P-05 and O-08. Rejected C2 and C4. Counts\
      \ P15\u219215 G15\u219215 O10\u219210 Open0\u21920"
    files_touched:
    - /Users/molchairuangutai/GitHub/harness/.claude/worktrees/harness/FEAT-2688-auto-rename-session/.harness/expertise/harness-code-reviewer.md
  - step: distill-security
    persona: harness-security-reviewer
    verdict: PASS
    headline: "Replaced craft P-17 (rate a spoof by its reachable consequence) and\
      \ O-06 (a guard that survives isolated mutation is a substantive gap). Rejected\
      \ C3. Counts P15\u219215 G15\u219215 O10\u219210 Open0\u21920"
    files_touched:
    - /Users/molchairuangutai/GitHub/harness/.claude/worktrees/harness/FEAT-2688-auto-rename-session/.harness/expertise/harness-security-reviewer.md
  - step: distill-ui
    persona: harness-ui-reviewer
    verdict: PASS
    headline: "Replaced craft G-04 (check ancestry before attributing UI changes across\
      \ a rebase). Rejected C1 and C3 as already covered. Counts P15\u219215 G15\u2192\
      15 O10\u219210 Open0\u21920"
    files_touched:
    - /Users/molchairuangutai/GitHub/harness/.claude/worktrees/harness/FEAT-2688-auto-rename-session/.harness/expertise/harness-ui-reviewer.md
  - step: distill-goalcheck
    persona: harness-pm
    verdict: PASS
    headline: "Replaced craft P-22 (grade the criterion's own words; report recipe\
      \ status separately) and repository O-02 (run mutants out of tree). Explicit\
      \ dispositions given. Craft counts P15\u219215 G15\u219215 O10\u219210 Open0\u2192\
      0; repository P15\u219215 G15\u219215 O2\u21922 Open0\u21920"
    files_touched:
    - /Users/molchairuangutai/GitHub/harness/.claude/worktrees/harness/FEAT-2688-auto-rename-session/.harness/expertise/harness-pm.md
    - /Users/molchairuangutai/GitHub/harness/.claude/worktrees/harness/FEAT-2688-auto-rename-session/.harness/harness/expertise/harness-pm.md
  must_fix: []
  branch: none
  escalations: []
  adequacy_notes:
  - "Per-section counts before \u2192 after, from the expertise_apply results. Craft\
    \ for qa, code-reviewer, security-reviewer, ui-reviewer, pm and validator-lead:\
    \ Patterns 15\u219215, Gotchas 15\u219215, Outcomes 10\u219210, Open 0\u21920\
    \ in each file. Repository harness/harness-pm: P 15\u219215, G 15\u219215, O 2\u2192\
    2, Open 0\u21920. No other repository-tier file changed."
  - "Receipts under notes/: qa expertise-receipt-060eea82\u2026, code a249dc04\u2026\
    , security cb406863\u2026, ui a0b8a73b\u2026, pm de595c30\u2026, lead b9675db2\u2026\
    . I opened the code-reviewer receipt and its ops match that member's digest."
  - 'Sources: observations logs exist only for qa and pm, so code, security and ui
    distilled from their c1 and c2 review notes. pm''s log had already been distilled
    in runs/distill-product. pm was told this and applied only new goal-check lessons.'
  - The lead's first apply was refused with exit 14 because G-09 was 52 words. The
    condensed version was applied.
  - The steps were dispatched in one batch and recorded with mutates_repo false. Members
    write only their own per-persona files through the locked expertise_apply, and
    none edits source.
  - This run reviewed no diff and ran no suite.
  sc_status: []
  needs_approval: false
  severity_max: none
  matrix_ok: n/a
  coverage_gaps: []
  findings: []
  readers: []
```
