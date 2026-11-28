# FEAT-2688 operator ruling on validate c1 — 2026-11-28

- Q-G1: the BRIEF governs. The exit-status gate applies to the create trigger only; for sign-approval the
  `RESUME:` line is the success signal. `isError` still blocks both. T-01 intent amended with `plan-merge.py amend`.
- Q-F1: SC-03 is evidenced by mutation, like SC-05–SC-07; the BRIEF text is not edited.
- Q-QA2: filed as a backlog ticket (harness path inconsistency, out of this feature's scope).
