# FEAT-2688 validate c1 — ESCALATE (FAIL underneath) at 453f31d6

**BLUF.** The matrix is green and SC-01, SC-02 and SC-04 truly failed at base 36ee67e5, but the rename trigger is wrong in both directions.
It **over-fires** on a read-only `feature-worktree.py path --id …-create…` lookup, which is a regression. It **under-fires** on a completed
signature in two cases: when the quoted plan path holds a space, and when a later `gh-sync` in the documented wrapper exits non-zero.
The tests also never isolate two of SC-03's six guards. Three items are fixable inside T-01's files (must_fix). One gating item (G1)
cannot be fixed without departing from T-01's **signed** intent recipe, so it goes to the operator. That is why the verdict is ESCALATE.

Reviewed `36ee67e5..453f31d6`. Lead source check: I read `.omp/extensions/harness-hooks.ts` `sessionRenameLabel` and the
`tool_result` rename branch in the worktree. It matches the reviewer's line citations. `.omp/commands/harness-plan.md` shows that the
signature transaction prints RESUME and then runs `gh-sync.py open/status`.

## Ranked findings (deduplicated)

| # | Sev | Kind | Raised by | Finding | Route |
|---|---|---|---|---|---|
| G1 | high | substance | code | A signature that printed an authentic `RESUME:` line is dropped when a later wrapper step exits non-zero, because the handler gates on `details.exitCode` before it parses. BRIEF SC-02 does not condition the rename on exit status, and SC-03 names exit status only for *create*. T-01's signed intent applies the exit gate to both triggers, and the code follows the intent. plausible / no_worse / chance. | **ESCALATE**: BRIEF vs signed intent (G-06) |
| M1 | high→med | substance | code (high), security (low, spoof class) | `/\bcreate\b/` matches anywhere in the command, including the slug `…-worktree-create` of a read-only `path` lookup and an `echo`/`printf` of a trigger. Base never renames. plausible / regression / user. Severity reconciled to med: the label is cosmetic, host-only and self-correcting, and security rated the same class low. It is kept in must_fix because it is a regression against the operator line and the fix is cheap and within intent ("the word create" read as the subcommand). | must_fix |
| M2 | high | substance | code | The `--file` extractor `[^\s"']+` truncates a quoted path containing a space, so a valid signature silently keeps the old label. plausible / no_worse / user. The intent says "optionally quoted", so the fix is within intent. | must_fix |
| M3 | med | substance | code (substance), qa F-1, pm SC-03 partial; security (form, low) | SC-03's non-Main-id and parent-id guards are not individually bound. The only child fixture sets both. QA's mutation run shows each one-clause drop stays GREEN. | must_fix: add id≠Main/no-parent and id=Main/with-parent rows |
| A1 | med | substance | code (med), security F-1 (low) | `create … \|\| true` hides a refusal (exit 3), so the result is a success and the hook renames. Security adds that receipt-shaped output under a successful Main wrapper can set `· build`. Reconciled to med and advisory: the main session controls the trigger, the consequence is presentation only, and it cannot sign anything (security). | advisory |
| A2 | med | substance | code | `child.kill()` sends TERM and resolves at once, so a TERM-ignoring herdr can outlive the 5 s budget and rename late. contrived / regression / chance, so it is at most med under the practicality rule. | advisory |
| A3 | low | substance | qa F-2, pm | The 5 s kill timer has no test, and no SC names it. | advisory |
| F1 | med | form | code F7, qa F-3, pm Q-1, security | A negative criterion cannot fail at base, so the BRIEF's fail-first rule cannot be met for SC-03. QA's mutation evidence covers 4 of 6 legs, and M3 closes the other 2. The remedy is to amend the signed BRIEF text so SC-03 sits with SC-05–SC-07. | open question (operator) |

## Fix order

The G1 ruling comes first, because it decides whether the exit gate moves to create-only. Then M1 and M2, both in `sessionRenameLabel`, and
each needs a discriminating test per leg:

- a `path --id FEAT-1-worktree-create` lookup does not rename
- a quoted spaced `--file` renames
- if G1 is ruled BRIEF-wins: RESUME plus `exitCode: 1` renames on sign, and `exitCode: 3` still blocks create

