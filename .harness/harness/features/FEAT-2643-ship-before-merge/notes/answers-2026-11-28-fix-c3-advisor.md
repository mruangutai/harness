# Ruling on fix run 2026-11-28-07-fix-c3-validator (OQ-BUDGET-C3), 2026-11-28

The operator routed open questions to the advisor ("take this to clean CI and merge. defer
questions to advisor"). Advisor ruling (fable-advisor, agent BudgetAdvisor): **option (b)**.

Fix c3 closed every c2 regression. Security, QA and UI passed, and the security raiser executed
the hostile candidates. Two MED letter-of-acceptance gaps remained. Both are fixed in fix c4,
verified by the touched test file and both suites, and accepted on this ruling with no fourth
validator panel:

1. `post-merge-sweep.py` `_read_regular` now reads through `os.fdopen(fd, "rb", closefd=False)`,
   so the one owned descriptor is closed in `finally` on every exit (the pattern in
   `harness_merge.py`).
2. The `case_sc04_directory_note_skipped` and `case_sc04_unreadable_note_keeps_worktree` fixtures
   each land a later record (`FEAT-999-later`) and assert that the same sweep removes its
   worktree.

Carried questions, as the advisor ruled:

| Question | Ruling | Done |
|---|---|---|
| Q-HOOK-TIMEOUT | Backlog | A backlog issue at ship |
| Q-FIXRUN-HEAD | Fix now (docs) | `.omp/agents/harness-qa.md`, runner receipts step 2 |
| OQ-UI-01 | Fix now | `gh-sync.py` abandon refusal: "Save what must be kept outside this worktree or on another branch" |
| OQ-PF | Record now | The five findings are `resolved` via `plan-merge.py set-panel`: PF-6048 and PF-fcf4 by T-03, PF-7075 by T-02, PF-74e3 and PF-8b55 by T-01 |
| OQ-GC2-ledger | Ledger now | `feature-record.py judgement --kind amendment` |
