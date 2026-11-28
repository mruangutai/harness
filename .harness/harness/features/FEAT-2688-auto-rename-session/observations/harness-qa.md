# Observations — harness-qa — FEAT-2688-auto-rename-session

- 2026-11-28: omp-hooks.test.ts ompContext(id, parentId) always pairs a non-Main id with a parent id, so a one-line drop of either main-session identity leg stays green; only the conjunction is bound (12-mutant driver, notes/qa-c1-mutants.md).
- 2026-11-28: harness-hooks.ts carries every check-omp-port required_wiring marker on 3+ lines; the single-line SC-07 mutant is the pi.events.on lifecycle registration.