Then M3, the two isolated fixture rows. The acceptance check is that every SC-01..SC-05 predicate still rejects what it rejected before.

## Adequacy

- QA's receipts (`qa/manifest-unit.json`, `qa/manifest-integration.json`) were green on this host and are not CI evidence. Typecheck exit 0 was confirmed by both qa and pm.
- The suite covers the happy path well. It had no negative case for non-create `feature-worktree.py` subcommands and none for quoted paths with spaces, and M1 and M2 sit in exactly those gaps.
- Code review stopped at stage 1, so the quality review is still owed in the fix cycle.
- pm's own mutation run was refused by bash-write-guard. QA ran the mutants, so the evidence is persona-bound to qa (`notes/qa-c1-mutants.md`).
- ui self-scoped out with a 13-path census, which is accepted.

## Open questions

- Q-G1 (blocking): SC-02 (rename on RESUME, with no exit condition) conflicts with T-01's signed intent (exit gate on both triggers). Which governs? Recommendation: the BRIEF. Gate exit status on create only, and treat the RESUME line as the sign success signal, as plan research already argued.
- Q-F1 (non-blocking): amend BRIEF so SC-03 is mutation-evidenced alongside SC-05–SC-07?
- Q-QA2 (non-blocking, harness): qa's validate note path `notes/review-harness-qa-c<N>.md` (validate.yaml) vs artifact-paths.md `notes/qa-*.md`.

