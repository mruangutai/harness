# FEAT-2688 operator ruling on validate c1 — 2026-11-28

- Q-G1: the BRIEF governs. The exit-status gate applies to the create trigger only; for sign-approval the
  `RESUME:` line is the success signal. `isError` still blocks both. T-01 intent amended with `plan-merge.py amend`.
- Q-F1: SC-03 is evidenced by mutation, like SC-05–SC-07; the BRIEF text is not edited.
- Q-QA2: filed as a backlog ticket (harness path inconsistency, out of this feature's scope).

## Validate c2 rulings (advisor, operator-delegated) — 2026-11-28

- Q-R1: accept as advisory and ship. Echoed trigger text renaming is cosmetic, Main-only and self-correcting; invocation-only parsing exceeds T-01's recipe and risks the documented approval_receipt wrapper. Follow-up ticket filed.
- Q-F2: SC-07 evidence re-pointed to the omp-hooks.test.ts lifecycle tests (qa-c2-sc07-control.md shows the lifecycle mutant red there); the integration test no longer reads harness-hooks.ts since #2698.
- Q-RANGE: ticket filed (derive the validate diff range from the merge base at dispatch).
