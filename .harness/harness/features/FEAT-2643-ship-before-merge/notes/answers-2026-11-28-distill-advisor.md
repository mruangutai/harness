# Ruling on distill-validator OQ-UI-RETURN, 2026-11-28

The operator routed questions to the advisor. Advisor ruling (fable-advisor, agent DistillAdvisor):
**accept the ui-reviewer's distill as recorded.**

The receipt is the record. `notes/expertise-receipt-37e5f5db5dcec5def68cc5a7c8b5cae7a45d9755ab9c09dde53b67fcea1c86c0.json`
holds batch 62d58288 (drop G-03, drop G-15, add G-16, add G-17). `.harness/expertise/harness-ui-reviewer.md`
is byte-identical to its `after_sha256`, and the validator lead transcribed the same ops into
`runs/distill-validator/digest.md`. A re-spawn would only restate the receipt.

The harness defect is filed as backlog #2731: the return validator should reconcile a mismatched
`expertise_update` against the held receipt instead of refusing it.