```yaml
VERDICT: ESCALATE
DIGEST:
  headline: 'FEAT-2688 at 453f31d6: tests are green and SC-01/02/04 truly failed first,
    but the trigger fires on a read-only worktree lookup (regression) and misses real
    signatures (paths with spaces; a later gh-sync exiting non-zero). The fix for
    the gh-sync case conflicts with T-01''s signed intent, so it goes to the operator;
    3 must_fix stay inside T-01.'
  open_questions:
  - id: Q-G1
    question: 'BRIEF SC-02 renames on a RESUME line with no exit condition (SC-03
      blocks on exit status only for create), but T-01''s signed intent applies the
      details.exitCode gate to both triggers. With the documented harness-plan wrapper,
      a signature that succeeds is then dropped when a later gh-sync.py step exits
      non-zero. Which governs? Lead recommendation: the BRIEF. Gate exit status on
      create only and use the RESUME line as the sign success signal. This needs an
      intent amendment or an explicit ruling before the fix cycle applies it.'
    blocking: true
  - id: Q-F1
    question: A negative criterion cannot fail at base, so SC-03 can never meet the
      BRIEF's fail-first rule. Amend the BRIEF so SC-03 is shown by mutation, like
      SC-05 to SC-07? QA's mutants cover 4 of 6 legs today; must_fix M3 closes the
      other 2.
    blocking: false
  - id: Q-QA2
    question: 'Harness path inconsistency: validate.yaml names qa''s note notes/review-harness-qa-c<N>.md,
      but artifact-paths.md assigns qa notes/qa-*.md. The write was allowed. Reconcile
      one of the two?'
    blocking: false
  files_touched:
  - .harness/harness/features/FEAT-2688-auto-rename-session/runs/2026-11-28-02-validate-validator/state.yaml
  - .harness/harness/features/FEAT-2688-auto-rename-session/runs/2026-11-28-02-validate-validator/digest.md
  - .harness/harness/features/FEAT-2688-auto-rename-session/runs/2026-11-28-02-validate-validator/qa/manifest-unit.json
  - .harness/harness/features/FEAT-2688-auto-rename-session/runs/2026-11-28-02-validate-validator/qa/manifest-integration.json
  - .harness/harness/features/FEAT-2688-auto-rename-session/notes/review-harness-qa-c1.md
  - .harness/harness/features/FEAT-2688-auto-rename-session/notes/qa-c1-runner-unit.md
  - .harness/harness/features/FEAT-2688-auto-rename-session/notes/qa-c1-runner-integration.md
  - .harness/harness/features/FEAT-2688-auto-rename-session/notes/qa-c1-mutants.md
  - .harness/harness/features/FEAT-2688-auto-rename-session/notes/qa-c1-mutants-driver.md
  - .harness/harness/features/FEAT-2688-auto-rename-session/notes/qa-c1-failfirst-repro.md
  - .harness/harness/features/FEAT-2688-auto-rename-session/notes/qa-c1-typecheck.md
  - .harness/harness/features/FEAT-2688-auto-rename-session/notes/review-harness-code-reviewer-c1.md
  - .harness/harness/features/FEAT-2688-auto-rename-session/notes/review-harness-security-reviewer-c1.md
  - .harness/harness/features/FEAT-2688-auto-rename-session/notes/review-harness-ui-reviewer-c1.md
  - .harness/harness/features/FEAT-2688-auto-rename-session/notes/research-FEAT-2688-auto-rename-session-goalcheck-validate-c1.md
  - .harness/harness/features/FEAT-2688-auto-rename-session/observations/harness-qa.md
  - .harness/harness/features/FEAT-2688-auto-rename-session/observations/harness-pm.md
  expertise_update: []
  team: validate
  steps_run: 5
  cycles_used: 0
  members:
  - step: qa
    persona: harness-qa
    verdict: PASS
    headline: Matrix green (unit and integration receipts, typecheck 0). SC-01/02/04
      fail at base. SC-05 to SC-07 caught by mutation. 4 of 6 SC-03 legs caught; the
      non-Main-id and parent-id legs each survive a one-line drop
    files_touched:
    - .harness/harness/features/FEAT-2688-auto-rename-session/runs/2026-11-28-02-validate-validator/qa/manifest-unit.json
    - .harness/harness/features/FEAT-2688-auto-rename-session/runs/2026-11-28-02-validate-validator/qa/manifest-integration.json
    - .harness/harness/features/FEAT-2688-auto-rename-session/notes/review-harness-qa-c1.md
    - .harness/harness/features/FEAT-2688-auto-rename-session/notes/qa-c1-mutants.md
    - .harness/harness/features/FEAT-2688-auto-rename-session/notes/qa-c1-failfirst-repro.md
  - step: code
    persona: harness-code-reviewer
    verdict: FAIL
    headline: 'Spec compliance fails: the rename fires on read-only lookups and misses
      completed signatures. Quality stage not started'
    files_touched:
    - .harness/harness/features/FEAT-2688-auto-rename-session/notes/review-harness-code-reviewer-c1.md
  - step: security
    persona: harness-security-reviewer
    verdict: PASS
    headline: Main-session output can mislabel the title and tab, but cannot forge
      approval or impersonate Main
    files_touched:
    - .harness/harness/features/FEAT-2688-auto-rename-session/notes/review-harness-security-reviewer-c1.md
  - step: ui
    persona: harness-ui-reviewer
    verdict: PASS
    headline: 'Out of scope: 13-path census shows no visual or DESIGN.md surface;
      SC-08 pending operator UAT'
    files_touched:
    - .harness/harness/features/FEAT-2688-auto-rename-session/notes/review-harness-ui-reviewer-c1.md
  - step: goalcheck
    persona: harness-pm
    verdict: FAIL
    headline: 'Both perspectives partial: SC-03 identity legs not tested separately
      and SC-03 cannot fail first; SC-08 pending-uat'
    files_touched:
    - .harness/harness/features/FEAT-2688-auto-rename-session/notes/research-FEAT-2688-auto-rename-session-goalcheck-validate-c1.md
  must_fix:
  - "M1 T-01 (code, security; med after reconciliation, regression): sessionRenameLabel\
    \ matches /\\bcreate\\b/ anywhere in the command, so `feature-worktree.py path\
    \ --id FEAT-N-\u2026-create\u2026` or an echo/printf of a trigger renames the\
    \ session and tab. Match create as the feature-worktree.py subcommand. Add a test\
    \ that a path lookup with a create-word slug does not rename."
  - 'M2 T-01 (code, high): the --file/--id extractor `[^\s"'']+` cuts a quoted value
    at its first space, so a valid signature whose plan path contains a space leaves
    the old label. Keep the full quoted value. Add a test with a quoted spaced --file
    that renames to the build label.'
  - 'M3 T-01 (code, qa, pm; med): SC-03''s non-Main-id and parent-id guards are not
    separately bound, because the only child fixture sets both. Add rows (a) id child-1
    with no parent and (b) id Main with a parent. Each must turn red when only its
    own clause is dropped, and every existing SC-01..SC-05 predicate must still reject
    what it rejected before.'
  branch: feat/FEAT-2688-auto-rename-session
  escalations:
  - id: G1
    raised_by: harness-code-reviewer
    question: A signature whose output carries an authentic RESUME line is dropped
      when a later gh-sync step in the documented wrapper exits non-zero (details.exitCode
      gate at the tool_result rename branch). BRIEF SC-02 requires the rename; T-01's
      signed intent applies the exit gate to both triggers. Which governs?
    domain: signed scope (BRIEF vs plan.yaml T-01 intent)
    routed_to: operator via orchestrator
    resolution: 'open; lead recommends BRIEF wins: gate exit status on create only,
      with a test that RESUME plus exitCode 1 renames on sign and exitCode 3 still
      blocks create'
    decided_by: pending operator
    recorded_as: runs/2026-11-28-02-validate-validator/digest.md#G1
  adequacy_notes:
  - 'Receipts are from this host''s interpreter and are not CI evidence: qa/manifest-unit.json
    and qa/manifest-integration.json are green, and typecheck exit 0 was confirmed
    by both qa and pm.'
  - 'Fail-first is real for SC-01, SC-02 and SC-04: 6 natural reds against base 36ee67e5,
    reproduced by qa. SC-03 can only be shown by mutation; SC-05 to SC-07 were shown
    by mutation.'
  - The happy path is well covered. There is no negative case for non-create feature-worktree.py
    subcommands and no case for a quoted path with a space; M1 and M2 sit exactly
    in those gaps.
  - Code review stopped at stage 1, so the stage-2 quality review is still owed at
    the fix tip.
  - pm's mutation run was refused by bash-write-guard. The SC-03 per-leg mutation
    evidence comes from qa only (notes/qa-c1-mutants.md).
  - 'Lead read the rename code in the worktree (sessionRenameLabel and the tool_result
    branch) and .omp/commands/harness-plan.md. They match the reviewer''s M1, M2 and
    G1 citations: the wrapper prints RESUME and then runs gh-sync.py open/status.'
  - 'needs_approval: the operator must rule on G1 (does BRIEF SC-02 or T-01''s signed
    intent govern the exit gate on the sign trigger).'
  - 'Advisory, not gating: A1 (create || true masking a refusal, and receipt-shaped
    output setting the build label; med, presentation only), A2 (herdr that ignores
    TERM can outlive the 5 s budget; contrived/regression/chance, med), A3 (5 s timer
    untested; low).'
  sc_status:
  - id: SC-01
    verdict: met
    method: automated
    evidence: tests/unit/omp-hooks.test.ts:4613 was red at base and is green at the
      pin. Over-firing on non-create commands is tracked as M1.
  - id: SC-02
    verdict: partial
    method: automated
    evidence: :4622 and :4634 were red at base and are green at the pin. A quoted
      --file with a space misses (M2). RESUME followed by a non-zero exit from a later
      wrapper step misses (G1, escalated).
  - id: SC-03
    verdict: partial
    method: automated
    evidence: :4643 has no natural red at base. Mutation turns red for the exitCode,
      isError, RESUME and persona legs; the non-Main-id and parent-id legs each stay
      green (M3; qa notes/qa-c1-mutants.md).
  - id: SC-04
    verdict: met
    method: automated
    evidence: :4661, :4669 and :4678 were red at base and are green at the pin. The
      5 s kill timer is untested (A3).
  - id: SC-05
    verdict: met
    method: automated
    evidence: :4696 is green, and the mutants (always-return, non-trigger label, dropped
      policy early return) each turn it red (qa).
  - id: SC-06
    verdict: met
    method: automated
    evidence: bun run typecheck exits 0 at the pin (qa, pm). A TS2345 mutant gives
      exit 1.
  - id: SC-07
    verdict: met
    method: automated
    evidence: test-check-omp-port.py passes 39/39 with exit 0. Changing pi.events.on
      to pi.on gives exit 1 (qa).
  - id: SC-08
    verdict: pending-uat
    method: uat
    evidence: Needs the operator in a live omp + Herdr session.
  needs_approval: true
  severity_max: high
  matrix_ok: true
  coverage_gaps:
  - 'SC-03: the non-Main-id and parent-id legs are not individually bound (M3)'
  - No negative test for non-create feature-worktree.py subcommands whose arguments
    contain the word create (M1)
  - No test for a quoted --file or --id value that contains a space (M2)
  - No test for sign-approval with a RESUME line and a non-zero wrapper exit (G1)
  - The herdr 5 s kill budget is untested (A3)
  findings:
  - exposure:
      trigger: plausible
      vs_today: no_worse
      control: chance
    kind: substance
    scope: none
    severity: high
    reader: code-reviewer
    summary: 'G1 T-01: when a later wrapper step exits non-zero, the exitCode gate
      drops a signature that printed an authentic RESUME line'
    why: The harness-plan.md transaction prints RESUME and then runs gh-sync.py open/status.
      SC-02 does not condition the rename on exit status, but signed T-01 intent gates
      both triggers on exit status. Escalated because the remedy departs from signed
      intent (G-06).
  - exposure:
      trigger: plausible
      vs_today: regression
      control: user
    kind: substance
    scope: none
    severity: med
    reader: code-reviewer; security-reviewer
    summary: 'M1 T-01: /\bcreate\b/ anywhere in the command renames on read-only path
      lookups and on echoed triggers'
    why: 'Reconciled to med from code''s high and security''s low: the label is cosmetic,
      host-only and self-correcting. Kept in must_fix because it is a regression against
      the operator line and the fix is cheap and within intent.'
  - exposure:
      trigger: plausible
      vs_today: no_worse
      control: user
    kind: substance
    scope: none
    severity: high
    reader: code-reviewer
    summary: 'M2 T-01: a quoted --file containing a space is truncated, so a valid
      signature does not rename'
    why: The extractor [^\s"']+ stops at whitespace even inside quotes (harness-hooks.ts
      sessionRenameLabel). Intent allows quoted values, so the fix is within T-01.
  - exposure:
      trigger: routine
      vs_today: no_worse
      control: harness
    kind: substance
    scope: none
    severity: med
    reader: code-reviewer; qa; pm; security-reviewer (rated it form/low)
    summary: 'M3 T-01: SC-03''s non-Main-id and parent-id guards lack independent
      tests'
    why: The only child fixture sets both a non-Main id and a parent, and qa's one-clause
      mutants of either guard stay green. Security classified this form/low; kept
      as code's substance per the readers who measured it by mutation.
  - exposure:
      trigger: plausible
      vs_today: regression
      control: user
    kind: substance
    scope: none
    severity: med
    reader: code-reviewer; security-reviewer
    summary: 'A1 T-01: create || true masks a refusal, and receipt-shaped output can
      set the build label'
    why: 'Reconciled to med and advisory from code''s med and security''s low: the
      main session controls the trigger, the effect is presentation only, and it cannot
      sign or impersonate Main.'
  - exposure:
      trigger: contrived
      vs_today: regression
      control: chance
    kind: substance
    scope: none
    severity: med
    reader: code-reviewer
    summary: 'A2 T-01: child.kill() TERM plus immediate resolve lets a TERM-ignoring
      herdr outlive the 5 s budget'
    why: Contrived and not adversary-controlled, so at most med and advisory under
      the practicality rule; the hook's wait is still bounded.
  - exposure:
      trigger: routine
      vs_today: no_worse
      control: harness
    kind: substance
    scope: none
    severity: low
    reader: qa; pm
    summary: 'A3 T-01: the herdr 5 s kill timer has no test'
    why: The plan intent names the budget but no SC does; advisory.
  - exposure:
      trigger: routine
      vs_today: no_worse
      control: harness
    kind: form
    scope: none
    severity: med
    reader: code-reviewer; qa; pm
    summary: 'F1 T-01: SC-03 has no fail-first red, and a negative criterion cannot
      produce one'
    why: The BRIEF's letter does not exempt SC-03. The remedy amends signed BRIEF
      text, so it is routed as open question Q-F1, not must_fix.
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
artifact: /Users/molchairuangutai/GitHub/harness/.claude/worktrees/harness/FEAT-2688-auto-rename-session/.harness/harness/features/FEAT-2688-auto-rename-session/runs/2026-11-28-02-validate-validator/digest.md
```
