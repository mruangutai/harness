# FEAT-2423 product distill — distill-product

**BLUF.** harness-pm distilled and applied all three relayed candidates, with no refusals. In the craft tier it added P-20 (re-derive position literals at a sequenced predecessor's head) and G-23 (set -e -o pipefail plus the rc idiom for multi-line verify), displacing P-12 and G-16. In the repository tier (harness) it added P-16 (the sparse worktree cone: use git grep at a ref, or check --root on the main checkout). No product-squad Expertise entry names STATE.md, so the retirement leaves nothing stale here. The SC-11 drops (validator-lead G-01, code-reviewer G-05) belong to other squads.

## Members
- harness-pm ran and returned PASS. Receipt: `notes/expertise-receipt-7d8e09c7…json`, with two batches: craft `461e6df6…` and repository `75e73a5c…`. I checked each added and dropped id against both files.
- harness-visual-designer and harness-documentor were not dispatched. Neither ran in this feature, neither has an observations log, and a grep of both Expertise tiers for each finds no STATE.md entry.

## Counts per section (before → after)
| File | Patterns | Gotchas | Outcomes | Open |
|---|---|---|---|---|
| pm craft | 14 → 14 | 15 → 15 | 10 → 10 | 0 → 0 |
| pm repository (harness) | 14 → 15 | 15 → 15 | 2 → 2 | 0 → 0 |
| visual-designer, documentor | unchanged (not dispatched) | | | |

## Candidate provenance
- C-1 → craft G-23. Source: pm's own log (bullet 4) and the c1 scope reader's high finding.
- C-2 → craft P-20. Source: no observation logged it. It comes from the orchestrator's T-01.intent amendment in feature.json `judgements`: the c1 ruling sequenced the build after a predecessor merged, but the signed literal rows[-8] predated that merge.
- C-3 → repository P-16. Source: pm's log (bullets 1–2) and the c1 Q-05 ruling.

## Lead assessment
- The return meets `criteria.md`, which was written before dispatch. No send-back.
- Reservation, recorded and not overturned (O-03): craft Patterns had a free slot (14/15), yet pm displaced P-12 anyway, judging it subsumed by P-04. That displacement was the member's call.
- A non-standard return, accepted: pm returned its artifact as the `expertise_apply` receipt rather than a notes/research file. The receipt is the authoritative evidence in a distill run.

```yaml
VERDICT: PASS
artifact: /Users/molchairuangutai/GitHub/harness/.claude/worktrees/harness/FEAT-2423-retire-state-md/.harness/harness/features/FEAT-2423-retire-state-md/runs/distill-product/digest.md
DIGEST:
  headline: 'Product distill complete with no refusals. pm accepted all 3 candidates:
    craft P-20 and G-23 displaced P-12 and G-16, and repository P-16 was added. No
    product-squad Expertise entry names STATE.md.'
  open_questions: []
  files_touched:
  - .harness/expertise/harness-pm.md
  - .harness/harness/expertise/harness-pm.md
  - .harness/harness/features/FEAT-2423-retire-state-md/runs/distill-product/criteria.md
  expertise_update:
  - persona: harness-pm
    op: drop
    target: P-12
    section: Patterns
    why: 'Displaced at cap by P-20: largely subsumed by P-04 (grade each item and
      every shape the clause reaches separately; a matching sample passes on conformers
      alone), so it is the weakest survivor.'
  - persona: harness-pm
    op: add
    target: P-20
    section: Patterns
    entry: 'WHEN a ruling or dependency sequences the build after another branch lands
      DO re-derive every position- or count-dependent literal in intent and verify
      at that branch''s head before signature, or phrase it independent of position:
      the predecessor can shift the counted set, leaving the signed literal wrong
      at build.'
    why: 'C-2: a signed catalogue-position literal computed at the pre-merge base
      was wrong once the sequenced predecessor retired another row, forcing an amendment
      at build; P-08 exercises literals only against the tree as it stands at signature,
      not the base the build will actually run on.'
  - persona: harness-pm
    op: drop
    target: G-16
    section: Gotchas
    why: 'Displaced at cap by G-23: narrowest gotcha (only a command defaulting to
      a worktree path) and tied to one repository''s worktree layout; multi-line verify
      exit masking recurs in every verify authored.'
  - persona: harness-pm
    op: add
    target: G-23
    section: Gotchas
    entry: 'WHEN authoring a multi-line verify run as one script DO open it with set
      -e -o pipefail and capture expected-nonzero exits as rc=0; cmd || rc=$?; test
      "$rc" -eq 1: otherwise only the last command''s exit counts, masking earlier
      failed checks, and cmd; test $? aborts on success.'
    why: 'C-1 (own log, scope reader high finding): seven tasks'' absence checks could
      fail while the verify passed; G-14 covers an erroring search passing a zero-count
      test, not masking by sequence, and the set -e fix breaks the usual exit-1 idiom
      unless rewritten.'
  - persona: harness-pm
    op: add
    target: P-16
    section: Patterns
    entry: 'WHEN a census or plan-merge check must see paths outside this feature''s
      directory DO use git grep at a ref, or check --root on the main checkout: the
      feature worktree is a sparse cone of its own directory, so rg misses tracked
      files and foreign anchors FAIL. Keep it sparse.'
    why: 'C-3 plus own log bullet 2: check --root worktree failed 40 foreign anchors
      while the main checkout resolved 78/78 (operator ruling: check against main,
      keep the cone sparse), and an rg over the sparse worktree missed tracked files
      git grep at HEAD found.'
  team: distill
  steps_run: 1
  cycles_used: 0
  members:
  - step: distill-pm
    persona: harness-pm
    verdict: PASS
    headline: Applied 3 of 3 relayed candidates (craft P-20 and G-23, repository P-16),
      displacing craft P-12 and G-16. Neither tier mentions STATE.md.
    files_touched:
    - .harness/expertise/harness-pm.md
    - .harness/harness/expertise/harness-pm.md
  must_fix: []
  branch: none
  escalations: []
  adequacy_notes:
  - 'Counts per section, before -> after. pm craft: Patterns 14->14, Gotchas 15->15,
    Outcomes 10->10, Open 0->0. pm repository (harness): Patterns 14->15, Gotchas
    15->15, Outcomes 2->2, Open 0->0. Source: receipt notes/expertise-receipt-7d8e09c708b5fe0bb5176f8037f67e833522f1fe6605d65e859b7c667b9deef7.json,
    batches 461e6df6 (craft) and 75e73a5c (repository). I checked each added and dropped
    id against both files.'
  - harness-visual-designer and harness-documentor were not dispatched. Neither ran
    in this feature and neither has an observations log. A grep of both of their Expertise
    tiers found no STATE.md entry, so their counts are unchanged.
  - 'Stale STATE.md check: no product-squad Expertise entry (pm, visual-designer,
    documentor or product-lead, in either tier) names STATE.md. The SC-11 ship-condition
    drops are validator-lead G-01 and code-reviewer G-05, which belong to other squads''
    distill runs.'
  - 'Reservation, not overturned (O-03): craft Patterns had a free slot, yet pm displaced
    P-12, judging it subsumed by P-04.'
  - This distill run reviewed no diff and ran no suite.
  sc_status: []
  needs_approval: false
  severity_max: none
  matrix_ok: n/a
  coverage_gaps: []
  findings: []
  readers: []
```
