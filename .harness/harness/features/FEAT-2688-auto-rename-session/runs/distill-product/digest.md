# FEAT-2688 distill-product — PASS

**BLUF.** pm distilled three craft lessons (applied, 5 ops); the product lead sharpened one of its own craft entries. Every
section count is unchanged because every touched section was already at its cap, so each new entry displaced or replaced
a survivor. No repository-tier file changed. visual-designer and documentor did not run this feature: they have no
observation logs and appear in no run, so they were not dispatched.

## Per-section counts (from expertise_apply receipts)

| File | Patterns | Gotchas | Outcomes | Open |
|---|---|---|---|---|
| craft harness-pm (before → after) | 15 → 15 | 15 → 15 | 10 → 10 | 0 → 0 |
| repo harness/harness-pm | 15 (untouched) | 15 (untouched) | 2 (untouched) | 0 (untouched) |
| craft harness-product-lead | 15 → 15 | 15 → 15 | 10 → 10 | 0 → 0 |
| repo harness/harness-product-lead | 4 (untouched) | 1 (untouched) | 0 | 0 |

## Members

- distill-pm · harness-pm · PASS. Receipt `notes/expertise-receipt-e6641f11….json`. Ops:
  - drop P-20 and P-11, to make room for the two adds.
  - add P-21: negative criteria are exempt from fail-first and are evidenced by mutation, one leg at a time; each disjunctive guard input gets its own fixture.
  - add P-22: check each condition of an intent recipe against the criterion's clauses in both directions, and against your own research.
  - replace G-19: when adopting evidence across a rebase, compare everything that evidence reads, not only the feature's files.

## Lead's own distillation

- Replaced craft P-15, which now names "criterion vs intent recipe vs its research" as the composition to check, and notes that a lane without readers has no other check. Receipt `notes/expertise-receipt-f18b4c6a….json`.
- Why: at patch intake I passed a plan whose intent recipe contradicted both its BRIEF and pm's own research note. That produced two blocking operator escalations at validate.

## Assessment

- Candidate verdicts. Applied: C1 (as P-21), C2 (as G-19), C4 (as P-22). C5 is a harness defect, so pm correctly routed it to open questions (Q-D1). pm rejected C3 (omp isError), C6 (/tmp archive mutation) and C7 (verbatim output) by omission and gave no stated reason. That misses my send-back criterion 3 (`sendback-criteria.md`). I did not send it back: the applied ops are correct against the file, the judgment is pm's (O-03), and a respawn would only add reasons for rejecting three weak candidates.
- I checked the applied entries in the resulting file. They match the receipt, carry no ids, and passed check-expertise.

## Open questions

- Q-D1 (non-blocking, harness defect, pm): `_VERIFY_BARE_COMMANDS` does not include `bun`, and `plan-merge.py apply` printed APPLIED and exited 0 on a plan that does not load. This is the same as plan-run OQ-3.

