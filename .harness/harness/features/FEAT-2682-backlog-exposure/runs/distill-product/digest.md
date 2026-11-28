# FEAT-2682 product distill — run distill-product

**PASS.** pm applied 3 replace ops and rejected 1 log bullet. There were no refusals. The lead applied no ops of its own. Every section count is unchanged, because each op was a replace.

## Member: harness-pm (PASS)
These are checked against the receipt `notes/expertise-receipt-942522fb…json` (batches 94cc3468…, b1acce02…) and against the resulting files:
- **Craft P-04, replaced.** The rule on quantified criteria now covers input shapes, not just items. The source is log bullet 3 and SC-04, which was partial in run 02.
- **Craft G-20, replaced by displacement.** The new rule says a red-first verify whose cases are fixed in the plan stops covering cases added in fix rounds. The source is log bullet 4 and run 03's finding 2. pm judged the old G-20 the weakest entry in Gotchas; it was about clone-environment isolation.
- **Repository P-10, replaced.** change_type is now checked against both test_matrix and DEFAULT_TYPE_BY_CHANGE_TYPE. The source is log bullet 1 and Q-01 from the plan run. I confirmed the table is in `.agents/skills/harness/bin/github/issue_types.py`, at line 13. The module has moved since the plan run.
- **Rejected:** log bullet 2 (the refusal comes before load_config). pm judged it covered by craft G-22.
- **Reservation (O-03, left standing).** The `why` on P-10 says `enhancement` "passed the matrix check". pm's own log says it was missing from both tables. Only the receipt's `why` is affected; the entry text is accurate.

## Section counts (before → after)
|File|Patterns|Gotchas|Outcomes|Open|
|---|---|---|---|---|
|pm craft|15→15|15→15|10→10|0→0|
|pm repository (harness)|14→14|15→15|2→2|0→0|
|product-lead craft|15→15|15→15|10→10|0→0|
|product-lead repository (harness)|4→4|1→1|0→0|0→0|

## Lead's own lessons: none applied
- The candidate was Q-04 from the plan run: a guard of the form `git log --grep=<id>` can be satisfied by any commit that merely mentions the id. It is rejected. When signing off, the operator found no commit on main that mentions FEAT-2643, so the risk never materialized, and my existing G-02 already covers how it was routed.
- The second candidate was the dispatch-guard refusing a `name:` parameter. It is rejected because the harness-team skill already states this rule. I missed it by not following the rule, not because the rule was absent.
- The visual-designer and documentor did not run this feature and kept no logs, so neither was dispatched.

```yaml
VERDICT: PASS
artifact: .harness/harness/features/FEAT-2682-backlog-exposure/runs/distill-product/digest.md
DIGEST:
  headline: 'Product distill is clean: pm applied 3 replaces (craft P-04 and G-20,
    repository P-10) with no refusals and rejected 1 log bullet. The lead''s own 2
    candidates were rejected. Every section count is unchanged.'
  open_questions: []
  files_touched:
  - .harness/expertise/harness-pm.md
  - .harness/harness/expertise/harness-pm.md
  - .harness/harness/features/FEAT-2682-backlog-exposure/runs/distill-product/state.yaml
  expertise_update:
  - persona: harness-pm
    op: replace
    target: P-04
    section: Patterns
    entry: 'WHEN a criterion quantifies over items or input shapes DO assert each
      separately when authoring the verify and when grading, covering every shape
      the clause reaches, not just the one an existing test exercises: a global search,
      matching count or single sample passes on conformers alone.'
    why: Goal-check graded a quantified clause met from the one input shape the existing
      test exercised while another covered shape violated it; sharpens P-04 from items
      to input shapes, same length.
  - persona: harness-pm
    op: replace
    target: G-20
    section: Gotchas
    entry: 'WHEN a red-first verify lists its cases literally (a regex or count of
      ids) DO derive the set from the test file at run time, or amend the verify per
      fix-round case: a fixed list silently stops witnessing later cases, leaving
      them proven only by hand mutants.'
    why: Fix-round cases fell outside a signed fixed-case red-first regex and were
      witnessed only by hand mutants (validate run finding); not covered by P-08/O-04/O-13.
      Displaces G-20, the narrowest gotcha (clone environment isolation, rarely recurring).
  - persona: harness-pm
    op: replace
    target: P-10
    section: Patterns
    entry: 'WHEN selecting change_type DO confirm it is in both harness.json test_matrix
      and DEFAULT_TYPE_BY_CHANGE_TYPE in bin/github/issue_types.py, with a test-kind
      floor matching planned evidence: gh-sync open raises UnknownWorkNature on an
      unmapped label, and a backlog nature such as enhancement is not a change_type.'
    why: A dispatch-prescribed change_type passed the matrix check P-10 named but
      was absent from the issue-type map, so gh-sync open would refuse the plan; widens
      P-10 to both tables.
  team: distill (product)
  steps_run: 1
  cycles_used: 0
  members:
  - step: distill-pm
    persona: harness-pm
    verdict: PASS
    headline: Kept 3 and rejected 1. Craft P-04 now covers input shapes. Craft G-20
      was displaced by a rule on red-first verifies that list a fixed set of cases.
      Repository P-10 now names both change_type tables. Log bullet 2 was rejected
      as covered by G-22.
    files_touched:
    - .harness/expertise/harness-pm.md
    - .harness/harness/expertise/harness-pm.md
  must_fix: []
  branch: feat/FEAT-2682-backlog-exposure
  escalations: []
  adequacy_notes:
  - pm's ops were checked against receipt notes/expertise-receipt-942522fb74d51d242671c10f529464c5fd4828c26f6a22ec282b47b4475b992e.json
    (batches 94cc3468, b1acce02) and against the resulting files. All 3 entries are
    present as applied.
  - "Section counts are unchanged (before\u2192after). pm craft: P 15\u219215, G 15\u2192\
    15, O 10\u219210, Open 0\u21920. pm repository (harness): P 14\u219214, G 15\u2192\
    15, O 2\u21922, Open 0\u21920. product-lead craft: 15/15/10/0, unchanged. product-lead\
    \ repository: 4/1/0/0, unchanged."
  - 'The lead applied no ops of its own. The first candidate was Q-04''s grep-by-id
    merge guard. It is rejected because the operator found no commit that mentions
    FEAT-2643, so the risk never materialized, and existing G-02 already covers the
    routing. The second was the dispatch-guard refusing a name: parameter. It is rejected
    because the harness-team skill already states that rule.'
  - 'Reservation, left standing per O-03: the why on P-10 says enhancement ''passed
    the matrix check'', but pm''s log says it was missing from both tables. The entry
    text itself is accurate.'
  - The visual-designer and documentor did not run this feature and kept no observation
    logs, so neither was dispatched.
  - This distill run reviewed no diff and ran no suite.
  sc_status: []
  needs_approval: false
  severity_max: none
  matrix_ok: n/a
  coverage_gaps: []
  findings: []
  readers: []
```
