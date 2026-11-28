# FEAT-2643 distill run distill-product: team report

**BLUF.** The product squad's distillation is finished. pm applied 7 ops (craft: 3 replaces;
repository: 2 adds and 2 replaces). The lead applied 2 (craft: 1 replace; repository: 1 add). Every
write went through `expertise_apply` and has a receipt. No suite was run and no diff was reviewed.

Run bookkeeping (state.yaml, send-back-criteria.md) is in `runs/2026-11-28-08-distill-product/`.
The lead opened that directory before it learned that the registered run id is `distill-product`.
That directory also has an earlier copy of this report. This file is the authoritative one.

## Members

|Step|Persona|Verdict|Result|
|---|---|---|---|
|distill-pm|harness-pm|PASS|Candidates 1–2 applied (craft P-07 widened, P-14 displaced); candidate 3 rejected. pm also displaced G-18, added repository P-14 and P-15, and widened G-15 and G-16|
|—|harness-visual-designer|not dispatched|No observations log; it did not run on this feature|
|—|harness-documentor|not dispatched|No observations log; it did not run on this feature|

## Per-section counts (before → after)

|File|Patterns|Gotchas|Outcomes|Open|
|---|---|---|---|---|
|pm craft|15→15|15→15|10→10|0→0|
|pm repository (harness)|12→14|15→15|2→2|0→0|
|product-lead craft|15→15|15→15|10→10|0→0|
|product-lead repository (harness)|4→4|0→1|0→0|0→0|

Batches: pm craft `478b4675…`, pm repository `af6514ea…`, lead craft `f3af5a12…`, lead repository
`e71718f1…`. The receipts are `notes/expertise-receipt-*.json`.

## Lead assessment

- **Candidate 3's rejection is verified.** pm said the rule already exists, and it does:
  `.agents/skills/harness/references/panel-recording.md:29` requires `set-panel resolved` with
  `resolved_by` right after `record-panel`. The stale dispositions in run 01 came from a skipped
  step, not from a missing rule.
- **One reservation, left standing under O-03.** pm displaced its craft P-14 (refactor baselines) to
  make room for the ruling-landing rule. The trade is arguable, but the call is pm's.
- pm's repository file is close to its 40-line budget. Its next repository entry will have to
  displace an existing one.
- **The lead's own lessons were applied.**
  - Craft: O-5 (forced-close re-dispatch) was displaced by a new rule: phrase a signature question's
    recommendation as the literal amendment. In run 03, the GC-2 ruling was accepted "in build",
    never reached T-03, and validate c1 failed on it.
  - Repository: new G-01, quote run-dir paths with `[.]harness/` and in full. The lead's first pm
    dispatch in this run was refused for a brace-glob slug.
- **A harness defect is raised up as OQ-D1.** In every plan run, `apply`'s `record-panel` rebuilds
  `panel.readers` before `goalcheck` runs. goalcheck therefore stays missing until the orchestrator
  re-runs `record-panel --digest`. All three plan digests carried that follow-up.

