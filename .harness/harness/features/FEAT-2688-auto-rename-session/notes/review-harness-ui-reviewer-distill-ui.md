# UI reviewer distillation

**One craft rule changed:** check range ancestry before attributing UI changes across a rebase. No diff was reviewed and no suite was run during distillation.

- **C1 — rejected:** The accepted c1/c2 13- and 32-path censuses reinforce P-01 and O-01/O-05; the counts add no new rule.
- **C2 — applied as craft G-04:** The [c2 UI note](review-harness-ui-reviewer-c2.md) and [c2 validator digest](../runs/2026-11-28-03-validate-validator/digest.md) record two HTML deletions inherited from main. Verify ancestry, use the target merge base for the feature census, and use the rebased predecessor for incremental review. This rule displaces a narrower severity heuristic; it does not prescribe a Harness dispatch fix.
- **C3 — rejected:** The source-only review boundary already requires live evidence for host-rendered behavior. In both [c1](../runs/2026-11-28-02-validate-validator/digest.md) and c2, SC-08 stayed pending operator UAT; lack of an in-repo renderer or design contract did not satisfy it.

Craft counts before → after: Patterns 15 → 15; Gotchas 15 → 15; Outcomes 10 → 10; Open 0 → 0. Repository Expertise unchanged. [Apply receipt](expertise-receipt-a0b8a73bb9faf9963a3bef718ab74ab5551719048aeae70f1f53cbe8fb780fd3.json).

No new open questions. The lead's dispatch-range question remains in the c2 digest as Q-RANGE.