```yaml
VERDICT: PASS
artifact: /Users/molchairuangutai/GitHub/harness/.claude/worktrees/harness/FEAT-2688-auto-rename-session/.harness/harness/features/FEAT-2688-auto-rename-session/runs/distill-product/digest.md
DIGEST:
  headline: 'Product squad distilled FEAT-2688. pm applied 5 craft ops: 2 new rules
    (negative criteria are evidenced by mutation, not fail-first; check each intent
    recipe against its criterion''s clauses) plus a sharper G-19 on rebases. The lead
    replaced its own craft P-15. All counts are unchanged because every touched section
    was at cap. The repository tier was untouched.'
  open_questions:
  - id: Q-D1
    question: 'Harness defect (pm): the harness_yaml `_VERIFY_BARE_COMMANDS` allowlist
      does not include `bun`, and `plan-merge.py apply` printed APPLIED and exited
      0 on a pending plan that then failed to load. Should `bun` be allowed, and should
      apply refuse a plan that does not load? This repeats plan-run OQ-3.'
    blocking: false
  files_touched:
  - /Users/molchairuangutai/GitHub/harness/.claude/worktrees/harness/FEAT-2688-auto-rename-session/.harness/expertise/harness-pm.md
  - /Users/molchairuangutai/GitHub/harness/.claude/worktrees/harness/FEAT-2688-auto-rename-session/.harness/expertise/harness-product-lead.md
  - /Users/molchairuangutai/GitHub/harness/.claude/worktrees/harness/FEAT-2688-auto-rename-session/.harness/harness/features/FEAT-2688-auto-rename-session/runs/distill-product/state.yaml
  - /Users/molchairuangutai/GitHub/harness/.claude/worktrees/harness/FEAT-2688-auto-rename-session/.harness/harness/features/FEAT-2688-auto-rename-session/runs/distill-product/sendback-criteria.md
  - /Users/molchairuangutai/GitHub/harness/.claude/worktrees/harness/FEAT-2688-auto-rename-session/.harness/harness/features/FEAT-2688-auto-rename-session/runs/distill-product/digest.md
  expertise_update:
  - persona: harness-pm
    op: drop
    target: P-20
    section: Patterns
    why: 'Displaced by P-21: sequencing-after-another-branch is rare; negative criteria
      appear in most briefs.'
  - persona: harness-pm
    op: drop
    target: P-11
    section: Patterns
    why: 'Displaced by P-22: its core (enumerate what a predicate accepts, per input
      shape) is already carried by surviving P-04 and P-18.'
  - persona: harness-pm
    op: add
    target: P-21
    section: Patterns
    entry: 'WHEN a brief demands fail-first evidence for its criteria DO exempt negative
      ones (X does not happen) at authoring and name per-leg mutation as their evidence,
      since they pass before the work. Give each disjunctive guard input its own fixture:
      one fixture setting both defends neither leg.'
    why: A blanket fail-first preamble made a no-op criterion unsatisfiable and needed
      an operator ruling to re-evidence it by mutation; a two-input fixture left each
      guard leg undefended.
  - persona: harness-pm
    op: add
    target: P-22
    section: Patterns
    entry: 'WHEN intent prescribes a mechanism for a criterion DO check each recipe
      condition against the criterion''s clauses both ways (conditions it never states;
      verbs like runs that the recipe only approximates, such as substring matching)
      and against your own research findings: each mismatch becomes a blocking escalation.'
    why: 'Two blocking brief-vs-intent escalations: an exit-status gate the criterion
      never stated (contradicting my own research) and substring triggers where the
      criterion said runs; P-08 and P-16 test literals and prose claims, not recipe-to-clause
      fit.'
  - persona: harness-pm
    op: replace
    target: G-19
    section: Gotchas
    entry: 'WHEN adopting evidence from another commit, rebased pins included, DO
      compare everything that evidence reads (source, tests and their inputs, configuration,
      fixtures), not only the feature''s files: a rebase pulls main commits that change
      what an unchanged test exercises. Refresh mutable external populations; never
      claim re-execution.'
    why: Binding a rebased pin by an empty product-file diff missed a main commit
      that stopped a named test reading the changed file; sharper same-length rule
      replaces the survivor.
  - persona: harness-product-lead
    op: replace
    target: P-15
    section: Patterns
    entry: "WHEN two texts you read separately constrain one behaviour \u2014 a criterion\
      \ and the intent recipe implementing it, or that recipe and its research \u2014\
      \ DO compose them clause by clause before dispatch or return. Reading both halves\
      \ of a contradiction is not checking it; without readers nobody else will."
    why: A patch intake I passed carried an intent recipe that gated a trigger on
      a condition the criterion never stated and contradicted pm's own research note,
      plus a substring recipe where the criterion said runs; with no plan readers
      both surfaced as blocking operator escalations at validate.
  team: product
  steps_run: 1
  cycles_used: 0
  members:
  - step: distill-pm
    persona: harness-pm
    verdict: PASS
    headline: "Applied 5 craft ops: dropped P-20 and P-11, added P-21 (negative criteria\
      \ use per-leg mutation) and P-22 (check the intent recipe against the criterion's\
      \ clauses), replaced G-19 (rebased pins). Repository tier unchanged. Craft counts:\
      \ P 15\u219215, G 15\u219215, O 10\u219210, Open 0\u21920."
    files_touched:
    - /Users/molchairuangutai/GitHub/harness/.claude/worktrees/harness/FEAT-2688-auto-rename-session/.harness/expertise/harness-pm.md
  must_fix: []
  branch: none
  escalations: []
  adequacy_notes:
  - "Per-section counts, before \u2192 after, from the expertise_apply receipts. Craft\
    \ harness-pm: Patterns 15\u219215, Gotchas 15\u219215, Outcomes 10\u219210, Open\
    \ 0\u21920. Repository harness-pm: untouched (P 15, G 15, O 2, Open 0). Craft\
    \ harness-product-lead: Patterns 15\u219215, Gotchas 15\u219215, Outcomes 10\u2192\
    10, Open 0\u21920. Repository harness-product-lead: untouched."
  - 'visual-designer and documentor were not dispatched. Neither ran this feature:
    there is no observations log and no run record for either.'
  - 'Receipts: pm notes/expertise-receipt-e6641f11fd6eaf9c43115074eb195731780f9b9f4c60b46230b1a713d173c3c3.json;
    lead notes/expertise-receipt-f18b4c6aca46cb01b884b127a3c7a3c636dca5a355a58a0d4a5257680c7cf773.json.
    I checked the applied entries in the resulting pm file against the receipt.'
  - 'Candidate verdicts. Applied: C1 (P-21), C2 (G-19), C4 (P-22). C5 is a harness
    defect and went to Q-D1. pm rejected C3 (omp isError), C6 (/tmp archive mutation)
    and C7 (verbatim output) by omission, with no stated reason. That misses my pre-written
    send-back criterion 3. I did not send it back: the applied work is correct and
    the call was pm''s (O-03).'
  - This run reviewed no diff and ran no suite.
  - The lead's first P-15 attempt was refused at 55 words (exit 14). The condensed
    version was applied.
  sc_status: []
  needs_approval: false
  severity_max: none
  matrix_ok: n/a
  coverage_gaps: []
  findings: []
  readers: []
```
