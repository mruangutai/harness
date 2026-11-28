# FEAT-2688 validate c2: ESCALATE at b8a91e85 (one residual needs a scope ruling; nothing else gates)

**BLUF.** The fix closes the four c1 items at the pin. G1, M2 and M3 are closed by execution (code reviewer, the raiser) and each
is pinned by a mutant that turns a test red (qa, pm). M1's must_fix acceptance (create anchored as the subcommand, plus a path-lookup
test) is met. The matrix is green: unit 285/285, integration 94/94, typecheck 0, with receipts in `qa/`. One residual remains:
**echoed or printed trigger text still renames** (code reviewer, executed). The code reviewer calls it must_fix at med. I rate it
med and non-gating, and its remedy goes beyond T-01's signed trigger recipe, so I escalate both ratings rather than reconcile them
(P-04, G-06). SC-08 is pending operator UAT.

Reviewed pin: `b8a91e85`. **Range correction (form, lead's own dispatch error).** The branch was rebased onto main `f0218da7` after
c1, so 453f31d6 is not an ancestor of the pin. The dispatch ranges `36ee67e5..b8a91e85` and `453f31d6..b8a91e85` therefore carried
roughly 440 main-branch paths. The true feature diff is `f0218da7..b8a91e85` (2 product files plus feature records) and the true
fix diff is `d970aae4..b8a91e85`, where d970aae4 is the rebased c1 commit with byte-identical hooks and test blobs (qa). Every reader
detected this and re-scoped on its own: code reviewed `f0218da7..b8a91e85`, ui ran a 32-path census, security used the merge base,
and qa used both. `harness-hooks.ts` has the same md5 at 36ee67e5 and f0218da7 (qa), so the BRIEF's base copy still holds.

## Ranked findings

| # | Sev | Kind | Raised by | Finding | Route |
|---|---|---|---|---|---|
| R1 | med (code med; qa low; security low) | substance | code, qa F-1, security | **M1 residual.** `echo 'python3 feature-worktree.py create --id FEAT-1-x'` with exit 0 sets `· plan`. `printf` of a sign command plus a `RESUME:` line sets `· build`, and since the Q-G1 ruling it does so even after a failing final step. A compound `path --id A && create --id B` picks A's `--id`. Exposure: plausible (code) or contrived (qa) / regression vs base / user. | **ESCALATE**: see below |
| A4 | low | substance | code (stage 2) | The only `isError` fixture uses create. A mutant that moves the `isError` check into the create-only branch keeps the tests green, while an errored signature carrying RESUME would rename. The code at the pin is correct (executed). Cheap test, inside T-01's files. | advisory |
| F2 | low | form | qa F-2 | SC-07's descriptive clause ("runs check-omp-port.py over the real harness-hooks.ts") is false at the pin. Main's 008a2828 (#2698), merged by the rebase, removed that script's hook-file checks. A lifecycle-marker mutant stays GREEN in the port test and turns 3 omp-hooks.test.ts lifecycle tests RED. SC-07's "still passes" clause is met. Not this feature's defect. | open question (non-blocking) |
| A1-A3 | med/med/low | substance | c1 | Unchanged by the fix: `renameSession` and the herdr timer are untouched in `d970aae4..b8a91e85` (qa, code). | advisory, carried |

**R1 assessment.** The defect is real and executed. It regresses against base, where a non-trigger bash never renames (SC-05). It is
not a gate failure, for three reasons. The consequence is a cosmetic, host-only label that the next real trigger corrects. Only the
main session controls the trigger. Security rates the class low because it cannot alter approval or confer identity.

The remedy also exceeds the signed recipe. T-01's amended intent defines the sign trigger as "command **contains** `plan-merge.py`
and `sign-approval`" and the create trigger as `feature-worktree.py` followed directly by `create`. An echoed or printed line
satisfies both definitions, so the code complies with the intent. The BRIEF, by contrast, says the command "runs" the trigger
(SC-02) and that a command "neither trigger" returns undefined (SC-05). Recognizing an invocation rather than data needs shell-level
parsing that no clause of T-01 authorizes. That is the same BRIEF-vs-intent shape as G1, so no fix cycle can apply it without a
ruling (G-06).

**c1 record (O-04).** The c1 M1 summary named echo/printf, but its acceptance clause witnessed only the path lookup. That acceptance
is met. The echo/printf leg was never in the acceptance and is not newly introduced; it is the same behaviour as at 453f31d6 (qa probe).

## Adequacy

- Receipts (`qa/manifest-unit.json`, `qa/manifest-integration.json`, tested_commit = pin, runner_exit 0) come from this host and are not CI evidence (G-03).
- Fail-first: base 36ee67e5 gives 7 natural reds (SC-01/02/04). The fix's new tests give 2 reds at c1 source, matching `notes/fail-first-fix-c1.log`. SC-03 and SC-05 to SC-07 are shown by mutation: 14 mutants, none green in its own SC test. The M2 leg of :4680 is shown by mutant only, because that test stops at its G1 assertion against c1 source.
- Sibling preservation probe across 453f31d6 and b8a91e85: unquoted, `=` and quoted `--file`, plain and `--id=` create, quoted script path, exit-3 create, missing RESUME and uppercase slug all give the same result at both. Only the three intended classes changed (qa).
- Stage-2 quality review, owed from c1, ran at the pin (code). Its only quality finding is A4. Herdr argv carries no shell; notices append one line with no isError.
- pm produced its own mutation evidence this cycle (7 mutants), so SC-03 is no longer qa-only.
- SC-07's integration test can no longer fail on this file. The marker guard now lives in the unit kind (F2).
- ui self-scoped out on a measured 32-path census. The two HTML deletions are inherited from main. Accepted (O-03).

## Open questions

- **Q-R1 (blocking).** Echoed or printed trigger text renames the session and tab (R1). (a) Accept it as advisory and ship, with T-01's substring recipe standing. This is the lead's recommendation: cosmetic, self-correcting, Main-only, security low. (b) Amend T-01's intent so the trigger must be an invocation, not data (the code reviewer's must_fix), then run one more fix cycle. The remedy keeps the documented `approval_receipt="$( … )"` wrapper and adds non-invocation negative tests.
- Q-F2 (non-blocking). Re-point SC-07's evidence to the omp-hooks.test.ts lifecycle tests, or accept the literal "still passes"? (qa Q-C2-1)
- Q-RANGE (non-blocking, harness). The validate dispatch carried pre-rebase ranges. Should the orchestrator derive the feature range from the merge base at dispatch time? (qa Q-C2-2)

```yaml
VERDICT: ESCALATE
artifact: /Users/molchairuangutai/GitHub/harness/.claude/worktrees/harness/FEAT-2688-auto-rename-session/.harness/harness/features/FEAT-2688-auto-rename-session/runs/2026-11-28-03-validate-validator/digest.md
DIGEST:
  headline: 'FEAT-2688 at b8a91e85: fix closes G1/M2/M3 (executed by raiser, each
    pinned by a red mutant) and M1''s acceptance; matrix green (unit 285/285, integration
    94/94, typecheck 0). One residual needs a scope ruling: echoed/printed trigger
    text still renames (code: must_fix med; lead: med non-gating, remedy exceeds T-01''s
    signed substring recipe). SC-08 pending UAT.'
  open_questions:
  - id: Q-R1
    question: "Echo or printf of trigger text (e.g. `echo 'python3 feature-worktree.py\
      \ create --id FEAT-1-x'`, or printf of a sign command plus `RESUME:`) renames\
      \ the session and Herdr tab at b8a91e85; base never did (SC-05 regression).\
      \ T-01's amended intent defines triggers by substring ('command contains plan-merge.py\
      \ and sign-approval'; 'feature-worktree.py' followed by create), which the code\
      \ meets; BRIEF SC-02/SC-05 say the command 'runs' a trigger. (a) Accept as advisory\
      \ and ship \u2014 lead recommendation: cosmetic, host-only, self-correcting\
      \ on the next real trigger, Main-only, security rates low. (b) Amend T-01 intent\
      \ to require invocation (not data) recognition, keeping the documented approval_receipt\
      \ wrapper, and run one more fix cycle \u2014 code reviewer's must_fix. Which?"
    blocking: true
  - id: Q-F2
    question: Since main 008a2828 (#2698), merged by the rebase, test-check-omp-port.py
      no longer reads harness-hooks.ts, so SC-07's named test cannot fail on this
      file (lifecycle mutant green there, red in 3 omp-hooks.test.ts tests). Re-point
      SC-07 evidence to those unit tests, or accept the literal 'still passes' clause?
    blocking: false
  - id: Q-RANGE
    question: 'Harness: the validate dispatch carried pre-rebase diff ranges (36ee67e5..pin,
      453f31d6..pin, ~440 main paths each); the true feature range is f0218da7..b8a91e85.
      Should the orchestrator derive the feature range from the merge base at dispatch
      time?'
    blocking: false
  files_touched:
  - .harness/harness/features/FEAT-2688-auto-rename-session/runs/2026-11-28-03-validate-validator/state.yaml
  - .harness/harness/features/FEAT-2688-auto-rename-session/runs/2026-11-28-03-validate-validator/qa/manifest-unit.json
  - .harness/harness/features/FEAT-2688-auto-rename-session/runs/2026-11-28-03-validate-validator/qa/manifest-integration.json
  - .harness/harness/features/FEAT-2688-auto-rename-session/notes/review-harness-qa-c2.md
  - .harness/harness/features/FEAT-2688-auto-rename-session/notes/qa-c2-runner-unit.md
  - .harness/harness/features/FEAT-2688-auto-rename-session/notes/qa-c2-runner-integration.md
  - .harness/harness/features/FEAT-2688-auto-rename-session/notes/qa-c2-failfirst-repro.md
  - .harness/harness/features/FEAT-2688-auto-rename-session/notes/qa-c2-mutants.md
  - .harness/harness/features/FEAT-2688-auto-rename-session/notes/qa-c2-sc07-control.md
  - .harness/harness/features/FEAT-2688-auto-rename-session/notes/qa-c2-driver-and-probe.md
  - .harness/harness/features/FEAT-2688-auto-rename-session/notes/review-harness-code-reviewer-c2.md
  - .harness/harness/features/FEAT-2688-auto-rename-session/notes/review-harness-security-reviewer-c2.md
  - .harness/harness/features/FEAT-2688-auto-rename-session/notes/review-harness-ui-reviewer-c2.md
  - .harness/harness/features/FEAT-2688-auto-rename-session/notes/research-FEAT-2688-auto-rename-session-goalcheck-validate-c2.md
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
    headline: Matrix green at pin (unit 285/285, integration 94/94, typecheck 0, receipts
      written); all 6 SC-03 guards plus M1, M2, G1 (both directions) redden under
      one-clause mutants; fix tests red at c1 source; F-1 echo residual, F-2 SC-07
      test no longer reads hooks file
    files_touched:
    - .harness/harness/features/FEAT-2688-auto-rename-session/runs/2026-11-28-03-validate-validator/qa/manifest-unit.json
    - .harness/harness/features/FEAT-2688-auto-rename-session/runs/2026-11-28-03-validate-validator/qa/manifest-integration.json
    - .harness/harness/features/FEAT-2688-auto-rename-session/notes/review-harness-qa-c2.md
    - .harness/harness/features/FEAT-2688-auto-rename-session/notes/qa-c2-runner-unit.md
    - .harness/harness/features/FEAT-2688-auto-rename-session/notes/qa-c2-runner-integration.md
    - .harness/harness/features/FEAT-2688-auto-rename-session/notes/qa-c2-failfirst-repro.md
    - .harness/harness/features/FEAT-2688-auto-rename-session/notes/qa-c2-mutants.md
    - .harness/harness/features/FEAT-2688-auto-rename-session/notes/qa-c2-sc07-control.md
    - .harness/harness/features/FEAT-2688-auto-rename-session/notes/qa-c2-driver-and-probe.md
    - .harness/harness/features/FEAT-2688-auto-rename-session/observations/harness-qa.md
  - step: code
    persona: harness-code-reviewer
    verdict: FAIL
    headline: 'G1, M2, M3 closed (executed); M1 partial: echo/printf of trigger text
      still renames; stage-2 quality ran, one low test-coverage finding'
    files_touched:
    - .harness/harness/features/FEAT-2688-auto-rename-session/notes/review-harness-code-reviewer-c2.md
  - step: security
    persona: harness-security-reviewer
    verdict: PASS
    headline: 'No new finding: quoted paths stay out of Herdr argv as separate elements;
      c1 Main-only presentation spoofing remains low'
    files_touched:
    - .harness/harness/features/FEAT-2688-auto-rename-session/notes/review-harness-security-reviewer-c2.md
  - step: ui
    persona: harness-ui-reviewer
    verdict: PASS
    headline: Out of scope on a measured 32-path feature census (no renderer); HTML
      deletions in the dispatch range are inherited from main; SC-08 pending UAT
    files_touched:
    - .harness/harness/features/FEAT-2688-auto-rename-session/notes/review-harness-ui-reviewer-c2.md
  - step: goalcheck
    persona: harness-pm
    verdict: PASS
    headline: Code maintainer pass; operator partial only on SC-08 pending UAT; 7
      own mutants each kill a c1 finding; intent amendment matches ruling and code
      matches amended intent; DEC-174 keep
    files_touched:
    - .harness/harness/features/FEAT-2688-auto-rename-session/notes/research-FEAT-2688-auto-rename-session-goalcheck-validate-c2.md
    - .harness/harness/features/FEAT-2688-auto-rename-session/observations/harness-pm.md
  must_fix: []
  branch: feat/FEAT-2688-auto-rename-session
  escalations:
  - id: R1
    raised_by: harness-code-reviewer
    question: 'Echoed/printed trigger text renames session and tab (SC-05 regression
      vs base). Reader: must_fix med. Lead: med, non-gating, and the remedy (invocation
      vs data recognition) exceeds T-01''s signed substring trigger recipe, so no
      fix cycle may apply it without an intent amendment. Accept as advisory, or amend
      intent and fix?'
    domain: signed scope (BRIEF 'runs' vs plan.yaml T-01 'contains' recipe)
    routed_to: operator via orchestrator
    resolution: open; lead recommends accept as advisory and ship (cosmetic, self-correcting,
      Main-only, security low)
    decided_by: pending operator
    recorded_as: runs/2026-11-28-03-validate-validator/digest.md#R1
  adequacy_notes:
  - Receipts qa/manifest-unit.json and qa/manifest-integration.json (tested_commit
    b8a91e85, runner_exit 0) are this host's interpreter, not CI evidence.
  - 'Fail-first: 7 natural reds at base 36ee67e5 (SC-01/02/04); the fix''s 2 new tests
    red at c1 source 453f31d6, matching notes/fail-first-fix-c1.log; SC-03 and SC-05..07
    by mutation (14 qa mutants, none green in its own SC test; pm adds 7). The M2
    leg of :4680 is mutant-only evidence.'
  - 'Sibling preservation probe 453f31d6 vs b8a91e85: unquoted, = and quoted --file,
    plain and --id= create, quoted script, exit-3 create, missing RESUME, uppercase
    slug unchanged; only the three intended classes changed.'
  - 'Stage-2 quality review owed from c1 ran at the pin: only finding A4 (low, sign-path
    isError leg not independently bound; code correct, executed). Advisory, cheap
    test inside T-01 files.'
  - 'Range correction: dispatch ranges were pre-rebase; true feature diff f0218da7..b8a91e85,
    true fix diff d970aae4..b8a91e85; every reader re-scoped itself; hooks base md5
    identical at 36ee67e5 and f0218da7.'
  - 'c1 record (O-04): c1 M1 summary named echo/printf but its acceptance witnessed
    only the path lookup; that acceptance is met; the echo/printf behaviour is unchanged
    since 453f31d6, not newly introduced.'
  - 'SC-07 met on its ''still passes'' clause only; its named integration test no
    longer reads harness-hooks.ts after main #2698 (F2); the marker guard now lives
    in the unit kind.'
  - Advisories A1-A3 from c1 unchanged (renameSession and herdr timer untouched by
    the fix).
  - 'needs_approval: operator ruling on Q-R1. If accepted as advisory, nothing in
    this panel gates: severity_max med, must_fix empty, repo gates.review advisory_unless_high.'
  sc_status:
  - id: SC-01
    verdict: met
    method: automated
    evidence: omp-hooks.test.ts:4613 natural red at base, green at pin (qa, pm).
  - id: SC-02
    verdict: met
    method: automated
    evidence: :4622, :4634, :4680 red at base; :4680 red at c1 source (G1); M2 and
      sign-exit-gate mutants redden :4680 at pin.
  - id: SC-03
    verdict: met
    method: automated (mutation, ruling Q-F1)
    evidence: All six guards redden individually (:4643, :4661); :4672 natural red
      at c1 source; A4 sign-path isError relocation mutant untested (low, advisory).
  - id: SC-04
    verdict: met
    method: automated
    evidence: :4691, :4699, :4708 natural red at base, green at pin; 5 s timer untested
      (A3).
  - id: SC-05
    verdict: partial
    method: automated
    evidence: ":4726 green and reddens under 3 mutants (met under T-01's substring\
      \ trigger recipe, pm). Literal BRIEF reading: echo/printf of trigger text runs\
      \ neither trigger yet renames (code, executed) \u2014 R1, escalated."
  - id: SC-06
    verdict: met
    method: automated
    evidence: bun run typecheck exit 0 at pin; TS2345 mutant exit 1.
  - id: SC-07
    verdict: met
    method: automated
    evidence: 'test-check-omp-port.py 36/36, exit 0; descriptive clause stale after
      main #2698 (F2, Q-F2).'
  - id: SC-08
    verdict: pending-uat
    method: uat
    evidence: Operator in a live omp + Herdr session.
  needs_approval: true
  severity_max: med
  matrix_ok: true
  coverage_gaps:
  - No negative test that echo/printf of trigger text does not rename (R1)
  - Sign-path isError leg not independently bound (A4)
  - 'SC-07''s named integration test cannot fail on harness-hooks.ts since main #2698
    (F2)'
  - Herdr 5 s kill timer untested (A3)
  findings:
  - exposure:
      trigger: plausible
      vs_today: regression
      control: user
    kind: substance
    scope: none
    severity: med
    reader: code-reviewer; qa (F-1, low, contrived); security-reviewer (low)
    summary: 'R1 T-01: echo/printf of trigger text, or a compound command whose earlier
      --id belongs to a non-create, sets the plan/build label'
    why: "Executed by code reviewer at harness-hooks.ts:1331-1341. Kept at code's\
      \ med (regression vs base; practicality discount needs no_worse). Not must_fix:\
      \ remedy needs invocation parsing beyond T-01's signed 'contains' recipe \u2014\
      \ escalated (G-06, P-04)."
  - exposure:
      trigger: routine
      vs_today: no_worse
      control: harness
    kind: substance
    scope: none
    severity: low
    reader: code-reviewer
    summary: 'A4 T-01: sign-approval isError guard not independently bound by a test'
    why: Only isError fixture uses create; relocating the check to create-only would
      stay green. Pin behaviour correct (executed). Advisory.
  - exposure:
      trigger: routine
      vs_today: no_worse
      control: harness
    kind: form
    scope: none
    severity: low
    reader: qa
    summary: 'F2: SC-07''s ''runs check-omp-port.py over the real harness-hooks.ts''
      is false at pin after main 008a2828 (#2698)'
    why: Lifecycle mutant green in port test, red in 3 unit tests. Upstream change,
      not this feature's defect; non-blocking question Q-F2.
  - exposure:
      trigger: routine
      vs_today: no_worse
      control: harness
    kind: form
    scope: none
    severity: low
    reader: qa; code-reviewer; security-reviewer; ui-reviewer
    summary: Lead's dispatch carried pre-rebase diff ranges; true feature range f0218da7..b8a91e85
    why: All readers re-scoped themselves; no verdict affected. Recorded as Q-RANGE.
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