```yaml
VERDICT: PASS
artifact: /Users/molchairuangutai/GitHub/harness/.claude/worktrees/harness/FEAT-2643-ship-before-merge/.harness/harness/features/FEAT-2643-ship-before-merge/runs/distill-product/digest.md
DIGEST:
  headline: 'Product distillation finished. pm applied 7 ops: craft counts are unchanged
    and its repository Patterns went from 12 to 14. The lead applied 2 ops: craft
    Outcomes now has the ruling-amendment rule, and repository Gotchas went from 0
    to 1 with the run-dir quoting rule. The plan-run goalcheck reader drop is raised
    as a harness defect.'
  open_questions:
  - id: OQ-D1
    question: Possible harness defect that recurs in every plan run. The plan team's
      DAG runs apply's record-panel before goalcheck, and record-panel rebuilds panel.readers
      from that cycle's digest alone. Each plan run therefore ends with goalcheck
      missing from panel.readers (INV-32) until the orchestrator re-runs record-panel
      --digest on the lead digest. All three FEAT-2643 plan digests (runs 01, 02 and
      03) carried this as an orchestrator follow-up. Should record-panel keep reader
      rows it is not replacing, or should the plan team's close-out record goalcheck
      itself?
    blocking: false
  files_touched:
  - .harness/expertise/harness-pm.md
  - .harness/harness/expertise/harness-pm.md
  - .harness/expertise/harness-product-lead.md
  - .harness/harness/expertise/harness-product-lead.md
  - .harness/harness/features/FEAT-2643-ship-before-merge/runs/2026-11-28-08-distill-product/state.yaml
  - .harness/harness/features/FEAT-2643-ship-before-merge/runs/2026-11-28-08-distill-product/send-back-criteria.md
  - .harness/harness/features/FEAT-2643-ship-before-merge/runs/2026-11-28-08-distill-product/digest.md
  expertise_update:
  - persona: harness-product-lead
    op: replace
    target: O-5
    section: Outcomes
    entry: "WHEN a signature question you raise would, if accepted, change task text\
      \ DO phrase its recommendation as the literal amendment and make landing it\
      \ a build precondition \u2014 a ruling accepted 'in build' reaches no task intent\
      \ or ledger, and validation then fails on work nobody was told to do."
    why: A non-blocking plan-run question I relayed was accepted as an in-build amendment,
      never reached the task intent or amendment ledger, and the first validate cycle
      failed on it (goalcheck-validate-c1 note lines 5-6, 112-124). Displaces O-5
      (forced-close in-flight re-dispatch), the narrowest and rarest outcome.
  - persona: harness-product-lead
    op: add
    target: G-01
    section: Gotchas
    entry: "WHEN a dispatch quotes a run-dir path rather than directing a write to\
      \ it DO spell it with [.]harness/ and list each path in full \u2014 dispatch-guard\
      \ reads any runs/ token as a write target and refuses a brace-glob or non-squad\
      \ slug before the spawn."
    why: This distill dispatch was refused for a runs/2026-11-28-0{1,2,3} brace glob
      read as slug '2026-11-28-0'; the guard's own message names the [.]harness spelling.
      Every distill relay quotes prior run digests.
  - persona: harness-pm
    op: add
    target: P-14
    section: Patterns
    entry: 'WHEN a verify must unset an environment variable DO begin its first line
      with the command itself, such as a python3 driver that pops the variable, never
      env -u: load_plan inspects only the first line, and apply still prints APPLIED,
      so read its check-state block, which alone shows the refusal.'
    why: 'Own log: an env -u first line was refused by harness_yaml._looks_runnable
      while apply printed APPLIED; only the post-write check-state line exposed it.
      Pairs with O-01''s need to clear HARNESS_AGENT_TYPE in verifies.'
  - persona: harness-pm
    op: add
    target: P-15
    section: Patterns
    entry: 'WHEN record-panel records a later cycle DO restore any reader an earlier
      cycle added by hand, such as the goal-check reader: it rebuilds panel.readers
      from that cycle''s digest alone and drops the rest silently.'
    why: 'Own log: the c3 record-panel dropped the goalcheck reader restored in c2;
      a later goal-check must re-add it or the panel record understates its readers.'
  - persona: harness-pm
    op: replace
    target: G-15
    section: Gotchas
    entry: 'WHEN a Bash command carries a heredoc DO keep > out of it, including the
      closing bracket of <placeholder> text: bash-write-guard.py parses the command
      line textually, reads a redirect and blocks the whole call. Reverse comparisons
      to <; write plan-merge proposals with the file tool.'
    why: 'Own log: a plan-merge apply heredoc with angle-bracket placeholders was
      blocked; generalizes G-15 from python comparisons to any heredoc text, same
      length, with the working route.'
  - persona: harness-pm
    op: replace
    target: G-16
    section: Gotchas
    entry: 'WHEN quoting a decisions_affected clause DO choose a window of the decision
      text free of code spans, since plan values forbid backticks, and write a line-wrapped
      clause as a double-quoted scalar with a literal \n at the break: plan-merge
      check requires an exact substring of the section, newlines included.'
    why: 'Own log: verbatim clause rule collides with the plan no-backticks rule;
      sharpens G-16 to cover both constraints on the same field, same length.'
  - persona: harness-pm
    op: replace
    target: P-07
    section: Patterns
    entry: WHEN a change removes or moves a write or state transition across a lifecycle
      boundary DO census every actor keyed on that state or on the boundary's side
      effects (gates, exemptions, sweeps, consumers of a removed resource) and say
      what each does in every intermediate state; one gate never suffices.
    why: Lead candidate 1, three independent log observations (post-merge worktree
      consumers, station-keyed exemptions, receipt gate shared by sweep/merge/state
      check) plus the c2 OQ-10 finding; sharpens P-07 from gates-reading-the-surface
      to every actor keyed on the state or the boundary's side effects, same length,
      so no separate entry is needed.
  - persona: harness-pm
    op: replace
    target: P-14
    section: Patterns
    entry: WHEN a ruling accepts a change to task text DO land it in the plan at ruling
      time, phrasing the recommendation as the concrete amendment, and grade it landed
      only from the plan and its amendment ledger at the pin, never the ruling; an
      unamended ruling never reaches the build.
    why: 'Lead candidate 2: an operator-accepted in-build amendment never reached
      the task intent or ledger and validate c1 FAILed on it. Displaces P-14 (semantics-preserving
      refactor baselines), judged weaker because rulings recur on every escalated
      plan while that refactor shape is rare.'
  - persona: harness-pm
    op: replace
    target: G-18
    section: Gotchas
    entry: 'WHEN a caller or plan proceeds on a tool''s exit 0 DO require a positive
      completion line printed only on the finished path, and a test that the skip
      path prints none: an environmental SKIP exits 0 before the work runs, so success
      and no-op read alike.'
    why: 'Own log: a config-load SKIP exits 0 before the verb runs, so a caller keyed
      on exit 0 treats a no-op as completion; generic to any plan specifying caller
      behaviour. Displaces G-18 (checkpoint-commit receipt binding), the narrowest
      gotcha in the section.'
  team: distill
  steps_run: 1
  cycles_used: 0
  members:
  - step: distill-pm
    persona: harness-pm
    verdict: PASS
    headline: 'Craft: 3 replaces (P-07 widened; P-14 and G-18 displaced). Repository:
      2 adds and 2 replaces. Candidates 1 and 2 applied; candidate 3 rejected with
      a verified reason.'
    files_touched:
    - .harness/expertise/harness-pm.md
    - .harness/harness/expertise/harness-pm.md
  must_fix: []
  branch: feat/FEAT-2643-ship-before-merge
  escalations: []
  adequacy_notes:
  - "Per-section counts, before \u2192 after. pm craft (batch 478b4675): Patterns\
    \ 15\u219215, Gotchas 15\u219215, Outcomes 10\u219210, Open 0\u21920. pm repository\
    \ harness (batch af6514ea): Patterns 12\u219214, Gotchas 15\u219215, Outcomes\
    \ 2\u21922, Open 0\u21920. product-lead craft (batch f3af5a12): Patterns 15\u2192\
    15, Gotchas 15\u219215, Outcomes 10\u219210, Open 0\u21920. product-lead repository\
    \ harness (batch e71718f1): Patterns 4\u21924, Gotchas 0\u21921, Outcomes 0\u2192\
    0, Open 0\u21920."
  - 'pm rejected candidate 3 (disposition hygiene) because the rule already exists.
    The lead verified this: panel-recording.md:29 requires set-panel resolved with
    resolved_by right after record-panel.'
  - 'Reservation, left standing under O-03: pm displaced its craft P-14 (refactor
    baselines) for the ruling-landing rule. That trade is arguable, but the judgment
    is pm''s.'
  - pm's repository file is near its 40-line budget, so its next repository entry
    must displace an existing one.
  - visual-designer and documentor were not dispatched. Neither ran on this feature
    and neither has an observations log.
  - Run bookkeeping went into runs/2026-11-28-08-distill-product/ because the lead
    seeded it before learning that the registered run id is distill-product. That
    directory holds a stale earlier copy of the digest; the authoritative digest is
    runs/distill-product/digest.md. The stray directory can be pruned at ship.
  - This run reviewed no diff and ran no suite. pm hit three exit-14 word-cap refusals,
    wrote nothing on them, trimmed the entries and re-applied.
  sc_status: []
  needs_approval: false
  severity_max: none
  matrix_ok: n/a
  coverage_gaps: []
  findings: []
  readers: []
```
